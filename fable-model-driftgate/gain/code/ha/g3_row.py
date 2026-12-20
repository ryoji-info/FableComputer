# Round 3 (BRIEF5): arm rows, a copy of g2_row.py (round 2) with three additions; everything else is unchanged:
#  (1) edge form of the S-gate switching per row (row key 'edge', or job key 'edge_form'; default 'E6'):
#      E6: x = clip((t - (t_c - 3)) / 6, 0, 1), level = L_old + dL 0.5 (1 - cos(pi x))   (width sw_w, scaled by fs)
#      E3: the same with width 3 (half of sw_w);  EH: old level for t < t_c, E6 formula for t >= t_c (BRIEF5 Section 2).
#  (2) job key 'track': per row the largest |u| = |q/h| over nodes 1..N+1 over the whole run, with its node (x in nm) and time
#      (through GSim.hook; also given relative to the slot start).
#  (3) job key 'profiles': {rows: [...], t: [absolute times]}: h(x) - h_s(x) and u(x) on nodes 1..N+1 at the steps nearest to those times.
# usage: g3_row.py job.json out.json
import os, sys, json, time, math
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
os.environ.setdefault('T2_CASE', '1thz')
import numpy as np, torch, g_lib as L, ha_engine as E, g_engine as G
import g2_row                                   # cell variant G1L101 (E5 of round 2 / R4 of round 3)

NT = 256
NF = E.F0 * (1 + 0.25 * np.linspace(-1, 1, NT))
TR5 = [38.864, 42.864, 46.864, 50.864, 54.864]


def edge_w(tl, tc, w, form):
    """switching weight 0..1 at times tl (after the row's slot 0 start) for an edge centred tc of width w (E6 width)."""
    if form == 'E3':
        x = np.clip((tl - (tc - 0.25 * w)) / (0.5 * w), 0.0, 1.0)
        return 0.5 * (1 - np.cos(np.pi * x))
    x = np.clip((tl - (tc - 0.5 * w)) / w, 0.0, 1.0)
    v = 0.5 * (1 - np.cos(np.pi * x))
    if form == 'EH':
        v = np.where(tl < tc, 0.0, v)
    return v


