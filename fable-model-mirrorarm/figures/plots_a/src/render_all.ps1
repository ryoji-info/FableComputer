# render_all.ps1 - rebuilds the figures F1, F5, F6 and F7 of Part VII.
# Usage: render_all.ps1 [final|full|preview] [F5_arm,F7_one_read,...] [cpu|gpu]     (a comma-separated list renders only those)
#   final   : out\F*.png, 1800 px wide, final samples (graphics processor unless "cpu" is given)
#   full    : final size with few samples, into work\ (for checking)
#   preview : 800 px wide, into work\
# Set $env:BLENDER to the Blender 5.3 executable (default: 'blender' on the PATH).
# fc7_data.json is rebuilt first only if $env:FC7_STUDY names the folder that holds model2\ and model3\ (the study, or the package
# after its unpack.py has run); $env:FC7_PYTHON names a Python 3 with numpy (default: 'python').
param([string]$mode = 'final', [string[]]$only = @(), [string]$device = '')
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$blender = $env:BLENDER
if (-not $blender) { $blender = 'blender' }
$python = $env:FC7_PYTHON
if (-not $python) { $python = 'python' }
if ($env:FC7_STUDY) { & $python -B (Join-Path $here 'extract_data.py') $env:FC7_STUDY }
$all = @('F1_cells', 'F5_arm', 'F6_slot', 'F7_one_read')
$list = @($only | ForEach-Object { $_ -split ',' } | Where-Object { $_ })
foreach ($d in @('cpu', 'gpu')) { if ($list -contains $d) { $device = $d; $list = @($list | Where-Object { $_ -ne $d }) } }      # the device may stand in the place of the list
if ($list.Count -gt 0) { $all = $list }
foreach ($f in $all) {
    & $blender --background --factory-startup --python (Join-Path $here ($f + '.py')) -- $mode $device | Select-String -Pattern 'FC7'
}
