import pathlib, json
src = open(r"C:\Users\macto\Documents\ATM9-NF-Server-BUILD-STAGING\verdant-ru\build-tools\mb_parse.py").read().split("p = pathlib")[0]
exec(src)
base = pathlib.Path(r"C:\Users\macto\AppData\Roaming\FreesmLauncher\instances\Verdant Idea\minecraft\ldlib\assets\mbd2\multiblock")
r = R((base / "ecostabilizer.mb").read_bytes())
t = r.u8(); n = r.string(); root = read_payload(r, t)
res = root.get("resources", {})
print("resources keys:", list(res.keys()))
for rk, rv in res.items():
    print("== resource group:", rk, type(rv).__name__, (list(rv.keys())[:10] if isinstance(rv, dict) else str(rv)[:200]))
    s = json.dumps(rv, ensure_ascii=True)
    for key in ["sheetmetal_colored_gray", "sheetmetal_copper", "sheetmetal_iron"]:
        idx = s.find(key)
        while idx != -1:
            print("  ...", s[max(0,idx-120):idx+260])
            idx = s.find(key, idx+1)
            break
