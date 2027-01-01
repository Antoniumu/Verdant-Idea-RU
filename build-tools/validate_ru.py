#!/usr/bin/env python3
"""Validate Verdant Idea RU translation outputs against the originals.

Stdlib only. KubeJS syntax is checked with `node --check` via subprocess
when a `node` executable is on PATH; without node that section is skipped
with a note (not an error).

Expected layouts (see ../README-TASKS.md):

  SNBT      <src>/quests/**/<rel>.snbt
            mirrored from <instance>/config/ftbquests/quests/<rel>.snbt
            Beauty fragments <src>/quests/<name>.part<N>.snbtfrag are
            concatenated in part order and checked as one file against
            the original <name>.snbt found under the quests folder.
  Lang      <src>/lang/<jar-stem>/<ns>.ru.json
            original: <instance>/mods/<jar-stem>.jar -> assets/<ns>/lang/en_us.json
            (jar ru_ru.json, when present, counts towards key coverage,
            because partial mods are only expected to ship missing keys)
  Patchouli <src>/patchouli/<jar-stem>/assets/<ns>/patchouli_books/<book>/ru_ru/**.json
            original: same path in the jar with en_us instead of ru_ru
  KubeJS    <src>/kubejs/<rel>.js   (syntax check only)

Usage:
  python validate_ru.py [--src DIR] [--instance DIR]
                        [--only snbt,lang,patchouli,kubejs]
                        [--strict-missing] [--no-node-check]
                        [--max-report N]

Exit codes: 0 = no errors (warnings allowed), 1 = errors found,
            2 = bad arguments / missing --src or --instance directory.

Checks:
  SNBT     line count; sequence of `id:` values; sequence of all numeric
           tokens and of x:/y: values (outside strings); per-string count
           of &-formatting codes (strings aligned by occurrence order).
  Lang     JSON parses and is an object; extra keys vs en_us are errors;
           missing keys not covered by the output or the jar's ru_ru are
           warnings (errors with --strict-missing); per-key placeholder
           multiset (%s, %d, %1$s, %{n}, {n}, %%) preserved (reordering
           of indexed placeholders allowed); per-key section-sign (\\u00a7)
           code count preserved (code-order change alone is a warning).
  Patchouli JSON parses; $(...) and <link:...> token multiset preserved
           per file vs the en_us original (pure reordering is a warning).
           Books whose en_us entries only hold translation keys (Botania,
           Ars Nouveau, ...) are resolved through the jar's en_us lang for
           the en side and through jar ru_ru + <src>/lang output for the
           trans side, since the tokens live in the lang values there.
           A difference confined to the argument text of $(t:...) tooltip
           tokens (same token count multiset) is a warning, not an error:
           the tooltip text is player-visible, unlike token arguments
           such as $(l:<entry>) which must match exactly.
           book.json (stored in the jar without a locale segment, under
           data/<ns>/patchouli_books/<book>/) is matched by suffix.
           SNBT files placed in a flat folder (quests/misc/) instead of
           the mirrored path are resolved by unique basename search.
           Lang files for colliding namespaces (chloride-sodium,
           embeddium-sodium) resolve via the '-' suffix namespace.
  KubeJS   `node --check` per file when node is available.
"""

import argparse
import collections
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

DEFAULT_INSTANCE = (
    r"C:\Users\macto\AppData\Roaming\FreesmLauncher\instances"
    r"\Verdant Idea\minecraft"
)
SECTION_ORDER = ("snbt", "lang", "patchouli", "kubejs")

# A double-quoted SNBT literal; \\. honours \" and \\ escapes (SNBT text
# fields may embed JSON component text with escaped quotes).
STRING_RE = re.compile(r'"(?:\\.|[^"\\])*"', re.S)
ID_RE = re.compile(
    r'(?<![A-Za-z0-9_.\-])id\s*:\s*(?:"((?:\\.|[^"\\])*)"|([A-Za-z0-9_\-\.:]+))'
)
NUMBER_RE = re.compile(
    r"(?<![\w.\-])-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?[fdlsbFDLSB]?(?![\w])"
)
XY_RE = {
    axis: re.compile(
        r"(?<![\w])%s\s*:\s*(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?[a-zA-Z]?)" % axis
    )
    for axis in ("x", "y")
}
AMP_RE = re.compile(r"&#[0-9a-fA-F]{6}|&[0-9a-fk-orxA-FK-ORX]")
SECT_RE = re.compile(r"\u00a7[0-9a-fk-orxA-FK-ORX]")
LANG_TOKEN_RE = re.compile(r"%(?:\d+\$)?[sd]|%\{\d+\}|\{\d+\}|%%")
PATCH_TOKEN_RE = re.compile(r"\$\([^)]*\)|<link:[^>]*>")
FRAG_RE = re.compile(r"^(?P<key>.+)\.part(?P<n>\d+)\.snbtfrag$", re.I)


