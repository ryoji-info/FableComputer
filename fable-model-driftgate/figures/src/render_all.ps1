# render_all.ps1 - rebuilds the figures of Part VI (F1 to F12).
# Usage: render_all.ps1 [final|full|preview] [F1_cell,F2_lattice,...]   (a comma-separated list renders only those)
#   final   : out\F*.png, 1800 px wide, final samples
#   full    : final size with few samples, into work\ (for checking)
#   preview : 800 px wide, into work\
# Set $env:BLENDER to the Blender 5.3 executable (default: 'blender' on the PATH).
# fc6_data.json is rebuilt first only if $env:FC6_STUDY names the folder that holds gain\ and phase\ (the study, or the
# package after its unpack.py has run); $env:FC6_PYTHON names a Python 3 with numpy (default: 'python').
param([string]$mode = 'final', [string[]]$only = @())
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$blender = $env:BLENDER
if (-not $blender) { $blender = 'blender' }
$python = $env:FC6_PYTHON
if (-not $python) { $python = 'python' }
if ($env:FC6_STUDY) { & $python (Join-Path $here 'extract_data.py') $env:FC6_STUDY }
$all = @('F1_cell', 'F2_lattice', 'F3_gain', 'F4_bit', 'F5_ports', 'F6_circuit', 'F7_slot',
         'F8_noise', 'F9_tolerances', 'F10_profiles', 'F11_control', 'F12_openstep')
if ($only.Count -gt 0) { $all = $only }
foreach ($f in $all) {
    & $blender --background --factory-startup --python (Join-Path $here ($f + '.py')) -- $mode | Select-String -Pattern 'FC6'
}
