# render_all.ps1 - rebuilds the scale drawings of Part VII (D1 to D3) from nothing.
# Usage: render_all.ps1 [final|full|preview] [D1_arm,D2_half_adder,D3_outer] [cpu|gpu] [<folder that holds model2 and model3>]
#   final   : ..\out\D*.png, 1800 px wide, final samples (on the graphics card unless "cpu" is given)
#   full    : final size with few samples, into ..\work\ (for checking; on the processor unless "gpu" is given)
#   preview : 800 px wide, into ..\work\
# Set $env:BLENDER to the Blender 5.3 executable (default: 'blender' on the PATH).
# The scripts read no other file: every number stands in fc7_data.py, beside its source.  If the fourth argument is given,
# every number is first compared with the stored file it comes from (needs a Python 3; $env:FC7_PYTHON, default 'python').
# Fonts: Arial from the Windows font folder, or from the folder named in $env:FC7_FONT_DIR.
param([string]$mode = 'final', [string[]]$only = @(), [string]$device = '', [string]$data = '')
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$blender = $env:BLENDER
if (-not $blender) { $blender = 'blender' }
if ($data) {
    $python = $env:FC7_PYTHON
    if (-not $python) { $python = 'python' }
    & $python -B (Join-Path $here 'fc7_data.py') $data
}
$all = @('D1_arm', 'D2_half_adder', 'D3_outer')
if ($only.Count -gt 0) { $all = $only }
foreach ($f in $all) {
    $a = @('--background', '--factory-startup', '--python', (Join-Path $here ($f + '.py')), '--', $mode)
    if ($device) { $a += $device }
    & $blender $a | Select-String -Pattern 'FC7'
}