def read_text(path):
    """Return file text (BOM-tolerant) or raise UnicodeDecodeError/OSError."""
    return path.read_text(encoding="utf-8-sig")


def trunc(text, limit=80):
    text = text.replace("\n", "\\n")
    return text if len(text) <= limit else text[: limit - 1] + "…"


class Reporter:
    """Collects errors/warnings/notes, prints them human-readably."""

    def __init__(self, max_report=200):
        self.errors = []
        self.warnings = []
        self.notes = []
        self.max_report = max_report
        self._err_printed = 0
        self._warn_printed = 0
        self.current = None
        self.sections = {}

    def begin(self, name):
        self.current = name
        self.sections[name] = {"files": 0, "errors": 0, "warnings": 0}
        print(f"== {name} ==")

    def bump(self, key, amount=1):
        sec = self.sections[self.current]
        sec[key] = sec.get(key, 0) + amount

    def err(self, msg):
        self.errors.append(msg)
        self.sections[self.current]["errors"] += 1
        if self._err_printed < self.max_report:
            print(f"  ERROR: {msg}")
            self._err_printed += 1

    def warn(self, msg):
        self.warnings.append(msg)
        self.sections[self.current]["warnings"] += 1
        if self._warn_printed < self.max_report:
            print(f"  WARN:  {msg}")
            self._warn_printed += 1

    def note(self, msg):
        self.notes.append(msg)
        print(f"  NOTE:  {msg}")

    def info(self, msg):
        print(f"  {msg}")


# --- generic helpers -----------------------------------------------------

def seq_diff(a, b):
    """Describe the first difference between two sequences, or '' if equal."""
    if a == b:
        return ""
    detail = f"count orig={len(a)} trans={len(b)}"
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            detail += f"; first diff at #{i}: orig={x!r} trans={y!r}"
            break
    else:
        longer = a if len(a) > len(b) else b
        detail += f"; common prefix equal, extra item: {longer[min(len(a), len(b))]!r}"
    return detail


def counter_diff(en_counter, ru_counter, limit=5):
    parts = []
    only_en = en_counter - ru_counter
    only_ru = ru_counter - en_counter
    if only_en:
        parts.append(
            "only in orig: "
            + ", ".join(f"{tok!r}x{n}" for tok, n in list(only_en.items())[:limit])
        )
    if only_ru:
        parts.append(
            "only in trans: "
            + ", ".join(f"{tok!r}x{n}" for tok, n in list(only_ru.items())[:limit])
        )
    return "; ".join(parts)


_JAR_CACHE = {}


def open_jar(path):
    if path not in _JAR_CACHE:
        zf = zipfile.ZipFile(path)
        names = zf.namelist()
        _JAR_CACHE[path] = (zf, names, set(names))
    return _JAR_CACHE[path]


def find_jar_for_stem(stem, instance):
    """Locate mods/<stem>.jar; fall back to a unique prefix match."""
    mods = instance / "mods"
    direct = mods / f"{stem}.jar"
    if direct.is_file():
        return direct
    nested = sorted(mods.rglob(f"{stem}.jar"))
    if nested:
        return nested[0]
    fuzzy = [p for p in sorted(mods.glob("*.jar"))
             if p.stem.startswith(stem) or stem.startswith(p.stem)]
    return fuzzy[0] if len(fuzzy) == 1 else None


