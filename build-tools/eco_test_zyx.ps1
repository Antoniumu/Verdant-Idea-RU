$shots='C:\Users\macto\Documents\ATM9-NF-Server-BUILD-STAGING\verdant-ru\qa\shots'
Add-Type -AssemblyName System.Windows.Forms; Add-Type -AssemblyName System.Drawing
Add-Type @'
using System; using System.Runtime.InteropServices;
public class Win32 { [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h); [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y); [DllImport("user32.dll")] public static extern void mouse_event(uint f,uint dx,uint dy,uint data,UIntPtr extra); }
'@
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
$pw=(Get-Content -LiteralPath 'C:\Users\macto\Documents\ATM9-NF-Server-BUILD-STAGING\verdant-ru\rcon-password.txt' -Raw).Trim()
$proc=Get-Process javaw -ErrorAction Stop | Select-Object -First 1
[Win32]::SetForegroundWindow($proc.MainWindowHandle)|Out-Null
$b=[System.Windows.Forms.Screen]::PrimaryScreen.Bounds
function Shot($name){ $bmp=New-Object System.Drawing.Bitmap $b.Width,$b.Height; $g=[System.Drawing.Graphics]::FromImage($bmp); $g.CopyFromScreen($b.X,$b.Y,0,0,$b.Size); $path=Join-Path $shots $name; $bmp.Save($path,[System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose() }
function Rcon($cmds){ & 'C:\Users\macto\Documents\ATM9-NF-Server\tools\rcon.ps1' -HostAddr 127.0.0.1 -Password $pw -Command $cmds }

foreach($facing in @('north','south')){
  $cmds=@('fill 98 78 99 104 82 103 minecraft:air',
    'setblock 99 79 100 immersiveengineering:sheetmetal_colored_gray',
    'setblock 99 79 101 immersiveengineering:sheetmetal_colored_gray',
    'setblock 99 80 100 immersiveengineering:sheetmetal_copper',
    'setblock 99 80 101 immersiveengineering:sheetmetal_copper',
    'setblock 100 79 100 immersiveengineering:sheetmetal_colored_gray',
    'setblock 100 79 101 immersiveengineering:sheetmetal_colored_gray',
    'setblock 100 80 101 immersiveengineering:sheetmetal_copper',
    'setblock 101 79 100 immersiveengineering:sheetmetal_colored_gray',
    'setblock 101 79 101 immersiveengineering:sheetmetal_colored_gray',
    'setblock 101 80 100 immersiveengineering:sheetmetal_iron',
    'setblock 101 80 101 immersiveengineering:sheetmetal_iron',
    "setblock 100 80 100 wasteland:ecostabilizer[facing=$facing]")
  Rcon $cmds | Out-Null
  Start-Sleep -Seconds 6
  "=== facing=$facing data get after 6s ==="
  Rcon @('data get block 100 80 100')
  Rcon @('tp Antoniumu 97 81 100 -90 40') | Out-Null
  Start-Sleep -Seconds 2
  Shot "51-zyx-$facing.png"
  [Win32]::SetCursorPos($b.X+$b.Width/2,$b.Y+$b.Height/2)|Out-Null
  [Win32]::mouse_event(0x0008,0,0,0,[UIntPtr]::Zero); Start-Sleep -Milliseconds 200; [Win32]::mouse_event(0x0010,0,0,0,[UIntPtr]::Zero)
  Start-Sleep -Seconds 3
  Shot "52-zyx-$facing-gui.png"
  "=== facing=$facing data get after rightclick ==="
  Rcon @('data get block 100 80 100')
}
"done"
