$shots='C:\Users\macto\Documents\ATM9-NF-Server-BUILD-STAGING\verdant-ru\qa\shots'
Add-Type -AssemblyName System.Windows.Forms; Add-Type -AssemblyName System.Drawing
Add-Type @'
using System; using System.Runtime.InteropServices;
public class Win32 { [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h); }
'@
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
$pw=(Get-Content -LiteralPath 'C:\Users\macto\Documents\ATM9-NF-Server-BUILD-STAGING\verdant-ru\rcon-password.txt' -Raw).Trim()
$proc=Get-Process javaw -ErrorAction Stop | Select-Object -First 1; [Win32]::SetForegroundWindow($proc.MainWindowHandle)|Out-Null
$b=[System.Windows.Forms.Screen]::PrimaryScreen.Bounds
function Shot($name){ $bmp=New-Object System.Drawing.Bitmap $b.Width,$b.Height; $g=[System.Drawing.Graphics]::FromImage($bmp); $g.CopyFromScreen($b.X,$b.Y,0,0,$b.Size); $path=Join-Path $shots $name; $bmp.Save($path,[System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose() }
function Rcon($cmds){ & 'C:\Users\macto\Documents\ATM9-NF-Server\tools\rcon.ps1' -HostAddr 127.0.0.1 -Password $pw -Command $cmds | Out-Null }
Rcon @('fill 98 78 98 104 82 103 minecraft:air','setblock 100 79 100 immersiveengineering:sheetmetal_colored_gray','setblock 101 79 100 immersiveengineering:sheetmetal_colored_gray','setblock 102 79 100 immersiveengineering:sheetmetal_copper','setblock 100 79 101 immersiveengineering:sheetmetal_copper','setblock 101 79 101 immersiveengineering:sheetmetal_colored_gray','setblock 102 79 101 immersiveengineering:sheetmetal_colored_gray','setblock 101 80 100 immersiveengineering:sheetmetal_copper','setblock 102 80 100 immersiveengineering:sheetmetal_colored_gray','setblock 100 80 101 immersiveengineering:sheetmetal_colored_gray','setblock 101 80 101 immersiveengineering:sheetmetal_iron','setblock 102 80 101 immersiveengineering:sheetmetal_iron','setblock 100 80 100 wasteland:ecostabilizer[facing=south]','tp Antoniumu 97 81 100 -90 40')
Start-Sleep -Seconds 4
Shot '49-cand-A_id.png'
"candidate A_id shot done"
Rcon @('fill 98 78 98 104 82 103 minecraft:air','setblock 100 79 100 immersiveengineering:sheetmetal_colored_gray','setblock 100 79 101 immersiveengineering:sheetmetal_colored_gray','setblock 101 79 100 immersiveengineering:sheetmetal_copper','setblock 101 79 101 immersiveengineering:sheetmetal_copper','setblock 102 79 100 immersiveengineering:sheetmetal_colored_gray','setblock 102 79 101 immersiveengineering:sheetmetal_colored_gray','setblock 100 80 101 immersiveengineering:sheetmetal_copper','setblock 101 80 100 immersiveengineering:sheetmetal_colored_gray','setblock 101 80 101 immersiveengineering:sheetmetal_colored_gray','setblock 102 80 100 immersiveengineering:sheetmetal_iron','setblock 102 80 101 immersiveengineering:sheetmetal_iron','setblock 100 80 100 wasteland:ecostabilizer[facing=south]','tp Antoniumu 97 81 100 -90 40')
Start-Sleep -Seconds 4
Shot '49-cand-B_zfast.png'
"candidate B_zfast shot done"
Rcon @('fill 98 78 98 104 82 103 minecraft:air','setblock 100 81 100 immersiveengineering:sheetmetal_colored_gray','setblock 101 81 100 immersiveengineering:sheetmetal_colored_gray','setblock 102 81 100 immersiveengineering:sheetmetal_copper','setblock 100 81 101 immersiveengineering:sheetmetal_copper','setblock 101 81 101 immersiveengineering:sheetmetal_colored_gray','setblock 102 81 101 immersiveengineering:sheetmetal_colored_gray','setblock 101 80 100 immersiveengineering:sheetmetal_copper','setblock 102 80 100 immersiveengineering:sheetmetal_colored_gray','setblock 100 80 101 immersiveengineering:sheetmetal_colored_gray','setblock 101 80 101 immersiveengineering:sheetmetal_iron','setblock 102 80 101 immersiveengineering:sheetmetal_iron','setblock 100 80 100 wasteland:ecostabilizer[facing=south]','tp Antoniumu 97 81 100 -90 40')
Start-Sleep -Seconds 4
Shot '49-cand-C_yrev.png'
"candidate C_yrev shot done"
Rcon @('fill 98 78 98 104 82 103 minecraft:air','setblock 100 81 100 immersiveengineering:sheetmetal_colored_gray','setblock 100 81 101 immersiveengineering:sheetmetal_colored_gray','setblock 101 81 100 immersiveengineering:sheetmetal_copper','setblock 101 81 101 immersiveengineering:sheetmetal_copper','setblock 102 81 100 immersiveengineering:sheetmetal_colored_gray','setblock 102 81 101 immersiveengineering:sheetmetal_colored_gray','setblock 100 80 101 immersiveengineering:sheetmetal_copper','setblock 101 80 100 immersiveengineering:sheetmetal_colored_gray','setblock 101 80 101 immersiveengineering:sheetmetal_colored_gray','setblock 102 80 100 immersiveengineering:sheetmetal_iron','setblock 102 80 101 immersiveengineering:sheetmetal_iron','setblock 100 80 100 wasteland:ecostabilizer[facing=south]','tp Antoniumu 97 81 100 -90 40')
Start-Sleep -Seconds 4
Shot '49-cand-D_zfast_yrev.png'
"candidate D_zfast_yrev shot done"
Rcon @('fill 98 78 98 104 82 103 minecraft:air','setblock 100 79 100 immersiveengineering:sheetmetal_colored_gray','setblock 99 79 100 immersiveengineering:sheetmetal_colored_gray','setblock 98 79 100 immersiveengineering:sheetmetal_copper','setblock 100 79 101 immersiveengineering:sheetmetal_copper','setblock 99 79 101 immersiveengineering:sheetmetal_colored_gray','setblock 98 79 101 immersiveengineering:sheetmetal_colored_gray','setblock 99 80 100 immersiveengineering:sheetmetal_copper','setblock 98 80 100 immersiveengineering:sheetmetal_colored_gray','setblock 100 80 101 immersiveengineering:sheetmetal_colored_gray','setblock 99 80 101 immersiveengineering:sheetmetal_iron','setblock 98 80 101 immersiveengineering:sheetmetal_iron','setblock 100 80 100 wasteland:ecostabilizer[facing=south]','tp Antoniumu 97 81 100 -90 40')
Start-Sleep -Seconds 4
Shot '49-cand-E_xrev.png'
"candidate E_xrev shot done"
Rcon @('fill 98 78 98 104 82 103 minecraft:air','setblock 100 79 100 immersiveengineering:sheetmetal_colored_gray','setblock 101 79 100 immersiveengineering:sheetmetal_colored_gray','setblock 102 79 100 immersiveengineering:sheetmetal_copper','setblock 100 79 99 immersiveengineering:sheetmetal_copper','setblock 101 79 99 immersiveengineering:sheetmetal_colored_gray','setblock 102 79 99 immersiveengineering:sheetmetal_colored_gray','setblock 101 80 100 immersiveengineering:sheetmetal_copper','setblock 102 80 100 immersiveengineering:sheetmetal_colored_gray','setblock 100 80 99 immersiveengineering:sheetmetal_colored_gray','setblock 101 80 99 immersiveengineering:sheetmetal_iron','setblock 102 80 99 immersiveengineering:sheetmetal_iron','setblock 100 80 100 wasteland:ecostabilizer[facing=south]','tp Antoniumu 97 81 100 -90 40')
Start-Sleep -Seconds 4
Shot '49-cand-F_zrev.png'
"candidate F_zrev shot done"
