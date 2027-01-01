#!/usr/bin/env python3
"""Patch plain-text GUI labels in MBD2 .mb multiblock binaries (Eco-Stabilizer).

Format (reverse-engineered, verified by a full strict parse to EOF):
  A .mb file is one uncompressed, big-endian Minecraft NBT document:
  root = TAG_Compound (0x0A) with empty name, no trailer/checksum.
  Every string is TAG_String (0x08): 1-byte type, then a name as
  u16-BE byte-length + (modified) UTF-8 bytes, then the value as
  u16-BE *byte* length + modified UTF-8 bytes. Example (ecostabilizer.mb):
      08 0004 "text" 0016 "Groundwork Stage Tasks"      (0x16 = 22)
      08 0013 "lastComponent" 0026 '{"translate":"..."}' (0x26 = 38)
  So patching a value = splice in the new bytes and rewrite its
  2-byte BE length prefix. Nothing else in the file changes length.

Only TAG_String values whose field name is exactly "text" (the widget
label under .../data/textTexture/text) and whose value is a known
English label are patched. {"translate": ...} strings (fields "p" /
"lastComponent") are left byte-identical: they resolve through the
wasteland ru_ru.json lang supplement (G4), not through this patch.

Russian texts are taken from qa/extra/kubejs/assets/wasteland/lang/
ru_ru.json.g4-backup (literal-English keys). Outputs are patched
*copies* in qa/mb-fix/ only; the instance files are read, never written.

Usage:  python patch_mb_labels.py [--src-dir DIR] [--out-dir DIR] [--g4 FILE]
Verification (re-parse, prefix/length and all-other-bytes checks) runs
automatically after patching; the script exits non-zero on any failure.
"""

import argparse
import json
import struct
import sys
from dataclasses import dataclass
from pathlib import Path

# Plain (non-translate) widget `text` labels to patch.
TARGETS = [
    "Groundwork Stage Tasks",
    "Biomass Stage Tasks",
    "Habitation Stage Tasks",
    "Biosphere Stage Tasks",
    "Automation",
    "Upgrade Modules",
]

# Fallback (Q2 terminology) used only if a key is absent from the G4 backup;
# all six keys are in fact present there.
FALLBACK_RU = {
    "Groundwork Stage Tasks": "Задачи этапа подготовки",
    "Biomass Stage Tasks": "Задачи этапа биомассы",
    "Habitation Stage Tasks": "Задачи этапа обитания",
    "Biosphere Stage Tasks": "Задачи этапа биосферы",
    "Automation": "Автоматизация",
    "Upgrade Modules": "Модули улучшений",
}

FILES = ["ecostabilizer.mb", "improved_ecostabilizer.mb"]

STAGING_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SRC_DIR = Path(
    r"C:\Users\macto\AppData\Roaming\FreesmLauncher\instances\Verdant Idea"
    r"\minecraft\ldlib\assets\mbd2\multiblock"
)
DEFAULT_OUT_DIR = STAGING_ROOT / "qa" / "mb-fix"
DEFAULT_G4 = (
    STAGING_ROOT
    / "qa" / "extra" / "kubejs" / "assets" / "wasteland" / "lang"
    / "ru_ru.json.g4-backup"
)


# --- Java modified UTF-8 (as used by NBT / DataOutput.writeUTF) ---

def encode_mutf8(text: str) -> bytes:
    out = bytearray()
    for ch in text:
        cp = ord(ch)
        if cp > 0xFFFF:  # astral: encode the surrogate pair, CESU-style
            cp -= 0x10000
            for unit in (0xD800 + (cp >> 10), 0xDC00 + (cp & 0x3FF)):
                out += bytes((0xE0 | (unit >> 12), 0x80 | ((unit >> 6) & 0x3F), 0x80 | (unit & 0x3F)))
        elif cp < 0x80 and cp != 0:
            out.append(cp)
        elif cp < 0x800:  # includes U+0000 -> C0 80, and all Cyrillic
            out += bytes((0xC0 | (cp >> 6), 0x80 | (cp & 0x3F)))
        else:
            out += bytes((0xE0 | (cp >> 12), 0x80 | ((cp >> 6) & 0x3F), 0x80 | (cp & 0x3F)))
    return bytes(out)


