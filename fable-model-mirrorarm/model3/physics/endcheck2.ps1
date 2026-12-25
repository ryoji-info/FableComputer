# End check of the rules, second subagent (endcheck.ps1 of the first one, with the check of the contact test's folder and of the files of the first subagent added): packages of Parts V and VI against the lists of hashes, time stamps of round 1's folder, no __pycache__ in my folder.  Reads only; prints the result.
$common = 'model3\common'
Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
foreach ($p in @(@('part6_package_before.sha256', '..\fable-model-driftgate'), @('part5_package_before.sha256', '..\fable-model-dualgate'))) {
    $want = @{}
    foreach ($l in Get-Content (Join-Path $common $p[0]) -Encoding UTF8) {
        if ($l.Trim()) {
            $q = $l -split '\s+', 3
            $want[$q[2].Trim()] = @($q[0], [int64]$q[1])
        }
    }
    $root = $p[1]
    $bad = 0; $missing = 0; $extra = 0; $seen = 0
    foreach ($f in Get-ChildItem -LiteralPath $root -Recurse -File -Force) {
        $rel = $f.FullName.Substring($root.Length + 1)
        if (-not $want.ContainsKey($rel)) { $extra++; "   not in the list: $rel"; continue }
        $seen++
        if ((Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash -ne $want[$rel][0] -or $f.Length -ne $want[$rel][1]) { $bad++; "   changed: $rel" }
    }
    $missing = $want.Count - $seen
    "$($p[0]): $($want.Count) files in the list, $seen found, $bad changed, $missing missing, $extra not in the list"
}
$limit = Get-Date '2026-12-24 03:50:00'
$all = @(Get-ChildItem -LiteralPath 'model' -Recurse -Force)
$late = @($all | Where-Object { -not $_.PSIsContainer -and $_.LastWriteTime -gt $limit })
$lastf = $all | Where-Object { -not $_.PSIsContainer } | Sort-Object LastWriteTime -Descending | Select-Object -First 1
"round 1 folder: $($all.Count) entries, $($late.Count) files later than 24 December 2026, 03:50 ; newest file $($lastf.Name) $($lastf.LastWriteTime)"
$pc = @(Get-ChildItem -LiteralPath 'model', '..\fable-model-driftgate', '..\fable-model-dualgate', 'model2\physics', 'model3\physics' -Recurse -Force -Directory | Where-Object { $_.Name -eq '__pycache__' })
"__pycache__ folders in round 1, both packages, round 2's physics folder and this folder: $($pc.Count)"
# the originals of the files that were copied from round 2 (hash equal means: neither the copy nor the original was changed)
$here = 'model3\physics'
$orig = 'model2\physics'
$same = 0; $n = 0
foreach ($q in @('kin_ft.py','kin_arm.py','kin_nl.py','kin_nl2.py','p1_strip.py','p5_strip.py','a85.py','q3_ft.py','q3_linT.py','q3_energy.py','q5_strip.py','q5_components.py','q2_lin.py')) {
    $n++
    if ((Get-FileHash "$here\$q").Hash -eq (Get-FileHash "$orig\$q").Hash) { $same++ } else { "   differs from round 2: $q" }
}
foreach ($q in @(@('round2_q3_ft.json','q3_ft.json'), @('round2_q5_strip.json','q5_strip.json'), @('round2_outer_components.json','outer_components.json'))) {
    $n++
    if ((Get-FileHash "$here\$($q[0])").Hash -eq (Get-FileHash "$orig\$($q[1])").Hash) { $same++ } else { "   differs from round 2: $($q[0])" }
}
"files copied from round 2: $same of $n equal to the originals"
$late2 = @(Get-ChildItem -LiteralPath $orig -File -Recurse | Where-Object { $_.LastWriteTime -gt (Get-Date '2026-12-24 12:10:00') })
"files in round 2's physics folder changed after 12:10 (my start): $($late2.Count)"

# the contact test's folder and round 2's physics folder: nothing newer than their ends
$ct = @(Get-ChildItem -LiteralPath 'contact' -Recurse -File -Force | Where-Object { $_.LastWriteTime -gt (Get-Date '2026-12-24 03:50:00') })
"files in the contact test's folder later than 24 December 2026, 03:50: $($ct.Count)"
$mine = @(Get-ChildItem -LiteralPath $orig -File -Recurse | Where-Object { $_.LastWriteTime -gt (Get-Date '2026-12-24 17:46:00') })
"files in round 2's physics folder changed after 17:46 (start of the second subagent): $($mine.Count)"
# files of the first subagent: which ones have changed since 17:46
$first = @('kin3.py','r1.py','p1_levels.py','p1_levels.json','p1_levels.out','p1_more.py','p2_field.py','p2_field.json','p2_field.out','p2_float.py','p2_line.py','p2_line.json','p2_line.out','p2_numbers.py','p2_numbers.json','p2_numbers.out','p2_stage.py','p2_stage.json','p2_stage.out','p3_band.py','p3_band.json','p3_band.out','p3_constant.py','p3_constant.json','p3_constant.out','p3_converter.py','p3_converter.json','p3_converter.out','p3_drift.py','p3_drift.json','p3_drift.out','p3_reader.py','p3_reader.json','p3_reader.out','p4_components.py','p4_components.out','lev_076_85_p1.json','lev_076_40_p1.json','lev_076_85_iso.json','lev_076_40_iso.json')
$ch = @($first | Where-Object { (Get-Item "$here\$_").LastWriteTime -gt (Get-Date '2026-12-24 17:46:00') })
"files of the first subagent changed by the second (of $($first.Count) looked at): $($ch.Count) $($ch -join ', ')"
Get-Date -Format 'yyyy-MM-dd HH:mm:ss'