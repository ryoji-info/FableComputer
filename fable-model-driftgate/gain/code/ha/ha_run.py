# Package HA copy of study/lg/lg_run.py (18 Dec 2026). CHANGES (package HA): engine ha_engine (device by env HA_DEVICE, per-cell depth);
#  job keys added: 'cell' (cell name, default s2_2_2), 'cal' ({axis, P0} to override the stored 2/2/2 calibration, for other cells),
#  'cw' (list of cells pumped CONTINUOUSLY instead of gated: latches), per row 'pcell' (pump depth per cell, overrides p),
#  job folder by env HA_JOBS (default study/ha/jobs); stream element 5 = extra time shift of that stream's window (units); output folder by env HA_OUT (default study/ha/res);
#  per row 'penv' (write enable of a latch: pump lowered, see the code), everything else (link formula, read time, checkpoint) is LG's.
# Package LG runner: one batch of circuits from a job file (jobs/<name>.json); engine lg_engine (copy of CC's with fan-in links).
# usage: lg_run.py <jobname> [maxwall]    result res/<jobname>.json (skip if present), checkpoint res/<jobname>.ckpt (deleted when done)
# job: N, npp, C, nslots, levels (per cell, in thirds of a slot), links [[src,dst],...], noise_rng, rows: list of
#   name, p, noiseA, streams [[bits, amp, cell, dphi_deg]], loss (per link, dB; null = link off), deg (per link, default 270), shift (per cell, model time units)
import sys, os, json, math, time
import numpy as np, torch
D = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('HA_OUT', os.path.join(D, 'res'))
JOBS = os.environ.get('HA_JOBS', os.path.join(D, 'jobs'))
sys.path.insert(0, D)
os.environ.setdefault('T2_CASE', '1thz')
_job0 = json.load(open(f'{JOBS}/{sys.argv[1]}.json'))
if _job0.get('slot'):
    os.environ['T2_SLOT'] = repr(_job0['slot'])       # LG-3: slot of a whole number of carrier periods
_mat = _job0.get('mat')                                # Part VI: material values in model units {tau, nu0, tau_ee}; absent = Part V's
if _mat:
    os.environ['T2_TAU'] = repr(_mat['tau']); os.environ['P6_NU0'] = repr(_mat['nu0']); os.environ['P6_TAU_EE'] = repr(_mat['tau_ee'])
if _job0.get('edge'):
    os.environ['P6_EDGE'] = repr(_job0['edge'])
import ha_engine as E
assert abs(E.SLOT - _job0.get('slot', 58.58)) < 1e-9
_rowmat = bool(_job0.get('rowmat'))                    # Part VI map study: material values and calibration per ROW (row keys mat, cal)
if _rowmat:
    assert not _mat and all(r.get('mat') and r.get('cal') for r in _job0['rows']), 'rowmat job: every row needs its own mat and cal'
elif not _mat:
    assert E.TAU == 3.4359 and E.NU0 == 0.01544 and E.TAU_EE == 0.3356
else:
    assert E.TAU == _mat['tau'] and E.NU0 == _mat['nu0'] and E.TAU_EE == _mat['tau_ee']
    assert _job0.get('cal'), 'a job with other material values needs its own calibration (job key cal)'
assert abs(E.EDGE - _job0.get('edge', 4.0)) < 1e-12
CAL = {99: os.path.join(D, 'cal', 'v3_MC99_750_s2_2_2_visc_odd.json'),
       159: os.path.join(D, 'cal', 'v3_MC159_1200_s2_2_2_visc_odd.json')}