def main():
    job = json.load(open(sys.argv[1])); out = sys.argv[2]
    cell = job.get('cell', 'G1'); N = job.get('N', 99); npp = job.get('npp', 400); nsl = job.get('nslots', 17)
    fs = job.get('fs', 1.0); S = E.SLOT * fs; edge = 4.0 * fs; Tset = job.get('Tset', 150.0)
    swc, sww = job.get('sw_c', 54.0) * fs, job.get('sw_w', 6.0) * fs
    feed = job.get('feed', 'top'); tr = np.asarray(job.get('tr', TR5), float) * fs
    rows = job['rows']; B = len(rows)
    cells = [r.get('cell', cell) for r in rows]
    forms = [r.get('edge', job.get('edge_form', 'E6')) for r in rows]
    A = np.array([r.get('A', 0.0197) for r in rows], float)
    bits = np.array([r['bits'] for r in rows], float)
    lv0 = np.array([r.get('lv0', [0.0, 0.0]) for r in rows], float)
    lv1 = np.array([r.get('lv1', [0.0, 0.0]) for r in rows], float)
    LV = lv0[:, None, :] + bits[:, :, None] * (lv1 - lv0)[:, None, :]        # (B,nsl,2)
    nA = np.array([r.get('noiseA', 0.0) for r in rows], float)
    CPH = np.array([np.exp(1j * g2_row.tone_phases(r['seed'])) if r.get('noiseA', 0.0) > 0 else np.zeros(NT) for r in rows]).T
    fset = sorted(set(forms))

    def sig(t):
        out = np.repeat(LV[:, 0][None], len(t), axis=0)                      # (nt,B,2)
        tl = t - Tset
        for j in range(1, nsl):
            d = LV[:, j] - LV[:, j - 1]
            if not np.any(d != 0):
                continue
            tc = (j - 1) * S + swc
            for fm in fset:
                sel = np.array([f == fm for f in forms])
                w = edge_w(tl, tc, sww, fm)
                out[:, sel] += w[:, None, None] * d[sel][None]
        return out[:, :, None, :]

    def clock(t):
        w, j = E.window(t - Tset, nsl, S=S, edge=edge)
        return A[None] * w[:, None] * np.sin(E.W0 * t)[:, None]

    def noise(t):
        if not np.any(nA > 0):
            return np.zeros((len(t), B))
        ex = np.exp(1j * 2 * np.pi * np.outer(t, NF))
        return (ex @ CPH).imag * (nA / 16.0)[None]

    def inp(t):
        x = noise(t)
        if feed == 'clamp':
            x = x + clock(t)
        return x[:, :, None]

    gsw = None
    if feed == 'top':
        def gsw(t):
            g = np.zeros((len(t), B, 1, 3)); g[:, :, 0, 2] = clock(t); return g
    m = L.mat([True] * B, B)
    sim = G.GSim(N, npp, cells, J=[r['J'] for r in rows], sig0=LV[:, 0][:, None, :], sig=sig, gsw=gsw, C=1, visc=True,
                 dec=max(1, npp // 150), noiseA=0.0, inp=inp, yref=True, **m)
    lw = []
    for lv in (lv0, lv1):
        s2 = G.GSim(N, npp, cells, J=[r['J'] for r in rows], sig0=lv[:, None, :], C=1, visc=True, **m)
        lw.append(s2.landau()[:, 0]); del s2
    # observers
    trk = bool(job.get('track', False)); prof = job.get('profiles')
    st = dict(u=torch.zeros(B, dtype=torch.float64), node=torch.zeros(B, dtype=torch.long), n=torch.zeros(B, dtype=torch.long))
    psteps = {}; psnap = []
    if prof:
        for t_ in prof['t']:
            psteps[int(round(t_ / sim.dt))] = t_
        prow = prof['rows']

    def hook(s, hn, qn):
        if trk:
            u = (qn[:, 0, 1:N + 2] / hn[:, 0, 1:N + 2]).abs()
            mx, ix = u.max(dim=-1)
            upd = mx > st['u']
            if bool(upd.any()):
                st['u'] = torch.where(upd, mx, st['u']); st['node'] = torch.where(upd, ix + 1, st['node'])
                st['n'] = torch.where(upd, torch.full_like(st['n'], s.n), st['n'])
        if prof and s.n in psteps:
            hs = s._hsK(torch.tensor(np.asarray(sig(np.array([s.n * s.dt])), float)[0], dtype=G.DT, device=G.DEV))[0] \
                if s.sig is not None else s.hs_static
            psnap.append(dict(t=s.n * s.dt, dh=(hn[prow, 0, 1:N + 2] - hs[prow, 0, 1:N + 2]).cpu().numpy(),
                              u=(qn[prow, 0, 1:N + 2] / hn[prow, 0, 1:N + 2]).cpu().numpy(),
                              hs=hs[prow, 0, 1:N + 2].cpu().numpy()))
    if trk or prof:
        sim.hook = hook
    t0 = time.time()
    ttot = Tset + nsl * S + 1.0
    sim.run(int(math.ceil(ttot / sim.dt)))
    t, y = sim.series(); y = y[:, :, 0]
    Z = np.zeros((B, len(tr), nsl), complex)
    for k, r_ in enumerate(tr):
        for j in range(nsl):
            Z[:, k, j] = L.ph(t, y, E.W0, Tset + j * S + r_, 1)
    zf = L.ph(t, y, E.W0, Tset - 1.0, 1); zf2 = L.ph(t, y, E.W0, Tset - 21.0, 1)
    msk = (t >= Tset - 1 - E.TC) & (t < Tset - 1); msk2 = (t >= Tset - 21 - E.TC) & (t < Tset - 21)
    res = dict(job=job, Zre=Z.real, Zim=Z.imag, umax=sim.umax_np()[:, 0], slow0=lw[0], slow1=lw[1],
               Zfree=np.abs(zf), Zfree20=np.abs(zf2), ymean_end=y[msk].mean(axis=0), ymean_20=y[msk2].mean(axis=0),
               dead=sim.dead, seconds=time.time() - t0, S=S, tr=tr, dt=sim.dt, dec=sim.dec, device=str(E.DEV))
    xs = np.array([np.clip(sim.x[b], 0.0, sim.L[b]) * E.LU_NM for b in range(B)])     # (B,M) nm
    if trk:
        tu = st['n'].numpy() * sim.dt
        res.update(trk_u=st['u'].numpy(), trk_x_nm=xs[np.arange(B), st['node'].numpy()], trk_t=tu,
                   trk_slot=np.floor((tu - Tset) / S), trk_t_in_slot=(tu - Tset) - np.floor((tu - Tset) / S) * S)
    if prof:
        res['prof_t'] = [p['t'] for p in psnap]; res['prof_dh'] = np.array([p['dh'] for p in psnap])
        res['prof_u'] = np.array([p['u'] for p in psnap]); res['prof_hs'] = np.array([p['hs'] for p in psnap])
        res['prof_x_nm'] = xs[prow][:, 1:N + 2]; res['prof_rows'] = prow
    trc = job.get('traces')
    if trc:
        ev = max(1, trc.get('every', 8) // sim.dec)
        a, b_ = trc['slots']
        mk = (t >= Tset + a * S) & (t < Tset + (b_ + 1) * S)
        idx = np.nonzero(mk)[0][::ev]
        tt = t[idx]
        res['tr_t'] = tt; res['tr_rows'] = trc['rows']
        res['tr_clock'] = clock(tt)[:, trc['rows']]
        res['tr_sig'] = sig(tt)[:, trc['rows'], 0, :]
        res['tr_y'] = y[idx][:, trc['rows']]
    json.dump(L.jsonable(res), open(out, 'w'))
    print('done', round(time.time() - t0, 1), 's, B', B, 'umax max', float(np.max(sim.umax_np())), 'dead', int(sim.dead.sum()))


if __name__ == '__main__':
    main()
