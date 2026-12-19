# Package HA: compare two result files of ha_run.py (e.g. a job run on R11's GPU against the stored cloud CPU result).
# usage: python ha_check.py <result.json> <reference.json> [tol]
# PASS when max |dZ| <= tol (default 1e-6) AND max |d umax| <= tol AND every slot phasor points the same way (Re(Z conj(Zref)) > 0 wherever |Zref| > 1e-3);
# the line also says whether the agreement is at the 1e-12 level (bit for bit within rounding).
import sys, json, numpy as np
a = json.load(open(sys.argv[1])); b = json.load(open(sys.argv[2])); tol = float(sys.argv[3]) if len(sys.argv) > 3 else 1e-6
assert len(a['runs']) == len(b['runs']), 'different number of rows'
dz = du = zmax = 0.0; flips = 0
for ra, rb in zip(a['runs'], b['runs']):
    za = np.array(ra['Zre']) + 1j * np.array(ra['Zim']); zb = np.array(rb['Zre']) + 1j * np.array(rb['Zim'])
    dz = max(dz, float(np.abs(za - zb).max())); zmax = max(zmax, float(np.abs(zb).max()))
    m = np.abs(zb) > 1e-3
    flips += int(((za * np.conj(zb)).real[m] <= 0).sum())
    du = max(du, float(np.abs(np.array(ra['umax']) - np.array(rb['umax'])).max()))
print(f'rows {len(a["runs"])}; max |dZ| {dz:.3e} (largest |Z| {zmax:.4f}); max |d umax| {du:.3e}; phasors pointing the other way: {flips}; '
      f'device {a.get("device", "?")} vs {b.get("device", "?")}; within 1e-12: {dz <= 1e-12 and du <= 1e-12}')
ok = dz <= tol and du <= tol and flips == 0
print('PASS' if ok else 'FAIL', f'(tolerance {tol:g})')
sys.exit(0 if ok else 1)
