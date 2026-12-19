# Package HA-3: single-cell jobs (onset, axis, passive response) with ha_fa_core (copy of FA's core). usage: ha3_job.py <name>
# jobs: on159 = viscous onset of s2_2_2 (control, stored 0.1481) and of sinf_2_2 (T1 removed) by FA's method (MC159, ramped continuous pump, rate of a 1e-6 seed);
#       ax99 = small-signal gain against input phase (12 phases, 15 deg apart) of a gated cell, MC99, at two depths per cell; and a passive run (p = 0) for P0.
import sys, os, json
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import ha_fa_core as F
TC = 1 / 0.247350
name = sys.argv[1]
fn = f'{D}/res/{name}.json'
if os.path.exists(fn):
    print('skip, done:', fn); sys.exit(0)
if name == 'on159':
    N, npp = 159, 1200
    cfgs = [dict(cell=c, p=p, nslots=1, cw=True, ramp=40.0, tcw=70 * TC, seed=1e-6, kind='onset') for c, ps in
            (('s2_2_2', (0.13, 0.15)), ('sinf_2_2', (0.09, 0.11, 0.13, 0.15))) for p in ps]
elif name == 'ax99':
    N, npp = 99, 750
    cfgs = []
    for c, ps in (('s2_2_2', (0.1337,)), ('sinf_2_2', (0.10, 0.12))):
        for p in ps:
            for k in range(12):
                cfgs.append(dict(cell=c, p=p, nslots=4, amps=[3e-4, -3e-4, 3e-4, -3e-4], axis_deg=15.0 * k, kind='axis'))
        cfgs.append(dict(cell=c, p=0.0, nslots=4, amps=[1e-3, -1e-3, 1e-3, -1e-3], axis_deg=0.0, kind='passive'))
else:
    raise SystemExit('unknown job')
res = F.run(N, npp, cfgs, name, ckpt=f'{D}/res/{name}.ckpt', maxwall=1080.0)
if res is None:
    sys.exit(3)
json.dump(dict(job=name, N=N, npp=npp, runs=res), open(fn + '.tmp', 'w')); os.replace(fn + '.tmp', fn)
print('saved', fn)