def decode_mutf8(raw: bytes) -> str:
    units = []
    i = 0
    while i < len(raw):
        b0 = raw[i]
        if b0 < 0x80:
            units.append(b0); i += 1
        elif b0 & 0xE0 == 0xC0:
            units.append(((b0 & 0x1F) << 6) | (raw[i + 1] & 0x3F)); i += 2
        elif b0 & 0xF0 == 0xE0:
            units.append(((b0 & 0x0F) << 12) | ((raw[i + 1] & 0x3F) << 6) | (raw[i + 2] & 0x3F)); i += 3
        else:
            raise ValueError(f"bad modified-UTF8 lead byte 0x{b0:02x} at {i}")
    # Recombine surrogate pairs (only from astral MUTF-8 encoding).
    chars, j = [], 0
    while j < len(units):
        u = units[j]
        if 0xD800 <= u <= 0xDBFF and j + 1 < len(units) and 0xDC00 <= units[j + 1] <= 0xDFFF:
            chars.append(chr(0x10000 + ((u - 0xD800) << 10) + (units[j + 1] - 0xDC00))); j += 2
        else:
            chars.append(chr(u)); j += 1
    return "".join(chars)


# --- Strict NBT parser (records every TAG_String value location) ---

@dataclass
class StringTag:
    path: str
    field: str          # leaf field name ("text", "p", "lastComponent", ...)
    value: str
    len_offset: int     # offset of the 2-byte BE length prefix of the value
    value_offset: int   # offset of the first value byte
    byte_len: int

    @property
    def end_offset(self) -> int:
        return self.value_offset + self.byte_len


class NbtParser:
    def __init__(self, data: bytes):
        self.data = data
        self.pos = 0
        self.strings: list[StringTag] = []

    def _take(self, n: int) -> bytes:
        chunk = self.data[self.pos:self.pos + n]
        if len(chunk) != n:
            raise ValueError(f"unexpected EOF at {self.pos} (wanted {n} bytes)")
        self.pos += n
        return chunk

    def _u8(self) -> int:
        return self._take(1)[0]

    def _i32(self) -> int:
        return struct.unpack(">i", self._take(4))[0]

    def _str_bytes(self) -> tuple[str, int, int]:
        """NBT string: u16 BE byte length + bytes. Returns (text, len_off, val_off)."""
        len_off = self.pos
        (n,) = struct.unpack(">H", self._take(2))
        val_off = self.pos
        text = decode_mutf8(self._take(n))
        return text, len_off, val_off

    def parse_document(self) -> list[StringTag]:
        root_type = self._u8()
        if root_type != 10:
            raise ValueError(f"root tag is {root_type}, expected TAG_Compound (10)")
        root_name, _, _ = self._str_bytes()
        self._payload(10, "/" + root_name)
        if self.pos != len(self.data):
            raise ValueError(f"trailing bytes: parsed {self.pos} of {len(self.data)}")
        return self.strings

    def _payload(self, tag: int, path: str) -> None:
        if tag == 1:
            self._take(1)
        elif tag == 2:
            self._take(2)
        elif tag in (3, 5):
            self._take(4)
        elif tag in (4, 6):
            self._take(8)
        elif tag == 7:
            self._take(self._i32())
        elif tag == 8:
            text, len_off, val_off = self._str_bytes()
            field = path.rsplit("/", 1)[-1].split("[", 1)[0]
            self.strings.append(StringTag(
                path=path, field=field, value=text,
                len_offset=len_off, value_offset=val_off,
                byte_len=self.pos - val_off,
            ))
        elif tag == 9:
            elem_type = self._u8()
            count = self._i32()
            if count < 0:
                raise ValueError(f"negative list length at {path}")
            for i in range(count):
                self._payload(elem_type, f"{path}[{i}]")
        elif tag == 10:
            while True:
                child_type = self._u8()
                if child_type == 0:
                    break
                name, _, _ = self._str_bytes()
                self._payload(child_type, f"{path}/{name}")
        elif tag == 11:
            self._take(4 * self._i32())
        elif tag == 12:
            self._take(8 * self._i32())
        else:
            raise ValueError(f"unknown tag type {tag} at offset {self.pos - 1} ({path})")


def is_target(tag: StringTag, mapping: dict[str, str]) -> bool:
    # Plain widget label only: leaf field exactly "text", value not a
    # {"translate": ...} JSON string, and a known target.
    return tag.field == "text" and tag.value in mapping and not tag.value.startswith("{")


