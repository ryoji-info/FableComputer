# render_all.ps1 - rebuilds the figures F2, F8, F9, F10, F11 and F13 of Part VII from nothing.
# Usage: render_all.ps1 [final|full|preview] [F2_old_adders,F8_room,F9_state,F10_gain,F11_analogue,F13_kinetic] [cpu|gpu] [<folder that holds contact, model, model2 and model3>]
#   final   : folder "out" beside "src", F*.png, 1800 px wide, final samples (on the graphics card unless "cpu" is given)
#   full    : final size with few samples, into the folder "work" beside "src" (for checking; on the processor unless "gpu" is given)
#   preview : 800 px wide, into the folder "work"
# Set $env:BLENDER to the Blender 5.3 executable (default: 'blender' on the PATH).
# Every figure script reads fc7_data.json and nothing else. If the fourth argument is given, extract_data.py first makes that file
# anew from the stored results (needs a Python 3; $env:FC7_PYTHON, default 'python').
# Fonts: Arial from the Windows font folder, or from the folder named in $env:FC7_FONT_DIR.
param([string]$mode = 'final', [string[]]$only = @(), [string]$device = '', [string]$data = '')
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$blender = $env:BLENDER
if (-not $blender) { $blender = 'blender' }
if ($data) {
    $python = $env:FC7_PYTHON
    if (-not $python) { $python = 'python' }
    & $python -B (Join-Path $here 'extract_data.py') $data
    if ($LASTEXITCODE -ne 0) { Write-Output 'extract_data.py failed: nothing was rendered'; exit 1 }
}
$all = @('F2_old_adders', 'F8_room', 'F9_state', 'F10_gain', 'F11_analogue', 'F13_kinetic')
if ($only.Count -gt 0) { $all = $only }
foreach ($f in $all) {
    $a = @('--background', '--factory-startup', '--python', (Join-Path $here ($f + '.py')), '--', $mode)
    if ($device) { $a += $device }
    & $blender $a | Select-String -Pattern 'FC7|Traceback|Error:' | ForEach-Object { $_.Line }
}
