import json, pathlib
stage = pathlib.Path(r"C:\Users\macto\Documents\ATM9-NF-Server-BUILD-STAGING\verdant-ru")
k1 = stage / "kubejs" / "assets" / "wasteland" / "lang" / "ru_ru.json"
g4 = stage / "qa" / "extra" / "kubejs" / "assets" / "wasteland" / "lang" / "ru_ru.json"
inst = pathlib.Path(r"C:\Users\macto\AppData\Roaming\FreesmLauncher\instances\Verdant Idea\minecraft\kubejs\assets\wasteland\lang\ru_ru.json")
srv = pathlib.Path(r"C:\Users\macto\Documents\Verdant-Idea-Server\kubejs\assets\wasteland\lang\ru_ru.json")
def load(p):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
print("K1 file:", k1, len(load(k1)))
print("G4 extra:", g4, len(load(g4)))
print("instance now:", len(load(inst)))
merged = {}
merged.update(load(k1))
for k, v in load(g4).items():
    if k in merged and merged[k] != v:
        print("CONFLICT", k.encode("unicode_escape").decode(), "keep K1")
    merged.setdefault(k, v)
# also recover any keys present only in current instance copy
for k, v in load(inst).items():
    merged.setdefault(k, v)
out = json.dumps(merged, ensure_ascii=False, indent=2) + "\n"
for target in [k1, inst, srv]:
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(out, encoding="utf-8")
    print("wrote", target, len(merged), "keys; forest=", merged.get("biome.wasteland.forest", "").encode("unicode_escape").decode())
v = merged.get("biome.wasteland.forest", "")
assert v and any("\u0400" <= ch <= "\u04FF" for ch in v), "forest key not Russian!"
print("OK merged total", len(merged))
