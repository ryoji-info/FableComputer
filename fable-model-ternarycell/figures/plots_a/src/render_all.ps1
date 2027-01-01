# render_all.ps1 - rebuilds the figures F1, F5, F6, F7 and F8 of Part VIII from nothing.
# Usage: render_all.ps1 [final|full|preview] [F1_steps,F5_cell_row,F6_slots,F7_room,F8_unequal] [cpu|gpu] [<folder that holds "model">] [<folder that holds Part VII's "model3">]
#   final   : folder "out" beside "src", F*.png, 1800 px wide, final samples (on the graphics card unless "cpu" is given)
#   full    : final size with few samples, into the folder "work" beside "src" (for checking; on the processor unless "gpu" is given)
#   preview : 800 px wide, into the folder "work"
# Set $env:BLENDER to the Blender 5.3 executable (default: 'blender' on the PATH).
# Every figure script reads fc8_data.json and nothing else.  If the fourth argument is given, extract_data.py first makes that file anew from
# the stored results (needs a Python 3 with numpy; $env:FC8_PYTHON, default 'python').
# Fonts: Arial from the Windows font folder, or from the folder named in $env:FC8_FONT_DIR.
param([string]$mode = 'final', [string[]]$only = @(), [string]$device = '', [string]$data = '', [string]$part7 = '')
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$blender = $env:BLENDER
if (-not $blender) { $blender = 'blender' }
if ($data) {
    $python = $env:FC8_PYTHON
    if (-not $python) { $python = 'python' }
    $p = @('-B', '-X', 'utf8', (Join-Path $here 'extract_data.py'), $data)
    if ($part7) { $p += $part7 }
    & $python $p
    if ($LASTEXITCODE -ne 0) { Write-Output 'extract_data.py failed: nothing was rendered'; exit 1 }
}
$all = @('F1_steps', 'F5_cell_row', 'F6_slots', 'F7_room', 'F8_unequal')
$list = @($only | ForEach-Object { $_ -split ',' } | Where-Object { $_ })
if ($list.Count -gt 0) { $all = $list }
foreach ($f in $all) {
    $a = @('--background', '--factory-startup', '--python', (Join-Path $here ($f + '.py')), '--', $mode)
    if ($device) { $a += $device }
    & $blender $a | Select-String -Pattern 'FC8|Traceback|Error:' | ForEach-Object { $_.Line }
}
