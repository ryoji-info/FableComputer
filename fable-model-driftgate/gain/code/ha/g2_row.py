# Round 2 (BRIEF4): arm rows of the two-cell half adder by phase control. New file.
# usage: g2_row.py job.json out.json
# job: {cell (default G1), N (99), npp (400), Tset (150), fs (slot scale, 1 = Part V's slot), nslots (17), feed ('top' | 'clamp'),
#       tr (read ends in units after the slot start, scaled by fs; default BRIEF4's five), sw_c (54.0), sw_w (6.0) (switching edge centre
#       and width, scaled by fs), traces ({rows: [...], slots: [a, b], every: 8}, optional),
#       rows: [{tag, J, A (clock amplitude), bits (per slot), lv0 [s_src, s_drn] (bit 0), lv1 [s_src, s_drn] (bit 1), noiseA, seed,
#               cell (optional, per row)}]}
# Model: GSim (g_engine.py) with yref=True: y = h(L,t) - h_ref(L,t). Clock 'top': h_ref += A E(t) sin(w0 t) at every point (top gate);
#   the clamp follows h_ref. Clock 'clamp': the same wave added at the source clamp only.
# S-gate levels: the level of slot j (bit of slot j) is in force from the edge before it; the edge from slot j-1 to slot j is a raised
#   cosine of width sw_w centred sw_c after the start of slot j-1 (slot 0's level from t = 0, i.e. also during the settling time).
# Noise (BRIEF4 2): 256 evenly spaced tones in Part V's band F0 (1 +- 0.25), each of amplitude noiseA/16, phases from the row's own
#   seed (numpy default_rng(seed)); it repeats (with sign change) only after 510 carrier periods.
import os, sys, json, time, math
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
os.environ.setdefault('T2_CASE', '1thz')
import numpy as np, torch, g_lib as L, ha_engine as E, g_engine as G

NT = 256
NF = E.F0 * (1 + 0.25 * np.linspace(-1, 1, NT))
TR5 = [38.864, 42.864, 46.864, 50.864, 54.864]


def add_cell_variant(name, base, fac):
    lens, Ks = E.CELLS[base]
    E.CELLS[name] = ([l * fac for l in lens], list(Ks)); E.PEDGE_CELL[name] = E.PEDGE_CELL[base]
    G.G0STRETCH[name] = G.G0STRETCH[base]


add_cell_variant('G1L101', 'G1', 1.01)        # E5: every stretch of G1 times 1.01 (same stack, same K)


def tone_phases(seed):
    return np.random.default_rng(int(seed)).uniform(0, 2 * np.pi, NT)


def main():
    job = json.load(open(sys.argv[1])); out = sys.argv[2]
    cell = job.get('cell', 'G1'); N = job.get('N', 99); npp = job.get('npp', 400); nsl = job.get('nslots', 17)
    fs = job.get('fs', 1.0); S = E.SLOT * fs; edge = 4.0 * fs; Tset = job.get('Tset', 150.0)
    swc, sww = job.get('sw_c', 54.0) * fs, job.get('sw_w', 6.0) * fs
    feed = job.get('feed', 'top'); tr = np.asarray(job.get('tr', TR5), float) * fs
    rows = job['rows']; B = len(rows)
    cells = [r.get('cell', cell) for r in rows]
    A = np.array([r.get('A', 0.0197) for r in rows], float)
    bits = np.array([r['bits'] for r in rows], float)                      # (B,nsl)
    lv0 = np.array([r.get('lv0', [0.0, 0.0]) for r in rows], float)          # (B,2)
    lv1 = np.array([r.get('lv1', [0.0, 0.0]) for r in rows], float)
    LV = lv0[:, None, :] + bits[:, :, None] * (lv1 - lv0)[:, None, :]        # (B,nsl,2)
    nA = np.array([r.get('noiseA', 0.0) for r in rows], float)
    CPH = np.array([np.exp(1j * tone_phases(r['seed'])) if r.get('noiseA', 0.0) > 0 else np.zeros(NT) for r in rows]).T   # (NT,B)

    def sig(t):
        out = np.repeat(LV[:, 0][None], len(t), axis=0)                      # (nt,B,2)
        tl = t - Tset
        for j in range(1, nsl):
            x = np.clip((tl - ((j - 1) * S + swc - 0.5 * sww)) / sww, 0.0, 1.0)
            w = 0.5 * (1 - np.cos(np.pi * x))
            d = LV[:, j] - LV[:, j - 1]
            if np.any(d != 0):
                out += w[:, None, None] * d[None]
        return out[:, :, None, :]                                           # (nt,B,1,2)

    def clock(t):
        w, j = E.window(t - Tset, nsl, S=S, edge=edge)
        return A[None] * w[:, None] * np.sin(E.W0 * t)[:, None]             # (nt,B)

    def noise(t):
        if not np.any(nA > 0):
            return np.zeros((len(t), B))
        ex = np.exp(1j * 2 * np.pi * np.outer(t, NF))                       # (nt,NT)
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
    # static slowest wave against the drift in both states (BRIEF3 4.8)
    lw = []
    for lv in (lv0, lv1):
        s2 = G.GSim(N, npp, cells, J=[r['J'] for r in rows], sig0=lv[:, None, :], C=1, visc=True, **m)
        lw.append(s2.landau()[:, 0]); del s2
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
