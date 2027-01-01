param(
  [Parameter(Mandatory=$true)][string]$Mode,  # hover|click
  [Parameter(Mandatory=$true)][double]$Fx,
  [Parameter(Mandatory=$true)][double]$Fy,
  [int]$DwellMs = 1500
)
Add-Type @'
using System; using System.Runtime.InteropServices;
public class Si {
  [StructLayout(LayoutKind.Sequential)] public struct MOUSEINPUT { public int dx; public int dy; public uint mouseData; public uint dwFlags; public uint time; public UIntPtr dwExtraInfo; }
  [StructLayout(LayoutKind.Sequential)] public struct INPUT { public uint type; public MOUSEINPUT mi; }
  [DllImport("user32.dll", SetLastError=true)] public static extern uint SendInput(uint nInputs, INPUT[] pInputs, int cbSize);
  public static void MoveTo(int x,int y,int sw,int sh){
    INPUT[] inp=new INPUT[1]; inp[0].type=0;
    inp[0].mi.dx=(int)(x*65535L/sw); inp[0].mi.dy=(int)(y*65535L/sh);
    inp[0].mi.dwFlags=0x8001; // MOVE|ABSOLUTE
    SendInput(1,inp,Marshal.SizeOf(typeof(INPUT)));
  }
  public static void Button(uint flags){
    INPUT[] inp=new INPUT[1]; inp[0].type=0; inp[0].mi.dwFlags=flags;
    SendInput(1,inp,Marshal.SizeOf(typeof(INPUT)));
  }
}
'@
Add-Type -AssemblyName System.Windows.Forms
$b=[System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$x=$b.X+[int]($b.Width*$Fx); $y=$b.Y+[int]($b.Height*$Fy)
[Si]::MoveTo($x,$y,$b.Width,$b.Height)
Start-Sleep -Milliseconds $DwellMs
if($Mode -eq 'click'){
  [Si]::Button(0x0002); Start-Sleep -Milliseconds 150; [Si]::Button(0x0004)
}
"sent $Mode to ($x,$y)"
