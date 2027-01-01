#!/usr/bin/env python3
"""Assemble Verdant Idea RU deliverables from per-agent translation outputs.

Inputs (under --src BASE, default: parent dir of this script's folder,
i.e. the `verdant-ru` staging tree):
    quests\\    translated .snbt / .snbtfrag outputs
    lang\\      <jar-stem>\\<ns>.ru.json files (incl. sodium collision files)
    kubejs\\    mirrored kubejs tree (startup_scripts\\, server_scripts\\, data\\, ...)
    patchouli\\ <jar-stem>\\assets\\<ns>\\patchouli_books\\<book>\\ru_ru\\** outputs
    qa\\extra\\  same sub-layouts as above (extra outputs from QA agents)

Outputs (under --out OUTDIR, default: <BASE>\\build-out):
    VerdantIdea-RU.zip                       resource pack (pack_format 15)
    quests-ready\\config\\ftbquests\\quests\\  copy of the original quests tree
                                             with translated .snbt substituted
    kubejs-ready\\                           mirrored kubejs tree, ready to copy
                                             over the instance's kubejs\\ folder

Stdlib only. Re-runnable/idempotent: quests-ready\\ and kubejs-ready\\ are
rebuilt from scratch and the zip is rewritten deterministically.
Missing/partial inputs are tolerated: warnings are printed and the script
still exits 0. It exits non-zero only if the zip cannot be written.

Usage:
    python build_ru_pack.py [--src BASE] [--out OUTDIR] [--orig-quests DIR]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import zipfile
from pathlib import Path

PACK_FORMAT = 15  # Minecraft 1.20.1
ZIP_NAME = "VerdantIdea-RU.zip"
DEFAULT_ORIG_QUESTS = (
    r"C:\Users\macto\AppData\Roaming\FreesmLauncher\instances"
    r"\Verdant Idea\minecraft\config\ftbquests\quests"
)
PART_RE = re.compile(r"^(?P<base>.+)\.part(?P<n>\d+)\.snbtfrag$", re.IGNORECASE)
FIXED_ZIP_DATE = (1980, 1, 1, 0, 0, 0)  # deterministic zip bytes on re-runs


class Report:
    def __init__(self) -> None:
        self.warnings: list[str] = []

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)
        print(f"  [warn] {msg}")


def existing_roots(src: Path, name: str) -> list[Path]:
    """Main root plus the qa\\extra mirror of the same layout, if present."""
    roots = []
    for cand in (src / name, src / "qa" / "extra" / name):
        if cand.is_dir():
            roots.append(cand)
    return roots


def iter_files(roots: list[Path]):
    for root in roots:
        if not root.is_dir():
            continue
        for path in sorted(root.rglob("*")):
            if path.is_file():
                yield root, path


def rel_parts(root: Path, path: Path) -> tuple[str, ...]:
    return path.relative_to(root).parts


# --------------------------------------------------------------------------
# Lang: union-merge every lang output per namespace into ru_ru.json content.
# --------------------------------------------------------------------------
def lang_namespace(path: Path) -> str | None:
    name = path.name
    low = name.lower()
    if low == "ru_ru.json":
        parent = path.parent
        if parent.name == "lang" and parent.parent.name:
            return parent.parent.name  # .../<ns>/lang/ru_ru.json
        return parent.name or None  # .../<ns>/ru_ru.json
    for suffix in (".ru.json", "_ru_ru.json", "_ru.json"):
        if low.endswith(suffix) and len(name) > len(suffix):
            return name[: -len(suffix)]  # <ns>.ru.json (sodium, agricraft, ...)
    # Generic fallback: .../<ns>/lang/<file>.json, else the file stem.
    if path.parent.name == "lang" and path.parent.parent.name:
        return path.parent.parent.name
    return path.stem or None


def collect_lang(src: Path, rep: Report) -> dict[str, dict]:
    merged: dict[str, dict] = {}
    found = ok = bad = overridden = 0
    for _root, path in iter_files(existing_roots(src, "lang")):
        if path.suffix.lower() != ".json":
            continue
        found += 1
        ns = lang_namespace(path)
        if not ns:
            rep.warn(f"lang: cannot determine namespace, skipped: {path}")
            bad += 1
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as exc:
            rep.warn(f"lang: unreadable/invalid JSON, skipped: {path} ({exc})")
            bad += 1
            continue
        if not isinstance(data, dict):
            rep.warn(f"lang: top level is not a JSON object, skipped: {path}")
            bad += 1
            continue
        bucket = merged.setdefault(ns, {})
        for key, value in data.items():
            if key in bucket and bucket[key] != value:
                overridden += 1  # union merge: later wins, nothing is dropped
            bucket[key] = value
        ok += 1

    print(f"lang: {found} file(s) found, {ok} merged, {bad} skipped, "
          f"{overridden} key(s) overridden by a later file (union merge, no keys dropped)")
    for ns in sorted(merged):
        print(f"  lang[{ns}]: {len(merged[ns])} keys")
    if not found:
        rep.warn("lang: no output files found under lang\\ (or qa\\extra\\lang\\)")
    return merged


# --------------------------------------------------------------------------
# Patchouli: normalize mirrored outputs to assets/<ns>/patchouli_books/.../ru_ru/**
# --------------------------------------------------------------------------
def patchouli_target(root: Path, path: Path) -> str | None:
    parts = list(rel_parts(root, path))
    if "patchouli_books" in parts:
        i = parts.index("patchouli_books")
        if i == 0 or parts[i - 1] == "assets":
            return None
        ns = parts[i - 1]
        rest = ["ru_ru" if p == "en_us" else p for p in parts[i + 1:]]
        if "ru_ru" not in rest:
            if not rest:
                return None
            rest = [rest[0], "ru_ru", *rest[1:]]  # insert after the book name
        return "/".join(["assets", ns, "patchouli_books", *rest])
    if "assets" in parts and "patchouli_books" in parts:
        joined = "/".join("ru_ru" if p == "en_us" else p for p in parts)
        return joined
    return None


def collect_patchouli(src: Path, rep: Report) -> dict[str, Path]:
    targets: dict[str, Path] = {}
    found = bad = dupes = 0
    for root, path in iter_files(existing_roots(src, "patchouli")):
        if path.suffix.lower() != ".json":
            continue
        found += 1
        target = patchouli_target(root, path)
        if target is None:
            rep.warn(f"patchouli: no patchouli_books path found, skipped: {path}")
            bad += 1
            continue
        try:
            json.loads(path.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as exc:
            rep.warn(f"patchouli: invalid JSON, skipped: {path} ({exc})")
            bad += 1
            continue
        if target in targets:
            dupes += 1
        targets[target] = path  # later root (qa\\extra) wins on duplicates
    print(f"patchouli: {found} file(s) found, {len(targets)} to pack, "
          f"{bad} skipped, {dupes} duplicate target(s) overwritten by later file")
    if not found:
        rep.warn("patchouli: no output files found under patchouli\\ (or qa\\extra\\patchouli\\)")
    return targets


# --------------------------------------------------------------------------
# Zip: pack.mcmeta + lang + patchouli, deterministic entry order/timestamps.
# --------------------------------------------------------------------------
def build_zip(out_dir: Path, lang: dict[str, dict],
              patchouli: dict[str, Path], rep: Report) -> Path:
    entries: dict[str, bytes] = {}
    mcmeta = {"pack": {"pack_format": PACK_FORMAT,
                       "description": "Verdant Idea \u2014 \u0440\u0443\u0441\u0441\u043a\u0438\u0439 \u044f\u0437\u044b\u043a"}}
    entries["pack.mcmeta"] = json.dumps(mcmeta, ensure_ascii=False, indent=2).encode("utf-8")

    for ns in sorted(lang):
        text = json.dumps(lang[ns], ensure_ascii=False, indent=2, sort_keys=True)
        entries[f"assets/{ns}/lang/ru_ru.json"] = text.encode("utf-8")

    for arcname in sorted(patchouli):
        try:
            entries[arcname] = patchouli[arcname].read_bytes()
        except OSError as exc:
            rep.warn(f"patchouli: cannot read {patchouli[arcname]} ({exc}); left out of zip")

    zip_path = out_dir / ZIP_NAME
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for arcname in sorted(entries):
            info = zipfile.ZipInfo(arcname, date_time=FIXED_ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, entries[arcname])
    print(f"zip: wrote {zip_path} ({len(entries)} entries: pack.mcmeta + "
          f"{len(lang)} lang file(s) + {len(patchouli)} patchouli file(s))")
    return zip_path


# --------------------------------------------------------------------------
# KubeJS: mirror outputs tree into kubejs-ready\ (copy over instance kubejs\).
# --------------------------------------------------------------------------
def build_kubejs_ready(src: Path, out_dir: Path, rep: Report) -> int:
    dest_root = out_dir / "kubejs-ready"
    planned: dict[Path, Path] = {}  # dest -> source (later root wins)
    for root in existing_roots(src, "kubejs"):
        base = root
        # Tolerate a wrapper: kubejs\\kubejs\\... with kubejs as the only child.
        children = list(root.iterdir())
        if len(children) == 1 and children[0].is_dir() and children[0].name == "kubejs":
            base = children[0]
        for path in sorted(base.rglob("*")):
            if path.is_file():
                planned[dest_root / path.relative_to(base)] = path

    dest_root.mkdir(parents=True, exist_ok=True)
    copied = 0
    for dest, source in sorted(planned.items()):
        try:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, dest)
            copied += 1
        except OSError as exc:
            rep.warn(f"kubejs: cannot copy {source} -> {dest} ({exc})")
    print(f"kubejs: {len(planned)} file(s) found, {copied} copied to kubejs-ready\\")
    if not planned:
        rep.warn("kubejs: no output files found under kubejs\\ (or qa\\extra\\kubejs\\)")
    return copied


# --------------------------------------------------------------------------
# Quests: copy the original tree, then substitute translated .snbt files.
# Beauty fragments (*.partN.snbtfrag) are concatenated in part order.
# --------------------------------------------------------------------------
def find_orig_quests(src: Path, explicit: str | None) -> Path | None:
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit))
    env = os.environ.get("VERDANT_ORIG_QUESTS")
    if env:
        candidates.append(Path(env))
    candidates += [
        src / "original-quests",
        src / "orig-quests",
        src / "original" / "config" / "ftbquests" / "quests",
        src / "config" / "ftbquests" / "quests",  # --src points at an instance
        Path(DEFAULT_ORIG_QUESTS),
    ]
    for cand in candidates:
        if cand.is_dir():
            return cand
    return None


def quest_target_parts(parts: tuple[str, ...]) -> tuple[str, ...]:
    """misc\\<rel> -> <rel>; anything else keeps its relative path."""
    if parts and parts[0].lower() == "misc":
        return parts[1:]
    return parts


def collect_quest_outputs(src: Path, rep: Report, orig: Path | None = None):
    """Return ({target_rel_posix: source_path}, {target_rel_posix: [(n, part path)]}).

    `misc\\<rel>` maps to `<rel>`, except that a flattened misc file whose
    rel path does not exist in the original tree but whose basename matches
    a unique original file (e.g. misc\\botania_flowers.snbt ->
    reward_tables\\botania_flowers.snbt) targets that original rel path.
    """
    orig_rels: set[str] = set()
    by_basename: dict[str, list[str]] = {}
    if orig is not None:
        for path in sorted(orig.rglob("*")):
            if path.is_file():
                rel_posix = path.relative_to(orig).as_posix()
                orig_rels.add(rel_posix)
                by_basename.setdefault(path.name.lower(), []).append(rel_posix)

    def resolve(logical_parts: tuple[str, ...], filename: str) -> str:
        logical = "/".join(logical_parts)
        if orig_rels and logical not in orig_rels:
            matches = by_basename.get(filename.lower(), [])
            if len(matches) == 1:
                return matches[0]
            if len(matches) > 1:
                rep.warn(f"quests: {filename} matches multiple original files "
                         f"{matches}; using rel path {logical!r}")
        return logical

    direct: dict[str, Path] = {}
    fragments: dict[str, list[tuple[int, Path]]] = {}
    found = ignored = 0
    for root, path in iter_files(existing_roots(src, "quests")):
        rel = rel_parts(root, path)
        match = PART_RE.match(path.name)
        if match:
            found += 1
            logical_dir = quest_target_parts(rel[:-1])
            base = match.group("base")
            # the_beauty_of_botany fragments live in chapters\ in the original tree
            if base.lower() == "the_beauty_of_botany" and not logical_dir:
                logical_dir = ("chapters",)
            target = resolve((*logical_dir, f"{base}.snbt"), f"{base}.snbt")
            fragments.setdefault(target, []).append((int(match.group("n")), path))
        elif path.name.lower().endswith(".snbt"):
            found += 1
            target = resolve(quest_target_parts(rel), path.name)
            if target in direct:
                rep.warn(f"quests: duplicate target {target!r}, later file wins: {path}")
            direct[target] = path
        elif path.name.lower().endswith(".snbtfrag"):
            found += 1
            rep.warn(f"quests: stray .snbtfrag without part number, skipped: {path}")
            ignored += 1
        else:
            ignored += 1
    print(f"quests outputs: {found} translated file(s) used ({len(direct)} direct .snbt, "
          f"{len(fragments)} merged fragment group(s)), {ignored} other file(s) ignored")
    return direct, fragments


def build_quests_ready(src: Path, out_dir: Path, orig_quests: str | None,
                       rep: Report) -> int:
    dest_root = out_dir / "quests-ready" / "config" / "ftbquests" / "quests"
    dest_root.mkdir(parents=True, exist_ok=True)

    orig = find_orig_quests(src, orig_quests)
    orig_count = 0
    if orig is not None:
        for path in sorted(orig.rglob("*")):
            if path.is_file():
                dest = dest_root / path.relative_to(orig)
                try:
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(path, dest)
                    orig_count += 1
                except OSError as exc:
                    rep.warn(f"quests: cannot copy original {path} ({exc})")
        print(f"quests: copied original tree ({orig_count} files) from {orig}")
    else:
        rep.warn("quests: original quests tree not found (looked in --orig-quests, "
                 "$VERDANT_ORIG_QUESTS, <src>\\original-quests, <src>\\config\\ftbquests\\quests "
                 f"and {DEFAULT_ORIG_QUESTS}); quests-ready\\ will contain only translated files")

    direct, fragments = collect_quest_outputs(src, rep, orig)
    substituted = 0
    for target, source in sorted(direct.items()):
        dest = dest_root / Path(*target.split("/"))
        try:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, dest)
            substituted += 1
        except OSError as exc:
            rep.warn(f"quests: cannot copy {source} -> {dest} ({exc})")

    for target, parts in sorted(fragments.items()):
        parts.sort(key=lambda item: item[0])
        numbers = [n for n, _ in parts]
        missing = [n for n in range(1, max(numbers) + 1) if n not in numbers]
        if missing:
            rep.warn(f"quests: {target}: missing fragment part(s) {missing} "
                     f"(have {numbers}); merging what exists")
        try:
            blob = b"".join(p.read_bytes() for _, p in parts)
        except OSError as exc:
            rep.warn(f"quests: cannot read fragments for {target} ({exc}); skipped")
            continue
        dest = dest_root / Path(*target.split("/"))
        try:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(blob)
            substituted += 1
            print(f"  quests: merged {len(parts)} fragment(s) -> {target} "
                  f"({len(blob)} bytes, parts {numbers})")
        except OSError as exc:
            rep.warn(f"quests: cannot write {dest} ({exc})")

    print(f"quests: {substituted} translated file(s) substituted into quests-ready\\ "
          f"(over {orig_count} original file(s))")
    if not direct and not fragments:
        rep.warn("quests: no translated .snbt/.snbtfrag outputs found under quests\\ "
                 "(or qa\\extra\\quests\\)")
    return substituted


# --------------------------------------------------------------------------
def clean_dir(path: Path, out_dir: Path, rep: Report) -> None:
    """Remove a previously built output dir (direct child of --out only)."""
    if path.parent.resolve() != out_dir.resolve():
        rep.warn(f"refusing to clean unexpected path: {path}")
        return
    if path.is_dir():
        shutil.rmtree(path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Assemble Verdant Idea RU resource pack zip, quests-ready\\ and kubejs-ready\\.")
    script_dir = Path(__file__).resolve().parent
    parser.add_argument("--src", default=str(script_dir.parent),
                        help="staging tree with quests\\ lang\\ kubejs\\ patchouli\\ qa\\extra\\ "
                             "(default: parent of this script's folder)")
    parser.add_argument("--out", default=None,
                        help="output directory (default: <src>\\build-out)")
    parser.add_argument("--orig-quests", default=None,
                        help="original config\\ftbquests\\quests tree to copy "
                             "(default: env $VERDANT_ORIG_QUESTS or the known Verdant Idea instance)")
    args = parser.parse_args(argv)

    src = Path(args.src).expanduser().resolve()
    out_dir = Path(args.out).expanduser().resolve() if args.out else src / "build-out"
    rep = Report()

    print(f"src: {src}")
    print(f"out: {out_dir}")
    if not src.is_dir():
        rep.warn(f"--src does not exist or is not a directory: {src}; "
                 "treating all inputs as missing")

    # Safety: never let --out be an input root or a rebuilt dir escape --out.
    for name in ("quests", "lang", "kubejs", "patchouli"):
        bad = src / name
        if out_dir == bad or bad in out_dir.parents:
            print(f"error: --out must not be inside input folder {bad}", file=sys.stderr)
            return 1
    if out_dir == src or out_dir == Path(out_dir.anchor):
        print("error: refusing --out equal to --src or a filesystem root", file=sys.stderr)
        return 1

    try:
        out_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print(f"error: cannot create output directory {out_dir}: {exc}", file=sys.stderr)
        return 1

    # Idempotent rebuild of the folder deliverables.
    clean_dir(out_dir / "quests-ready", out_dir, rep)
    clean_dir(out_dir / "kubejs-ready", out_dir, rep)

    lang = collect_lang(src, rep)
    patchouli = collect_patchouli(src, rep)
    try:
        build_zip(out_dir, lang, patchouli, rep)
    except OSError as exc:
        print(f"error: cannot write zip {out_dir / ZIP_NAME}: {exc}", file=sys.stderr)
        return 1

    build_quests_ready(src, out_dir, args.orig_quests, rep)
    build_kubejs_ready(src, out_dir, rep)

    if rep.warnings:
        print(f"\ndone with {len(rep.warnings)} warning(s) (missing/partial inputs are OK):")
        for msg in rep.warnings:
            print(f"  - {msg}")
    else:
        print("\ndone, no warnings")
    return 0


if __name__ == "__main__":
    sys.exit(main())
