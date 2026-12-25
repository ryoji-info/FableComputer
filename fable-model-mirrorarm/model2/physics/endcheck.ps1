# End check of the rules: packages of Parts V and VI against the lists of hashes, time stamps of round 1's folder, no __pycache__.  Reads only; prints the result.
$common = 'model2\common'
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
$pc = @(Get-ChildItem -LiteralPath 'model', '..\fable-model-driftgate', '..\fable-model-dualgate', 'model2\physics', 'model2\design' -Recurse -Force -Directory | Where-Object { $_.Name -eq '__pycache__' })
"__pycache__ folders in round 1, both packages, design and physics: $($pc.Count)"
