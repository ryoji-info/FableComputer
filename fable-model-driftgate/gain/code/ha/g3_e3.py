# Round 3 copy of g2_e3.py (R3 of BRIEF5); one addition: job key 'traces' {row, slots, every} stores the drain waves of the 4 cells.
# Round 2, E3: the two arm cells plus one output cell behind each port, in one row of 4 cells (C = 4). New file.
# cells: 0 = arm A (bit a), 1 = arm B (bit b), 2 = output cell of the difference port, 3 = output cell of the sum port.
# Arms: as g2_row.py (top-gate clock with the slot window, source-side S-gate levels by the bits, clamp noise).
# Output cells: unshifted G1 at the same bias J, no clock, own clamp noise (independent tones), fed through Part V's links
#   (ha_engine.Sim._link: gain x (y_src delayed - its mean over 2 carrier periods)); difference port: A -> 2 delay 1 TC, B -> 2 delay 1.5 TC;
#   sum port: A -> 3 and B -> 3, delay 1 TC each. All drains y = h(L) - h_ref(L).
# usage: g2_e3.py job.json out.json ; job: {J, A, lv0, lv1, gD, gP, tr (list of read ends after the slot start), rows: [{tag, noiseA, seed}]}
import os, sys, json, time, math
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
os.environ.setdefault('T2_CASE', '1thz')
import numpy as np, torch, g_lib as L, ha_engine as E, g_engine as G
from g2_mk import BITS_A, BITS_B

NT = 256; NF = E.F0 * (1 + 0.25 * np.linspace(-1, 1, NT)); C = 4


def main():
    job = json.load(open(sys.argv[1])); out = sys.argv[2]
    N, npp, nsl, Tset = 99, 400, 17, 150.0
    S = E.SLOT; edge = 4.0; swc, sww = 54.0, 6.0
    rows = job['rows']; B = len(rows)
    A = job['A']; J = job['J']; lv0 = np.array(job['lv0'], float); lv1 = np.array(job['lv1'], float)
    LV = np.zeros((nsl, C, 2))
    for j in range(nsl):
        LV[j, 0] = lv1 if BITS_A[j] else lv0
        LV[j, 1] = lv1 if BITS_B[j] else lv0
    nA = np.array([r.get('noiseA', 0.0) for r in rows], float)
    CPH = np.zeros((NT, B, C), complex)
    for b, r in enumerate(rows):
        if r.get('noiseA', 0.0) > 0:
            CPH[:, b, :] = np.exp(1j * np.random.default_rng(int(r['seed'])).uniform(0, 2 * np.pi, (NT, C)))

    def sig(t):
        o = np.repeat(LV[0][None], len(t), axis=0)                 # (nt,C,2)
        tl = t - Tset
        for j in range(1, nsl):
            d = LV[j] - LV[j - 1]
            if np.any(d != 0):
                x = np.clip((tl - ((j - 1) * S + swc - 0.5 * sww)) / sww, 0.0, 1.0)
                o += (0.5 * (1 - np.cos(np.pi * x)))[:, None, None] * d[None]
        return np.repeat(o[:, None], B, axis=1)                    # (nt,B,C,2)

    def clock(t):
        w, _ = E.window(t - Tset, nsl, S=S, edge=edge)
        return A * w * np.sin(E.W0 * t)

    def gsw(t):
        g = np.zeros((len(t), B, C, 3)); c = clock(t)
        g[:, :, 0, 2] = c[:, None]; g[:, :, 1, 2] = c[:, None]
        return g

    def inp(t):
        ex = np.exp(1j * 2 * np.pi * np.outer(t, NF))              # (nt,NT)
        return np.einsum('tk,kbc->tbc', ex, CPH).imag * (nA / 16.0)[None, :, None]

    TCs = E.TC; dstep = E.TP / npp
    lk = [(0, 2, job['gD'], 1.0 * TCs), (1, 2, job['gD'], 1.5 * TCs), (0, 3, job['gP'], 1.0 * TCs), (1, 3, job['gP'], 1.0 * TCs)]
    links = ([l[0] for l in lk], [l[1] for l in lk], np.array([[int(round(l[3] / dstep)) for l in lk]] * B),
             np.array([[l[2] for l in lk]] * B, float))
    m = L.mat([True] * B, B)
    sim = G.GSim(N, npp, ['G1'] * B, J=[J] * B, sig0=sig(np.array([0.0]))[0], sig=sig, gsw=gsw, C=C, visc=True,
                 dec=max(1, npp // 150), noiseA=0.0, inp=inp, links=links, yref=True, **m)
    t0 = time.time()
    sim.run(int(math.ceil((Tset + nsl * S + 12.0) / sim.dt)))
    t, y = sim.series()                                            # (nt,B,C)
    tr = np.asarray(job['tr'], float)
    Z = np.zeros((B, C, len(tr), nsl), complex)
    for k, r_ in enumerate(tr):
        for j in range(nsl):
            Z[:, :, k, j] = L.ph(t, y, E.W0, Tset + j * S + r_, 1)
    res = dict(job=job, Zre=Z.real, Zim=Z.imag, umax=sim.umax_np(), dead=sim.dead, seconds=time.time() - t0, tr=tr)
    trc = job.get('traces')                                        # round 3 (g3_e3.py): drain waves of all 4 cells of one row
    if trc:
        ev = max(1, trc.get('every', 8) // sim.dec); a, b_ = trc['slots']
        mk = (t >= Tset + a * S) & (t < Tset + (b_ + 1) * S); idx = np.nonzero(mk)[0][::ev]
        res['tr_t'] = t[idx]; res['tr_y'] = y[idx][:, trc['row'], :]; res['tr_row'] = trc['row']
    json.dump(L.jsonable(res), open(out, 'w'))
    print('done', round(time.time() - t0, 1), 's B', B, 'umax', float(sim.umax_np().max()), 'dead', int(sim.dead.sum()))


if __name__ == '__main__':
    main()
