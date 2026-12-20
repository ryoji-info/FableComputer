# burst job (Part V's slot window, clock bursts at the clamp, S-gate levels per slot switching with raised-cosine edges).
# usage: g_burst.py job.json out.json
# job: {cell, N, npp, Tset, nslots, fs (slot scale, 1 = Part V's 58.58), noise_rng, C (cells per row, default 1), links (optional),
#       rows: [{J, visc, A, bits (clock on/off per slot; default all 1), noiseA, sig: [[s1,s2] per slot] or [s1,s2] static (per cell if C>1),
#               efrac (switching edge as a fraction of the slot, default 0.2, centred... placed at the end of the slot), phi (deg)}]}
# Read (R1 of Part V scaled by fs): drain phasor over one carrier period ending 2 x edge before the window closes in each slot.
import os, sys, json, time, math
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np, torch, g_lib as L, ha_engine as E, g_engine as G

job = json.load(open(sys.argv[1])); out = sys.argv[2]
cell, N, npp, nsl = job['cell'], job['N'], job['npp'], job['nslots']
fs = job.get('fs', 1.0); S = E.SLOT * fs; edge = 4.0 * fs; Tset = job.get('Tset', 150.0)
C = job.get('C', 1)
rows = job['rows']; B = len(rows)
A = np.array([r.get('A', 0.0197) for r in rows], float)
bits = np.array([r.get('bits', [1] * nsl) for r in rows], float)
ph0 = np.radians(np.array([r.get('phi', 0.0) for r in rows], float))
dcell = [r.get('dcell', 0) for r in rows]          # the cell of the row that gets the clock


def sig_levels(r):
    s = np.asarray(r.get('sig', [0.0, 0.0]), float)
    if s.ndim == 1:                     # static, all cells
        return np.broadcast_to(s, (nsl, C, 2)).copy(), False
    if s.ndim == 2:                     # per slot, all cells
        return np.broadcast_to(s[:, None, :], (nsl, C, 2)).copy(), True
    return s.copy(), True               # (nsl, C, 2)
SL = []; dyn = False
for r in rows:
    s, d = sig_levels(r); SL.append(s); dyn = dyn or d
SL = np.array(SL)                        # (B,nsl,C,2)
efr = np.array([r.get('efrac', 0.2) for r in rows], float)


def sig(t):
    """levels per slot; the change from slot j-1 to j happens with a raised cosine over [Tset + j S - efrac S, Tset + j S]."""
    tl = t - Tset
    out = np.repeat(SL[:, 0][None], len(t), axis=0)          # (nt,B,C,2)
    for j in range(1, nsl):
        for b in range(B):
            e = efr[b] * S
            x = np.clip((tl - (j * S - e)) / e, 0.0, 1.0)
            w = 0.5 * (1 - np.cos(np.pi * x))
            out[:, b] += w[:, None, None] * (SL[b, j] - SL[b, j - 1])[None]
    return out


def inp(t):
    w, j = E.window(t - Tset, nsl, S=S, edge=edge)
    bb = np.where(((j >= 0) & (j < nsl))[:, None], bits[:, np.clip(j, 0, nsl - 1)].T, 0.0)      # (nt,B)  (fixed 21:12: mask per time)
    x = np.zeros((len(t), B, C))
    v = A[None] * bb * w[:, None] * np.sin(E.W0 * t[:, None] + ph0[None])
    for b in range(B):
        for c in (dcell[b] if isinstance(dcell[b], (list, tuple)) else [dcell[b]]):
            x[:, b, c] = v[:, b]
    return x

links = job.get('links')
lk = None
if links:   # [[src, dst, gain(linear, already including 1/P0 if wanted), delay_units], ...] same for all rows unless row 'links'
    src = [l[0] for l in links]; dst = [l[1] for l in links]
    gn = np.array([[l[2] for l in r.get('links', links)] for r in rows], float)
    dl = np.array([[int(round(l[3] / (E.TP / npp))) for l in r.get('links', links)] for r in rows], int)
    lk = (src, dst, dl, gn)
m = L.mat([r.get('visc', True) for r in rows], B)
sim = G.GSim(N, npp, [cell] * B, J=[r['J'] for r in rows], sig0=SL[:, 0], sig=(sig if dyn else None), C=C, visc=True,
             dec=max(1, npp // 150), noiseA=[r.get('noiseA', 0.0) for r in rows], noise_rng=job.get('noise_rng', 1234),
             inp=inp, links=lk, **m)
t0 = time.time()
ttot = Tset + nsl * S + 1.0 + max(0.0, max(job.get('roff', [0.0])) * fs)
sim.run(int(math.ceil(ttot / sim.dt)))
t, y = sim.series()
Z = np.zeros((B, C, nsl), complex)
roff = np.asarray(job.get('roff', [0.0] * C), float) * fs     # per-cell read offset (units, scaled with the slot), default 0
for j in range(nsl):
    for c in range(C):
        te = Tset + j * S + 0.8 * S - 2 * edge + roff[c]
        Z[:, c, j] = L.ph(t, y[:, :, c], E.W0, te, 1)
# largest speed only after settling (the drift is included); settling itself checked by the free phasor before the first slot
zf = L.ph(t, y, E.W0, Tset - 1.0, 1)
res = dict(job=job, Zre=Z.real, Zim=Z.imag, absZ=np.abs(Z), umax=sim.umax_np(), landau=sim.landau(), Zfree_abs=np.abs(zf),
           dead=sim.dead, seconds=time.time() - t0, S=S, edge=edge)
if job.get('save_series'):      # instead of the series: the slot phasors for a scan of read offsets (units x fs) for every cell
    scan = job.get('roff_scan', [-16.0, -12.0, -8.0, -4.0, 0.0, 4.0, 8.0])
    Zs = np.zeros((len(scan), B, C, nsl), complex)
    for k, ro in enumerate(scan):
        for j in range(nsl):
            te = Tset + j * S + 0.8 * S - 2 * edge + ro * fs
            if te <= t[-1]:
                Zs[k, :, :, j] = L.ph(t, y, E.W0, te, 1)
    res['roff_scan'] = scan; res['Zs_re'] = Zs.real; res['Zs_im'] = Zs.imag
json.dump(L.jsonable(res), open(out, 'w'))
print('done', time.time() - t0, 's')
for b in range(B):
    print(b, rows[b].get('tag', ''), np.round(np.abs(Z[b, -1]) / max(A[b], 1e-12), 3).tolist(), 'umax', np.round(sim.umax_np()[b], 4).tolist())
