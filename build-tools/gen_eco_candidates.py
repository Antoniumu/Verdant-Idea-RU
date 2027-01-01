import pathlib

pattern = [0,0,1,1,0,0,2,1,0,0,3,3]
holders = {
    0: "immersiveengineering:sheetmetal_colored_gray",
    1: "immersiveengineering:sheetmetal_copper",
    3: "immersiveengineering:sheetmetal_iron",
}
CW = (100, 80, 100)  # controller world cell

def cells(mapping):
    out = []
    for i, v in enumerate(pattern):
        x, y, z = mapping(i)
        out.append((x, y, z, v))
    # controller local coords = cell with v==2
    cx, cy, cz = [(x,y,z) for x,y,z,v in out if v==2][0]
    placed = []
    for x,y,z,v in out:
        wx = CW[0] + (x-cx); wy = CW[1] + (y-cy); wz = CW[2] + (z-cz)
        placed.append((wx,wy,wz,v))
    return placed

candidates = {
    "A_id":      lambda i: (i%3, i//6, (i//3)%2),
    "B_zfast":   lambda i: ((i//2)%3, i//6, i%2),
    "C_yrev":    lambda i: (i%3, 1-(i//6), (i//3)%2),
    "D_zfast_yrev": lambda i: ((i//2)%3, 1-(i//6), i%2),
    "E_xrev":    lambda i: (2-(i%3), i//6, (i//3)%2),
    "F_zrev":    lambda i: (i%3, i//6, 1-((i//3)%2)),
}

lines = []
lines.append("$shots='C:\\Users\\macto\\Documents\\ATM9-NF-Server-BUILD-STAGING\\verdant-ru\\qa\\shots'")
lines.append("Add-Type -AssemblyName System.Windows.Forms; Add-Type -AssemblyName System.Drawing")
lines.append("Add-Type @'\nusing System; using System.Runtime.InteropServices;\npublic class Win32 { [DllImport(\"user32.dll\")] public static extern bool SetForegroundWindow(IntPtr h); }\n'@")
lines.append("Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force")
lines.append("$pw=(Get-Content -LiteralPath 'C:\\Users\\macto\\Documents\\ATM9-NF-Server-BUILD-STAGING\\verdant-ru\\rcon-password.txt' -Raw).Trim()")
lines.append("$proc=Get-Process javaw -ErrorAction Stop | Select-Object -First 1; [Win32]::SetForegroundWindow($proc.MainWindowHandle)|Out-Null")
lines.append("$b=[System.Windows.Forms.Screen]::PrimaryScreen.Bounds")
lines.append("function Shot($name){ $bmp=New-Object System.Drawing.Bitmap $b.Width,$b.Height; $g=[System.Drawing.Graphics]::FromImage($bmp); $g.CopyFromScreen($b.X,$b.Y,0,0,$b.Size); $path=Join-Path $shots $name; $bmp.Save($path,[System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose() }")
lines.append("function Rcon($cmds){ & 'C:\\Users\\macto\\Documents\\ATM9-NF-Server\\tools\\rcon.ps1' -HostAddr 127.0.0.1 -Password $pw -Command $cmds | Out-Null }")

for name, fn in candidates.items():
    placed = cells(fn)
    cmds = ["fill 98 78 98 104 82 103 minecraft:air"]
    for wx,wy,wz,v in placed:
        if v == 2: continue
        cmds.append(f"setblock {wx} {wy} {wz} {holders[v]}")
    cmds.append(f"setblock {CW[0]} {CW[1]} {CW[2]} wasteland:ecostabilizer[facing=south]")
    cmds.append("tp Antoniumu 97 81 100 -90 40")
    arr = ",".join("'" + c.replace("'", "''") + "'" for c in cmds)
    lines.append(f"Rcon @({arr})")
    lines.append("Start-Sleep -Seconds 4")
    lines.append(f"Shot '49-cand-{name}.png'")
    lines.append(f"\"candidate {name} shot done\"")

out = pathlib.Path(r"C:\Users\macto\Documents\ATM9-NF-Server-BUILD-STAGING\verdant-ru\build-tools\eco_candidates.ps1")
out.write_text("\n".join(lines)+"\n", encoding="utf-8")
print("wrote", out, len(lines), "lines")
