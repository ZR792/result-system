# Saves every slide of docs/SRMS_Presentation.pptx as a PNG (for checking the layout).
#   powershell -ExecutionPolicy Bypass -File preview.ps1 -OutDir <folder>
param([Parameter(Mandatory = $true)][string]$OutDir)
$file = Resolve-Path (Join-Path $PSScriptRoot "..\..\docs\SRMS_Presentation.pptx")
New-Item -ItemType Directory -Force $OutDir | Out-Null
$app = New-Object -ComObject PowerPoint.Application
try {
  $p = $app.Presentations.Open($file, $true, $false, $false)  # read-only, no window
  foreach ($s in $p.Slides) { $s.Export((Join-Path $OutDir ("slide-{0:D2}.png" -f $s.SlideIndex)), "PNG", 1600, 900) }
  Write-Output ("exported {0} slides" -f $p.Slides.Count)
  $p.Close()
} finally { $app.Quit() }