def find_lang_entry(names, name_set, ns, which):
    """assets/<ns>/lang/<which>.json, tolerating a prefix like resourcepacks/."""
    exact = f"assets/{ns}/lang/{which}.json"
    if exact in name_set:
        return exact
    cands = [n for n in names
             if n.endswith(f"/assets/{ns}/lang/{which}.json")
             or n.endswith(f"/{ns}/lang/{which}.json")]
    return sorted(cands, key=len)[0] if cands else None


def find_jars_by_namespace(ns, instance):
    mods = instance / "mods"
    hits = []
    for jar in sorted(mods.glob("*.jar")):
        try:
            _, names, name_set = open_jar(jar)
        except zipfile.BadZipFile:
            continue
        if find_lang_entry(names, name_set, ns, "en_us"):
            hits.append(jar)
    return hits


def parse_json_text(text):
    return json.loads(text)


# --- (a) SNBT ------------------------------------------------------------

def snbt_sequences(text):
    stripped = STRING_RE.sub('""', text)
    ids = [m.group(1) if m.group(1) is not None else m.group(2)
           for m in ID_RE.finditer(text)]
    numbers = NUMBER_RE.findall(stripped)
    xs = XY_RE["x"].findall(stripped)
    ys = XY_RE["y"].findall(stripped)
    strings = [(m.start(), m.group(0)) for m in STRING_RE.finditer(text)]
    return ids, numbers, xs, ys, strings


def compare_snbt(orig_text, trans_text, label, rep):
    rep.bump("files")
    orig_lines = orig_text.splitlines()
    trans_lines = trans_text.splitlines()
    if len(orig_lines) != len(trans_lines):
        rep.err(f"{label}: line count trans={len(trans_lines)} "
                f"!= orig={len(orig_lines)}")
    o_ids, o_nums, o_x, o_y, o_strs = snbt_sequences(orig_text)
    t_ids, t_nums, t_x, t_y, t_strs = snbt_sequences(trans_text)
    for what, o_seq, t_seq in (("id: values", o_ids, t_ids),
                               ("numbers", o_nums, t_nums),
                               ("x: values", o_x, t_x),
                               ("y: values", o_y, t_y)):
        if o_seq != t_seq:
            rep.err(f"{label}: {what} sequence differs ({seq_diff(o_seq, t_seq)})")
    if len(o_strs) != len(t_strs):
        rep.err(f"{label}: string literal count trans={len(t_strs)} "
                f"!= orig={len(o_strs)}")
    for i, ((o_pos, o_raw), (_t_pos, t_raw)) in enumerate(zip(o_strs, t_strs)):
        o_amp = len(AMP_RE.findall(o_raw))
        t_amp = len(AMP_RE.findall(t_raw))
        if o_amp != t_amp:
            line = orig_text.count("\n", 0, o_pos) + 1
            rep.err(f"{label}: string #{i} (orig line {line}) &-code count "
                    f"trans={t_amp} != orig={o_amp} :: {trunc(o_raw)}")
        o_sect = len(SECT_RE.findall(o_raw))
        t_sect = len(SECT_RE.findall(t_raw))
        if o_sect != t_sect:
            line = orig_text.count("\n", 0, o_pos) + 1
            rep.warn(f"{label}: string #{i} (orig line {line}) section-sign code "
                     f"count trans={t_sect} != orig={o_sect} :: {trunc(o_raw)}")


