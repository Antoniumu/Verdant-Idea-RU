import pathlib, json
src = open(r"C:\Users\macto\Documents\ATM9-NF-Server-BUILD-STAGING\verdant-ru\build-tools\mb_parse.py").read().split("p = pathlib")[0]
exec(src)
base = pathlib.Path(r"C:\Users\macto\AppData\Roaming\FreesmLauncher\instances\Verdant Idea\minecraft\ldlib\assets\mbd2\multiblock")
for fn in ["ecostabilizer.mb", "improved_ecostabilizer.mb"]:
    r = R((base / fn).read_bytes())
    t = r.u8(); name = r.string(); root = read_payload(r, t)
    print("==", fn)
    print("aisle_repetitions =", json.dumps(root.get("aisle_repetitions"), ensure_ascii=True)[:800])
    d = root.get("definition", {})
    print("definition keys:", list(d.keys()) if isinstance(d, dict) else type(d))
    if isinstance(d, dict):
        for k, v in d.items():
            if isinstance(v, (dict, list)):
                print(" ", k, "=", type(v).__name__, "len", len(v))
            else:
                print(" ", k, "=", json.dumps(v, ensure_ascii=True)[:200])
