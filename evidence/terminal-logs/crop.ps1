# Crop a screen region out of a PNG and report simple stats.
# Usage: pwsh -File crop.ps1 -In C:\..\shot.png -Out C:\..\crop.png -Left 0 -Top 0 -Right 1536 -Bottom 900
param(
  [Parameter(Mandatory=$true)][string]$In,
  [Parameter(Mandatory=$true)][string]$Out,
  [int]$Left=0,[int]$Top=0,[int]$Right=1536,[int]$Bottom=900
)
Add-Type -AssemblyName System.Drawing
$src = [System.Drawing.Image]::FromFile($In)
$w = $Right-$Left; $h = $Bottom-$Top
if ($w -le 0 -or $h -le 0) { $w = $src.Width; $h = $src.Height }
$bmp = New-Object System.Drawing.Bitmap $w, $h
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.DrawImage($src, (New-Object System.Drawing.Rectangle(0,0,$w,$h)), (New-Object System.Drawing.Rectangle($Left,$Top,$w,$h)), [System.Drawing.GraphicsUnit]::Pixel)
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose(); $src.Dispose()
Write-Output "cropped ${w}x${h} -> $Out"
