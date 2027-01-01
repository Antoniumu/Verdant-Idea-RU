import zipfile, json, os, glob
mods=r'C:\Users\macto\AppData\Roaming\FreesmLauncher\instances\Verdant Idea\minecraft\mods'
rows=[]
for jar in sorted(glob.glob(mods+r'\*.jar')):
    try:
        z=zipfile.ZipFile(jar)
    except Exception:
        continue
    ens=[n for n in z.namelist() if n.endswith('lang/en_us.json')]
    rus=[n for n in z.namelist() if n.endswith('lang/ru_ru.json')]
    patch=[n for n in z.namelist() if 'patchouli_books' in n and '/en_us/' in n and n.endswith('.json')]
    # per namespace missing
    ns_missing={}
    patch_by_ns={}
    for p in patch:
        parts=p.split('/')
        ns=parts[1] if len(parts)>1 else '?'
        patch_by_ns[ns]=patch_by_ns.get(ns,0)+1
    if ens:
        for n in ens:
            ns=n.split('/')[1]
            try: en=json.loads(z.read(n).decode('utf-8'))
            except Exception: en={}
            ru={}
            # matching ru path
            run=n.replace('en_us.json','ru_ru.json')
            if run in z.namelist():
                try: ru=json.loads(z.read(run).decode('utf-8'))
                except Exception: ru={}
            missing=[k for k in en if k not in ru]
            rows.append((os.path.basename(jar),ns,len(en),len(ru),len(missing),patch_by_ns.get(ns,0)))
    z.close()
for r in sorted(rows,key=lambda x:-x[4]):
    if r[4]>0 or r[5]>0:
        print(f"{r[0]} ns={r[1]} en={r[2]} ru={r[3]} missing={r[4]} patchouli_en={r[5]}")
print("---patchouli totals---")
import collections