def run(name, maxwall=1080.0):
    job = json.load(open(f'{JOBS}/{name}.json'))
    os.makedirs(OUT, exist_ok=True)
    fn = f'{OUT}/{name}.json'; ck = f'{OUT}/{name}.ckpt'
    if os.path.exists(fn):
        print('skip, done:', fn); return 0
    N, npp, C, nslots = job['N'], job['npp'], job['C'], job['nslots']
    c3 = json.load(open(CAL[N])); AXIS, P0 = c3['axis']['psi_max_deg'], c3['P0']['abs']
    if job.get('cal'):
        AXIS, P0 = job['cal']['axis'], job['cal']['P0']
    cellname = job.get('cell', 's2_2_2')
    rows = job['rows']; B = len(rows); links = job['links']; Lk = len(links)
    lev = np.array(job['levels'], dtype=float)
    koff = np.zeros((B, C)); delay = np.zeros((B, Lk), dtype=int); gain = np.zeros((B, Lk))
    for b, r in enumerate(rows):
        koff[b] = lev * E.SLOT / 3.0 + np.array(r.get('shift', [0.0] * C), dtype=float)
        deg = r.get('deg', [270.0] * Lk); loss = r['loss']
        for l in range(Lk):
            delay[b, l] = int(np.rint(deg[l] / 360.0 * 2 * npp))
            gain[b, l] = 0.0 if loss[l] is None else 10 ** (-loss[l] / 20.0) / (r['cal']['P0'] if _rowmat else P0)
    ax = math.radians(AXIS)
    axr = [math.radians(r['cal']['axis']) if _rowmat else ax for r in rows]

    def inp(t):
        x = np.zeros((len(t), B, C))
        for b, r in enumerate(rows):
            for st in r.get('streams', []):
                bits, amp, kc = st[0], st[1], st[2]
                dphi = st[3] if len(st) > 3 else 0.0
                tsh = st[4] if len(st) > 4 else 0.0
                if amp == 0.0:
                    continue
                tloc = t - koff[b, kc] - tsh
                w, j = E.window(tloc, len(bits))
                bb = np.array(list(bits) + [0])[np.clip(j, -1, len(bits) - 1)]
                bb = np.where((j < 0) | (j >= len(bits)), 0.0, bb)
                x[:, b, kc] += bb * amp * w * np.sin(E.W0 * t + axr[b] + math.radians(dphi))
        return x

    gated = np.ones((B, C), dtype=bool)
    for k in job.get('cw', []):
        gated[:, k] = False
    pc = np.array([r['pcell'] if r.get('pcell') else [r['p']] * C for r in rows], dtype=float)
    penv = None
    if any(rr.get('penv') for rr in rows):            # HA-2(b): write enable of a latch = its pump lowered to ratio x for len units, every `every` slots
        def penv(t):
            m = np.ones((len(t), B, C))
            for b, rr in enumerate(rows):
                for pe in rr.get('penv', []):
                    S = E.SLOT; T = pe['every'] * S; ed = pe.get('edge', 4.0); L = pe['len']
                    ph = t - pe['t0']; k = np.floor(ph / T); x = ph - k * T
                    w = np.where(x < ed, 0.5 * (1 - np.cos(np.pi * x / ed)), np.where(x < L - ed, 1.0, np.where(x < L, 0.5 * (1 + np.cos(np.pi * (x - (L - ed)) / ed)), 0.0)))
                    w = np.where((ph < 0) | (k >= pe.get('count', 10 ** 9)), 0.0, w)
                    m[:, b, pe['cell']] *= 1.0 - (1.0 - pe['ratio']) * w
            return m
    mkw = dict(nu0=E.NU0, tau_ee=E.TAU_EE)
    if _rowmat:
        mkw = dict(tau=[r['mat']['tau'] for r in rows], nu0=[r['mat']['nu0'] for r in rows], tau_ee=[r['mat']['tau_ee'] for r in rows])
    sim = E.Sim('MC', N, npp, [cellname] * B, C=C, p=pc, follow=1.0, gain=0.0, P0=P0, stagger=1 / 3,
                noiseA=[r.get('noiseA', 0.0) for r in rows], gated=gated, inp=inp, nslots=nslots, seed=0.0, visc=True,
                dec=max(1, npp // 150), noise_rng=job.get('noise_rng', 1234), pi_bc='odd',
                links=([l[0] for l in links], [l[1] for l in links], delay, gain), koff=koff, penv=penv, **mkw)
    ttot = koff.max() + (nslots + 0.05) * E.SLOT
    nsteps = int(math.ceil(ttot / sim.dt))
    ns = (2 * npp) // sim.dec; dts = sim.dt * sim.dec
    te = koff[:, :, None] + np.arange(nslots)[None, None, :] * E.SLOT + 0.8 * E.SLOT - 2.0 * E.EDGE   # Part VI: 8.0 = 2 x edge (Part V: edge 4)
    I1 = np.floor(te / dts + 1e-9).astype(int); I0 = I1 - ns
    Zacc = np.zeros((B, C, nslots), dtype=complex)
    t0 = time.time()
    if os.path.exists(ck):
        s = torch.load(ck, weights_only=False, map_location=E.DEV)
        sim.load_state(s['sim']); sim.lk_gain = s['lk_gain']; Zacc = s['Zacc']
        if sim.dead.any():
            sim._check_dead()
        print(f'{name}: resumed at step {sim.n} of {nsteps}', flush=True)
    seg = 12 * 2 * npp
    tl = time.time()
    while sim.n < nsteps and time.time() - t0 < maxwall:
        n0 = sim.n
        sim.run(min(seg, nsteps - sim.n))
        t = np.concatenate(sim.ts); y = np.concatenate(sim.ys, axis=0)
        sim.ys = []; sim.ts = []; sim.um_chunks = []
        gi = np.rint(t / dts).astype(int)
        for j in range(nslots):
            lo = I0[:, :, j].min(); hi = I1[:, :, j].max()
            if hi <= gi[0] or lo > gi[-1]:
                continue
            sel = (gi >= lo) & (gi < hi)
            g = gi[sel][:, None, None]
            m = (g >= I0[None, :, :, j]) & (g < I1[None, :, :, j])
            Zacc[:, :, j] += np.sum(np.exp(-1j * E.W0 * t[sel])[:, None, None] * y[sel] * m, axis=0)
        if time.time() - tl > 120 or sim.n >= nsteps:
            torch.save(dict(sim=sim.state_dict(), lk_gain=sim.lk_gain, Zacc=Zacc), ck + '.tmp'); os.replace(ck + '.tmp', ck)
            tl = time.time()
        print(f'{name}: step {sim.n}/{nsteps} umax so far {float(sim.umax.max()):.4f} [{time.time()-t0:.0f}s, {1e3*(time.time()-t0)/max(1,sim.n-n0)*0:.0f}]', flush=True)
    if sim.n < nsteps:
        torch.save(dict(sim=sim.state_dict(), lk_gain=sim.lk_gain, Zacc=Zacc), ck + '.tmp'); os.replace(ck + '.tmp', ck)
        print(f'{name}: PARTIAL, run again to resume', flush=True)
        return 3
    Z = 2j * Zacc / ns
    um = sim.umax_np()
    out = dict(job=name, cell=cellname, cw=job.get('cw', []), device=str(E.DEV), N=N, npp=npp, C=C, nslots=nslots, levels=job['levels'], links=links, axis=AXIS, P0=P0, slot=E.SLOT,
               noise_rng=job.get('noise_rng', 1234), seconds=time.time() - t0, nsteps=nsteps, runs=[])
    for b, r in enumerate(rows):
        d = {k: v for k, v in r.items() if k != 'streams'}
        d['streams'] = r.get('streams', [])
        d.update(Zre=Z[b].real.tolist(), Zim=Z[b].imag.tolist(), umax=um[b].tolist(), dead=bool(sim.dead[b]),
                 dead_t=None if not sim.dead[b] else float(sim.dead_t[b]))
        out['runs'].append(d)
    json.dump(out, open(fn + '.tmp', 'w')); os.replace(fn + '.tmp', fn)
    if os.path.exists(ck):
        os.remove(ck)
    print(f'{name}: {B} rows x {C} cells, {nsteps} steps, {time.time()-t0:.0f}s (this call); saved {fn}', flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(run(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 1080.0))