def check_snbt(src, instance, rep):
    rep.begin("snbt")
    quests_out = src / "quests"
    if not quests_out.is_dir():
        rep.note(f"no quests/ under src — section skipped")
        return
    orig_root = instance / "config" / "ftbquests" / "quests"
    frag_groups = {}
    for path in sorted(quests_out.rglob("*.snbt")):
        rel = path.relative_to(quests_out)
        orig = orig_root / rel
        label = f"quests/{rel.as_posix()}"
        if not orig.is_file():
            matches = sorted(orig_root.rglob(path.name)) if orig_root.is_dir() else []
            if len(matches) == 1:
                rep.note(f"{label}: mirrored path not found; resolved unique "
                         f"basename match "
                         f"config/ftbquests/quests/"
                         f"{matches[0].relative_to(orig_root).as_posix()}")
                orig = matches[0]
            else:
                rep.bump("files")
                rep.err(f"{label}: no original at "
                        f"config/ftbquests/quests/{rel.as_posix()}"
                        + (f" (ambiguous basename matches: "
                           f"{len(matches)})" if matches else ""))
                continue
        try:
            compare_snbt(read_text(orig), read_text(path), label, rep)
        except (OSError, UnicodeDecodeError) as exc:
            rep.bump("files")
            rep.err(f"{label}: cannot read file: {exc}")
    for path in sorted(quests_out.rglob("*.snbtfrag")):
        m = FRAG_RE.match(path.name)
        if not m:
            rep.bump("files")
            rep.err(f"quests/{path.relative_to(quests_out).as_posix()}: "
                    f"fragment name does not match '<name>.part<N>.snbtfrag'")
            continue
        frag_groups.setdefault(m.group("key"), []).append(
            (int(m.group("n")), path))
    for key in sorted(frag_groups):
        parts = [p for _n, p in sorted(frag_groups[key])]
        names = ", ".join(p.name for p in parts)
        matches = sorted(orig_root.rglob(f"{key}.snbt"))
        label = f"quests fragments [{names}]"
        if not matches:
            rep.bump("files")
            rep.err(f"{label}: no original '{key}.snbt' under "
                    f"config/ftbquests/quests")
            continue
        try:
            joined = "".join(read_text(p) for p in parts)
            compare_snbt(read_text(matches[0]), joined,
                         f"{label} vs {matches[0].relative_to(orig_root).as_posix()}",
                         rep)
        except (OSError, UnicodeDecodeError) as exc:
            rep.bump("files")
            rep.err(f"{label}: cannot read file: {exc}")
    if not list(quests_out.rglob("*")):
        rep.note("quests/ is empty — nothing to check")


# --- (b) lang ------------------------------------------------------------

def sample_keys(keys, limit=10):
    ordered = sorted(keys)
    text = ", ".join(ordered[:limit])
    return text + (" …" if len(ordered) > limit else "")


