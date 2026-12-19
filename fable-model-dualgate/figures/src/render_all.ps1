# Rebuilds every figure of Part V from nothing. Usage (Windows PowerShell 5.1), from any folder:
#   & <this folder>\render_all.ps1            # finals into ..\out (1800 px wide)
#   & <this folder>\render_all.ps1 preview    # 800 px previews into ..\work
#   & <this folder>\render_all.ps1 final F4_not F9_depth   # only the named figures
param([string]$mode = "final", [Parameter(ValueFromRemainingArguments = $true)][string[]]$only)
$blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$src = $PSScriptRoot
$figs = @("F1_carrier", "F2_stack", "F3_pumped_cell", "F4_not", "F5_and", "F6_or", "F7_clock", "F8_half_adder",
          "F9_depth", "F10_state", "F11_dual")
if ($only) { $figs = $only }
foreach ($f in $figs) {
    $py = Join-Path $src ($f + ".py")
    Write-Output ("--- " + $f)
    & $blender --background --factory-startup --python $py -- $mode 2>&1 | Select-String -Pattern "FC5|Error|Traceback"
}