def patch_bytes(data: bytes, mapping: dict[str, str]) -> tuple[bytes, list[StringTag]]:
    """Splice replacements (with fixed 2-byte BE prefixes) into a copy."""
    tags = NbtParser(data).parse_document()
    targets = [t for t in tags if is_target(t, mapping)]
    if not targets:
        raise ValueError("no plain 'text' targets found - already patched or wrong file?")
    out = bytearray()
    cursor = 0
    for t in targets:  # parser records in file order
        assert t.len_offset >= cursor, "overlapping replacements"
        new_raw = encode_mutf8(mapping[t.value])
        if len(new_raw) > 0xFFFF:
            raise ValueError(f"replacement too long: {t.value!r}")
        out += data[cursor:t.len_offset]
        out += struct.pack(">H", len(new_raw))
        out += new_raw
        cursor = t.end_offset
    out += data[cursor:]
    return bytes(out), targets


def stripped(data: bytes, tags: list[StringTag], indices: set[int]) -> bytes:
    """Data with the given string segments (prefix+value) removed."""
    out, cursor = bytearray(), 0
    for i in sorted(indices):
        t = tags[i]
        out += data[cursor:t.len_offset]
        cursor = t.end_offset
    out += data[cursor:]
    return bytes(out)


def verify(src: bytes, dst: bytes, mapping: dict[str, str], src_tags: list[StringTag]) -> list[StringTag]:
    """Re-parse dst and check it differs from src only at the target strings."""
    dst_tags = NbtParser(dst).parse_document()  # strict: must end exactly at EOF
    if len(dst_tags) != len(src_tags):
        raise AssertionError(f"string tag count changed: {len(src_tags)} -> {len(dst_tags)}")
    patched_idx = {i for i, t in enumerate(src_tags) if is_target(t, mapping)}
    for i, (s, d) in enumerate(zip(src_tags, dst_tags)):
        if s.path != d.path or s.field != d.field:
            raise AssertionError(f"structure changed at string #{i}: {s.path} -> {d.path}")
        if i in patched_idx:
            want = mapping[s.value]
            if d.value != want:
                raise AssertionError(f"#{i} {s.path}: patched value {d.value!r} != {want!r}")
            want_raw = encode_mutf8(want)
            if d.byte_len != len(want_raw) or dst[d.value_offset:d.end_offset] != want_raw:
                raise AssertionError(f"#{i} {s.path}: value bytes/prefix inconsistent")
            (prefix,) = struct.unpack(">H", dst[d.len_offset:d.len_offset + 2])
            if prefix != len(want_raw):
                raise AssertionError(f"#{i} {s.path}: length prefix {prefix} != {len(want_raw)}")
        else:
            if d.value != s.value or dst[d.value_offset:d.end_offset] != src[s.value_offset:s.end_offset]:
                raise AssertionError(f"#{i} {s.path}: non-target string changed: {s.value!r} -> {d.value!r}")
    if stripped(src, src_tags, patched_idx) != stripped(dst, dst_tags, patched_idx):
        raise AssertionError("non-string content differs outside the patched segments")
    return [dst_tags[i] for i in sorted(patched_idx)]


def load_mapping(g4_path: Path) -> dict[str, str]:
    mapping = {}
    g4 = {}
    if g4_path.is_file():
        g4 = json.loads(g4_path.read_text(encoding="utf-8-sig"))
    for en in TARGETS:
        if en in g4:
            mapping[en] = g4[en]
        else:
            print(f"warning: {en!r} not in {g4_path.name}; using built-in fallback", file=sys.stderr)
            mapping[en] = FALLBACK_RU[en]
    return mapping


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--src-dir", type=Path, default=DEFAULT_SRC_DIR)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    ap.add_argument("--g4", type=Path, default=DEFAULT_G4)
    args = ap.parse_args(argv)

    src_dir, out_dir = args.src_dir.resolve(), args.out_dir.resolve()
    if out_dir == src_dir or src_dir in out_dir.parents:
        ap.error("refusing to write into the instance source directory")

    mapping = load_mapping(args.g4)
    out_dir.mkdir(parents=True, exist_ok=True)

    for name in FILES:
        src_path = src_dir / name
        src = src_path.read_bytes()
        src_tags = NbtParser(src).parse_document()
        dst, targets = patch_bytes(src, mapping)
        patched = verify(src, dst, mapping, src_tags)
        (out_dir / name).write_bytes(dst)
        print(f"{name}: {len(src)} -> {len(dst)} bytes (+{len(dst) - len(src)}), "
              f"{len(targets)} plain 'text' label(s) patched, re-parse OK")
        for s, d in zip(targets, patched):
            print(f"  @{s.len_offset:#x} {s.path}")
            print(f"    EN {s.value!r} ({s.byte_len} bytes) -> "
                  f"RU {d.value!r} ({d.byte_len} bytes, prefix 0x{d.byte_len:04x})")
    print("OK: patched copies written to", out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
