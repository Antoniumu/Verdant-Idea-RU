import itertools, pathlib

pattern = [0,0,1,1,0,0,2,1,0,0,3,3]
holders = {0:"immersiveengineering:sheetmetal_colored_gray",1:"immersiveengineering:sheetmetal_copper",3:"immersiveengineering:sheetmetal_iron"}
CW=(100,80,100)
DIMS={'x':3,'y':2,'z':2}

def mapping_fn(order, rev):
    # order: tuple of axes fastest->slowest, e.g. ('x','z','y')
    # rev: frozenset of axes to flip
    def f(i):
        coords={}
        rem=i
        for ax in order:
            d=DIMS[ax]
            v=rem%d; rem//=d
            if ax in rev: v=(d-1)-v
            coords[ax]=v
        return coords['x'],coords['y'],coords['z']
    return f

cands=[]
for order in itertools.permutations('xyz'):
    for rmask in range(8):
        rev=frozenset(a for j,a in enumerate('xyz') if rmask>>j & 1)
        cands.append((order,rev,mapping_fn(order,rev)))

lines=[]
lines.append("$shots='C:\\Users\\macto\\Documents\\ATM9-NF-Server-BUILD-STAGING\\verdant-ru\\qa\\shots'")
lines.append("Add-Type -AssemblyName System.Windows.Forms; Add-Type -AssemblyName System.Drawing")
lines.append("Add-Type @'\nusing System; using System.Runtime.InteropServices;\npublic class Win32 { [DllImport(\"user32.dll\")] public static extern bool SetForegroundWindow(IntPtr h); }\n'@")
lines.append("Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force")
lines.append("$pw=(Get-Content -LiteralPath 'C:\\Users\\macto\\Documents\\ATM9-NF-Server-BUILD-STAGING\\verdant-ru\\rcon-password.txt' -Raw).Trim()")
lines.append("$proc=Get-Process javaw -ErrorAction Stop | Select-Object -First 1; [Win32]::SetForegroundWindow($proc.MainWindowHandle)|Out-Null")
lines.append("$b=[System.Windows.Forms.Screen]::PrimaryScreen.Bounds")
lines.append("function Shot($name){ $bmp=New-Object System.Drawing.Bitmap $b.Width,$b.Height; $g=[System.Drawing.Graphics]::FromImage($bmp); $g.CopyFromScreen($b.X,$b.Y,0,0,$b.Size); $path=Join-Path $shots $name; $bmp.Save($path,[System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose() }")
lines.append("$found=$false")

for idx,(order,rev,fn) in enumerate(cands):
    cells=[]
    for i,v in enumerate(pattern):
        x,y,z=fn(i); cells.append((x,y,z,v))
    cx,cy,cz=[(x,y,z) for x,y,z,v in cells if v==2][0]
    cmds=["fill 97 78 98 104 82 103 minecraft:air"]
    for x,y,z,v in cells:
        if v==2: continue
        wx,wy,wz=CW[0]+x-cx, CW[1]+y-cy, CW[2]+z-cz
        cmds.append(f"setblock {wx} {wy} {wz} {holders[v]}")
    cmds.append(f"setblock {CW[0]} {CW[1]} {CW[2]} wasteland:ecostabilizer[facing=south]")
    cmds.append("tp Antoniumu 97 81 100 -90 40")
    cmds.append("data get block 100 80 100")
    arr=",".join("'"+c+"'" for c in cmds)
    label=''.join(order)+'-'+(''.join(sorted(rev)) or 'norev')
    lines.append(f"$out=& 'C:\\Users\\macto\\Documents\\ATM9-NF-Server\\tools\\rcon.ps1' -HostAddr 127.0.0.1 -Password $pw -Command @({arr})")
    lines.append(f"if($out -match 'isFormed: 1b'){{ \"FORMED candidate {idx} {label}\"; Start-Sleep -Seconds 2; Shot '50-eco-formed-{idx}.png'; $found=$true; break }} else {{ \"candidate {idx} {label}: not formed\" }}")

lines.append("\"FOUND=$found\"")
out=pathlib.Path(r"C:\Users\macto\Documents\ATM9-NF-Server-BUILD-STAGING\verdant-ru\build-tools\eco_bruteforce.ps1")
out.write_text("\n".join(lines)+"\n",encoding="utf-8")
print("wrote",out,"candidates",len(cands))