def check_lang(src, instance, rep, strict_missing):
    rep.begin("lang")
    lang_out = src / "lang"
    if not lang_out.is_dir():
        rep.note("no lang/ under src — section skipped")
        return
    files = sorted(lang_out.rglob("*.json"))
    if not files:
        rep.note("lang/ contains no .json files — nothing to check")
        return
    for path in files:
        rep.bump("files")
        rel = path.relative_to(src).as_posix()
        stem_dir = path.parent.name
        ns = path.name
        for suffix in (".ru.json", ".json"):
            if ns.endswith(suffix):
                ns = ns[: -len(suffix)]
                break
        try:
            ru_text = read_text(path)
            ru_data = parse_json_text(ru_text)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            rep.err(f"{rel}: JSON does not parse: {exc}")
            continue
        if not isinstance(ru_data, dict):
            rep.err(f"{rel}: top-level JSON is not an object "
                    f"({type(ru_data).__name__})")
            continue
        # Locate the jar and its en_us / ru_ru entries.
        jar = None
        if stem_dir != "lang":
            jar = find_jar_for_stem(stem_dir, instance)
            if jar is None:
                rep.err(f"{rel}: no jar matching stem '{stem_dir}' under mods/")
                continue
        else:
            hits = find_jars_by_namespace(ns, instance)
            if len(hits) != 1:
                rep.err(f"{rel}: cannot resolve namespace '{ns}' to a unique "
                        f"jar (found {len(hits)}: "
                        f"{', '.join(h.name for h in hits) or 'none'})")
                continue
            jar = hits[0]
            rep.note(f"{rel}: no <jar-stem> folder; resolved via namespace "
                     f"to {jar.name}")
        try:
            _zf, names, name_set = open_jar(jar)
        except (OSError, zipfile.BadZipFile) as exc:
            rep.err(f"{rel}: cannot open jar {jar.name}: {exc}")
            continue
        ns_candidates = [ns]
        if "-" in ns:
            suffix_ns = ns.rsplit("-", 1)[-1]
            if suffix_ns and suffix_ns not in ns_candidates:
                ns_candidates.append(suffix_ns)
        en_entry = None
        resolved_ns = ns
        for cand_ns in ns_candidates:
            en_entry = find_lang_entry(names, name_set, cand_ns, "en_us")
            if en_entry is not None:
                resolved_ns = cand_ns
                break
        if en_entry is None:
            rep.err(f"{rel}: no assets/{ns}/lang/en_us.json in {jar.name}")
            continue
        if resolved_ns != ns:
            rep.note(f"{rel}: namespace '{ns}' not in {jar.name}; resolved "
                     f"to '{resolved_ns}' via '-' suffix "
                     f"(namespace-collision naming)")
        try:
            en_data = parse_json_text(
                _zf.read(en_entry).decode("utf-8-sig"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            rep.warn(f"{rel}: original en_us in {jar.name} does not parse "
                     f"({exc}); key checks skipped")
            en_data = None
        jar_ru_keys = set()
        ru_entry = find_lang_entry(names, name_set, resolved_ns, "ru_ru")
        if ru_entry is not None:
            try:
                jar_ru_data = parse_json_text(
                    _zf.read(ru_entry).decode("utf-8-sig"))
                if isinstance(jar_ru_data, dict):
                    jar_ru_keys = set(jar_ru_data)
            except (UnicodeDecodeError, json.JSONDecodeError):
                rep.warn(f"{rel}: jar ru_ru.json in {jar.name} does not parse; "
                         f"its keys ignored for coverage")
        if en_data is None or not isinstance(en_data, dict):
            if en_data is not None:
                rep.warn(f"{rel}: en_us in {jar.name} is not a JSON object; "
                         f"key checks skipped")
            continue
        en_keys = set(en_data)
        ru_keys = set(ru_data)
        extra = ru_keys - en_keys
        missing_covered = (en_keys - ru_keys) & jar_ru_keys
        missing_uncovered = en_keys - ru_keys - jar_ru_keys
        rep.bump("missing_uncovered", len(missing_uncovered))
        rep.bump("extra_keys", len(extra))
        rep.info(f"{rel}: en={len(en_keys)} trans={len(ru_keys)} "
                 f"jar_ru={len(jar_ru_keys)} "
                 f"missing_covered_by_jar={len(missing_covered)} "
                 f"missing_uncovered={len(missing_uncovered)} extra={len(extra)}")
        if extra:
            rep.err(f"{rel}: {len(extra)} key(s) not in en_us "
                    f"(extra): {sample_keys(extra)}")
        if missing_uncovered:
            msg = (f"{rel}: {len(missing_uncovered)} en_us key(s) missing from "
                   f"trans output and jar ru_ru: {sample_keys(missing_uncovered)}")
            if strict_missing:
                rep.err(msg)
            else:
                rep.warn(msg + " (warning only; use --strict-missing to fail)")
        for key in sorted(en_keys & ru_keys):
            en_val, ru_val = en_data[key], ru_data[key]
            if isinstance(en_val, str) and not isinstance(ru_val, str):
                rep.err(f"{rel}: key {key!r} value type trans="
                        f"{type(ru_val).__name__} != orig str")
                continue
            if not isinstance(en_val, str):
                continue
            en_tok = collections.Counter(LANG_TOKEN_RE.findall(en_val))
            ru_tok = collections.Counter(LANG_TOKEN_RE.findall(ru_val))
            if en_tok != ru_tok:
                rep.err(f"{rel}: key {key!r} placeholders differ "
                        f"({counter_diff(en_tok, ru_tok)})")
            en_sect = SECT_RE.findall(en_val)
            ru_sect = SECT_RE.findall(ru_val)
            if len(en_sect) != len(ru_sect):
                rep.err(f"{rel}: key {key!r} section-sign code count "
                        f"trans={len(ru_sect)} != orig={len(en_sect)}")
            elif en_sect != ru_sect:
                rep.warn(f"{rel}: key {key!r} section-sign codes reordered: "
                         f"orig={en_sect} trans={ru_sect}")


# --- (c) patchouli --------------------------------------------------------

def find_patchouli_entry(names, name_set, rest_parts):
    converted = ["en_us" if seg == "ru_ru" else seg for seg in rest_parts]
    candidates = ["/".join(converted)]
    if converted and converted[0] != "assets":
        candidates.append("assets/" + candidates[0])
    for cand in candidates:
        if cand in name_set:
            return cand
    if "en_us" in converted:
        tail = "/".join(converted[converted.index("en_us") + 1:])
        matches = [n for n in names if n.endswith(f"/en_us/{tail}")]
        if matches:
            return sorted(matches, key=len)[0]
    # book.json lives in the jar without a locale segment:
    # data/<ns>/patchouli_books/<book>/book.json
    removed = [seg for seg in rest_parts if seg != "ru_ru"]
    if "patchouli_books" in removed:
        tail = "/".join(removed[removed.index("patchouli_books"):])
        matches = [n for n in names if n.endswith(f"/{tail}")]
        if matches:
            return sorted(matches, key=len)[0]
    return None


def patchouli_ns(entry_path):
    parts = entry_path.split("/")
    if "assets" in parts:
        i = parts.index("assets")
        if i + 1 < len(parts):
            return parts[i + 1]
    if "patchouli_books" in parts:
        i = parts.index("patchouli_books")
        if i >= 1:
            return parts[i - 1]
    return None


def load_jar_lang(zf, names, name_set, ns, which):
    if not ns:
        return {}
    entry = find_lang_entry(names, name_set, ns, which)
    if entry is None:
        return {}
    try:
        data = parse_json_text(zf.read(entry).decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError, KeyError):
        return {}
    return data if isinstance(data, dict) else {}


def normalize_patch_token(token):
    """$(t:<tooltip text>) keeps its count/role even if the text is translated."""
    return "$(t:)" if token.startswith("$(t:") else token


def entry_tokens(data, lang_dict):
    """$(...)/<link:...> tokens in document order.

    String values that are translation keys present in lang_dict are
    resolved through it first (key-based books such as Botania keep all
    tokens in the lang values, not in the entry files).
    Returns (tokens, resolved_key_count).
    """
    tokens = []
    resolved = 0

    def walk(node):
        nonlocal resolved
        if isinstance(node, str):
            value = node
            if lang_dict and node in lang_dict:
                candidate = lang_dict[node]
                if isinstance(candidate, str):
                    value = candidate
                    resolved += 1
            tokens.extend(PATCH_TOKEN_RE.findall(value))
        elif isinstance(node, list):
            for item in node:
                walk(item)
        elif isinstance(node, dict):
            for item in node.values():
                walk(item)

    walk(data)
    return tokens, resolved


def check_patchouli(src, instance, rep):
    rep.begin("patchouli")
    patch_out = src / "patchouli"
    if not patch_out.is_dir():
        rep.note("no patchouli/ under src — section skipped")
        return
    files = sorted(patch_out.rglob("*.json"))
    if not files:
        rep.note("patchouli/ contains no .json files — nothing to check")
        return
    lang_cache = {}       # (id(zf), ns, which) -> dict
    trans_lang_cache = {} # (stem, ns) -> dict

    def cached_jar_lang(zf, names, name_set, ns, which):
        key = (id(zf), ns, which)
        if key not in lang_cache:
            lang_cache[key] = load_jar_lang(zf, names, name_set, ns, which)
        return lang_cache[key]

    def trans_lang_overlay(stem, ns):
        key = (stem, ns)
        if key not in trans_lang_cache:
            overlay = {}
            if ns:
                candidate = src / "lang" / stem / f"{ns}.ru.json"
                if candidate.is_file():
                    try:
                        data = parse_json_text(read_text(candidate))
                        if isinstance(data, dict):
                            overlay = data
                    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
                        overlay = {}
            trans_lang_cache[key] = overlay
        return trans_lang_cache[key]

    for path in files:
        rep.bump("files")
        rel = path.relative_to(src).as_posix()
        parts = path.relative_to(patch_out).parts
        stem = parts[0] if len(parts) > 1 else ""
        try:
            ru_text = read_text(path)
            ru_data = parse_json_text(ru_text)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            rep.err(f"{rel}: JSON does not parse: {exc}")
            continue
        if not stem or stem == path.name:
            rep.err(f"{rel}: expected layout patchouli/<jar-stem>/... "
                    f"(no jar-stem folder)")
            continue
        jar = find_jar_for_stem(stem, instance)
        if jar is None:
            rep.err(f"{rel}: no jar matching stem '{stem}' under mods/")
            continue
        try:
            zf, names, name_set = open_jar(jar)
        except (OSError, zipfile.BadZipFile) as exc:
            rep.err(f"{rel}: cannot open jar {jar.name}: {exc}")
            continue
        en_entry = find_patchouli_entry(names, name_set, list(parts[1:]))
        if en_entry is None:
            rep.err(f"{rel}: no en_us original in {jar.name} for this path "
                    f"(expected .../en_us/... entry mirroring the output)")
            continue
        try:
            en_text = zf.read(en_entry).decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            rep.warn(f"{rel}: original {en_entry} in {jar.name} is not "
                     f"UTF-8 ({exc}); token check skipped")
            continue
        ns = patchouli_ns(en_entry)
        en_lang = cached_jar_lang(zf, names, name_set, ns, "en_us")
        try:
            en_data = parse_json_text(en_text)
        except json.JSONDecodeError as exc:
            rep.warn(f"{rel}: original en_us in {jar.name} does not parse "
                     f"({exc}); token check still applied to raw text")
            en_data = None
        if en_data is not None:
            en_tok, en_resolved = entry_tokens(en_data, en_lang)
            jar_ru_lang = cached_jar_lang(zf, names, name_set, ns, "ru_ru")
            resolution = dict(en_lang)
            resolution.update(jar_ru_lang)
            resolution.update(trans_lang_overlay(stem, ns))
            ru_tok, _ru_resolved = entry_tokens(ru_data, resolution)
        else:
            en_tok = PATCH_TOKEN_RE.findall(en_text)
            ru_tok = PATCH_TOKEN_RE.findall(ru_text)
            en_resolved = 0
        rep.bump("tokens_orig", len(en_tok))
        rep.bump("en_keys_resolved", en_resolved)
        if en_tok == ru_tok:
            continue
        if collections.Counter(en_tok) == collections.Counter(ru_tok):
            rep.warn(f"{rel}: $(...)/<link:...> tokens reordered "
                     f"(orig {len(en_tok)} token(s))")
        elif (collections.Counter(normalize_patch_token(t) for t in en_tok)
              == collections.Counter(normalize_patch_token(t) for t in ru_tok)):
            rep.bump("tooltip_text_files", 1)
            rep.warn(f"{rel}: $(...)/<link:...> tokens differ only inside "
                     f"$(t:...) tooltip text (token count preserved): "
                     f"({counter_diff(collections.Counter(en_tok), collections.Counter(ru_tok))})")
        else:
            rep.err(f"{rel}: $(...)/<link:...> tokens differ "
                    f"orig={len(en_tok)} trans={len(ru_tok)} "
                    f"({counter_diff(collections.Counter(en_tok), collections.Counter(ru_tok))})")


# --- (d) kubejs -----------------------------------------------------------

def node_version(node):
    try:
        out = subprocess.run([node, "--version"], capture_output=True,
                             text=True, encoding="utf-8", errors="replace")
        return out.stdout.strip().splitlines()[0] if out.stdout.strip() else node
    except OSError:
        return node


def check_kubejs(src, instance, rep, node):
    rep.begin("kubejs")
    kube_out = src / "kubejs"
    if not kube_out.is_dir():
        rep.note("no kubejs/ under src — section skipped")
        return
    files = sorted(kube_out.rglob("*.js"))
    if not files:
        rep.note("kubejs/ contains no .js files — nothing to check")
        return
    if node is None:
        rep.note(f"node not found in PATH — kubejs syntax check skipped "
                 f"for {len(files)} file(s) (skip-with-note, not an error)")
        rep.bump("skipped_no_node", len(files))
        return
    for path in files:
        rep.bump("files")
        rel = path.relative_to(src).as_posix()
        try:
            result = subprocess.run(
                [node, "--check", str(path)], capture_output=True, text=True,
                encoding="utf-8", errors="replace")
        except OSError as exc:
            rep.err(f"{rel}: failed to run node --check: {exc}")
            continue
        if result.returncode != 0:
            detail = (result.stderr or result.stdout).strip().splitlines()
            detail = " | ".join(trunc(line, 160) for line in detail[:2])
            rep.err(f"{rel}: node --check failed: {detail}")


# --- CLI ------------------------------------------------------------------

def default_src():
    here = Path(__file__).resolve().parent
    # <src>/build-tools/validate_ru.py -> default src is <src>
    return here.parent if here.name == "build-tools" else Path.cwd()


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Validate Verdant Idea RU outputs against originals.")
    parser.add_argument("--src", "--src-dir", dest="src", default=None,
                        help="translated output root (default: parent of "
                             "build-tools/, i.e. next to this script's folder)")
    parser.add_argument("--instance", dest="instance", default=DEFAULT_INSTANCE,
                        help="instance minecraft dir with mods/, config/, "
                             f"kubejs/ (default: {DEFAULT_INSTANCE})")
    parser.add_argument("--only", default=None,
                        help="comma-separated sections: " + ",".join(SECTION_ORDER))
    parser.add_argument("--strict-missing", action="store_true",
                        help="treat lang keys missing from both the output "
                             "and the jar ru_ru as errors (default: warnings)")
    parser.add_argument("--no-node-check", action="store_true",
                        help="skip kubejs node --check even if node exists")
    parser.add_argument("--max-report", type=int, default=200,
                        help="max error/warning lines printed (default 200; "
                             "summary counts always show full totals)")
    args = parser.parse_args(argv)

    if args.only:
        wanted = [s.strip().lower() for s in args.only.split(",") if s.strip()]
        unknown = [s for s in wanted if s not in SECTION_ORDER]
        if unknown:
            parser.error(f"unknown section(s): {', '.join(unknown)} "
                         f"(valid: {', '.join(SECTION_ORDER)})")
        sections = [s for s in SECTION_ORDER if s in wanted]
    else:
        sections = list(SECTION_ORDER)

    src = Path(args.src).expanduser() if args.src else default_src()
    instance = Path(args.instance).expanduser()
    if not src.is_dir():
        print(f"error: --src is not a directory: {src}", file=sys.stderr)
        return 2
    if not instance.is_dir():
        print(f"error: --instance is not a directory: {instance}",
              file=sys.stderr)
        return 2

    node = None
    if "kubejs" in sections and not args.no_node_check:
        node = shutil.which("node")

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    rep = Reporter(max_report=max(0, args.max_report))
    print("Verdant Idea RU validation")
    print(f"src:      {src}")
    print(f"instance: {instance}")
    print(f"sections: {', '.join(sections)}")
    if "kubejs" in sections:
        print(f"node:     {node_version(node) if node else 'NOT FOUND (kubejs check will be skipped with a note)'}")

    if "snbt" in sections:
        check_snbt(src, instance, rep)
    if "lang" in sections:
        check_lang(src, instance, rep, args.strict_missing)
    if "patchouli" in sections:
        check_patchouli(src, instance, rep)
    if "kubejs" in sections:
        check_kubejs(src, instance, rep, node)

    suppressed_err = len(rep.errors) - rep._err_printed
    suppressed_warn = len(rep.warnings) - rep._warn_printed
    print("SUMMARY")
    for name in sections:
        sec = rep.sections.get(name, {})
        extra_bits = []
        if name == "lang":
            extra_bits.append(f"missing_uncovered={sec.get('missing_uncovered', 0)}")
            extra_bits.append(f"extra_keys={sec.get('extra_keys', 0)}")
        if name == "patchouli":
            extra_bits.append(f"orig_tokens={sec.get('tokens_orig', 0)}")
            extra_bits.append(f"en_keys_resolved={sec.get('en_keys_resolved', 0)}")
            extra_bits.append(f"tooltip_text_files={sec.get('tooltip_text_files', 0)}")
        if name == "kubejs":
            extra_bits.append(f"skipped_no_node={sec.get('skipped_no_node', 0)}")
        bits = " ".join(extra_bits)
        print(f"  {name}: files={sec.get('files', 0)} "
              f"errors={sec.get('errors', 0)} warnings={sec.get('warnings', 0)}"
              + (f" {bits}" if bits else ""))
    print(f"  TOTAL: errors={len(rep.errors)} warnings={len(rep.warnings)} "
          f"notes={len(rep.notes)}")
    if suppressed_err:
        print(f"  ({suppressed_err} further error line(s) not printed; "
              f"raise --max-report to see them)")
    if suppressed_warn:
        print(f"  ({suppressed_warn} further warning line(s) not printed; "
              f"raise --max-report to see them)")
    if rep.errors:
        print("RESULT: FAIL")
        return 1
    print("RESULT: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
