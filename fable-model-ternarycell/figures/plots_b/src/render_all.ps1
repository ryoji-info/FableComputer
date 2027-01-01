# render_all.ps1 - rebuilds the figures F2, F9, F10, F11, F12 and F15 of Part VIII from nothing.
# Usage: render_all.ps1 [final|full|preview] [F2_token,F9_analogue,F10_forms,F11_errors,F12_machine,F15_physics] [cpu|gpu] [<folder that holds the folder model>]
#   final   : folder "out" beside "src", F*.png, 1800 px wide, final samples
#   full    : final size with few samples, into the folder "work" beside "src" (for checking)
#   preview : 800 px wide, into the folder "work"
# Set $env:BLENDER to the Blender 5.3 executable (default: 'blender' on the PATH).
# Every figure script reads fc8_data.json and nothing else. If the fourth argument is given, extract_data.py first makes that file
# anew from the stored results (needs a Python 3; $env:FC8_PYTHON, default 'python').
# Fonts: Arial from the Windows font folder, or from the folder named in $env:FC8_FONT_DIR.
param([string]$mode = 'final', [string[]]$only = @(), [string]$device = 'cpu', [string]$data = '')
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$blender = $env:BLENDER
if (-not $blender) { $blender = 'blender' }
if ($data) {
    $python = $env:FC8_PYTHON
    if (-not $python) { $python = 'python' }
    & $python -B (Join-Path $here 'extract_data.py') $data
    if ($LASTEXITCODE -ne 0) { Write-Output 'extract_data.py failed: nothing was rendered'; exit 1 }
}
$all = @('F2_token', 'F9_analogue', 'F10_forms', 'F11_errors', 'F12_machine', 'F15_physics')
if ($only.Count -gt 0) { $all = $only }
foreach ($f in $all) {
    $a = @('--background', '--factory-startup', '--python', (Join-Path $here ($f + '.py')), '--', $mode)
    if ($device) { $a += $device }
    & $blender $a | Select-String -Pattern 'FC8|Traceback|Error:' | ForEach-Object { $_.Line }
}
