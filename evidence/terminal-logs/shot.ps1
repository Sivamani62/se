# Launch the given bash script in a NEW Windows Terminal window, then screenshot it.
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File shot.ps1 -Script /mnt/c/... -Out C:\...png
param(
  [Parameter(Mandatory=$true)][string]$Script,
  [Parameter(Mandatory=$true)][string]$Out,
  [string]$Title = "se-capture",
  [int]$WaitMs = 4000
)

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Runtime.InteropServices;
using System.Text;
using System.Collections.Generic;
public class Win {
  public delegate bool EnumWindowsProc(IntPtr hWnd, IntPtr lParam);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumWindowsProc cb, IntPtr lp);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr hWnd, StringBuilder sb, int max);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint pid);
  public static List<IntPtr> Windows(string contains) {
    var list = new List<IntPtr>();
    EnumWindows((h, l) => {
      if (!IsWindowVisible(h)) return true;
      var sb = new StringBuilder(512);
      GetWindowText(h, sb, 512);
      string t = sb.ToString();
      if (t.Length > 0 && (contains == "" || t.Contains(contains))) list.Add(h);
      return true;
    }, IntPtr.Zero);
    return list;
  }
  public static string TitleOf(IntPtr h) {
    var sb = new StringBuilder(512); GetWindowText(h, sb, 512); return sb.ToString();
  }
}
"@

# Cleanup old capture windows so titles are unambiguous.
[Win]::Windows($Title) | ForEach-Object {
  $p = 0; [Win]::GetWindowThreadProcessId($_, [ref]$p) | Out-Null
  Stop-Process -Id $p -Force -ErrorAction SilentlyContinue
}
Start-Sleep -Milliseconds 400

# PowerShell-side script; keep single-quoted for bash.
$cmd = "bash -lc 'bash `"$Script`"; exec bash --noprofile --norc'"

Start-Process -FilePath "wt.exe" -ArgumentList @("-w", "new", "wsl.exe", "bash", "-lc", "bash '$Script'; exec bash --noprofile --norc") -WindowStyle Normal

$hwnd = [IntPtr]::Zero
for ($i=0; $i -lt 40; $i++) {
  Start-Sleep -Milliseconds 250
  $cands = [Win]::Windows($Title)
  if ($cands.Count -gt 0) { $hwnd = $cands[0]; break }
}
if ($hwnd -ne [IntPtr]::Zero) {
  [Win]::ShowWindow($hwnd, 3) | Out-Null      # maximize
  [Win]::SetForegroundWindow($hwnd) | Out-Null
  Start-Sleep -Milliseconds 1200
  Write-Output ("focused: " + [Win]::TitleOf($hwnd))
} else {
  Write-Output ("WARN: no visible window matching '" + $Title + "'")
  [Win]::Windows("") | ForEach-Object { Write-Output ("  win: " + [Win]::TitleOf($_)) }
}

$b = [System.Windows.Forms.SystemInformation]::VirtualScreen
$bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($b.Left, $b.Top, 0, 0, $bmp.Size)
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
Write-Output "saved $Out"
