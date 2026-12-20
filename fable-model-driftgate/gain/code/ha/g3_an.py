# Round 3: the read rule of BRIEF4 Section 4 (SUM, CARRY; from g2_an.py, unchanged) plus OR of BRIEF5 Section 3. New file.
# Also lists every wrong slot (row, slot, input pair, output), BRIEF5 rule 6.
import json, numpy as np
import g2_an as A2
from g2_an import BITS_A, BITS_B, K, TS, TC_, load, split

TO = (BITS_A | BITS_B)[K]                  # OR truth of the counted slots
PAIRS = [f'({a},{b})' for a, b in zip(BITS_A[K], BITS_B[K])]


def or_axis(ZP):
    best = None
    for thd in np.arange(0.0, 360.0, 0.5):
        v = (ZP * np.exp(-1j * np.radians(thd))).real
        gap = v[TO == 1].min() - v[TO == 0].max()
        if best is None or gap > best[1] + 1e-15:
            best = (thd, gap, 0.5 * (v[TO == 1].min() + v[TO == 0].max()))
    return dict(th_O=float(best[0]), c_O=float(best[2]), m_O=float(0.5 * best[1]))


def axes(ZA, ZB):
    ax = A2.axes(ZA, ZB)
    ax.update(or_axis((ZA + ZB)[K]))
    return ax


def vals(ax, ZA, ZB):
    ZD = (ZA - ZB)[K]; ZP = (ZA + ZB)[K]
    vS = (ZD * np.exp(-1j * np.radians(ax['th_S']))).real
    vC = (ZP * np.exp(-1j * np.radians(ax['th_C']))).real
    vO = (ZP * np.exp(-1j * np.radians(ax['th_O']))).real
    return vS, vC, vO


def levels(ax, vS, vC, vO):
    lS = np.where(TS == 1, np.abs(vS) - ax['c_S'], ax['c_S'] - np.abs(vS)) / ax['m_S'] if ax['m_S'] > 0 else np.full(16, np.nan)
    lC = np.where(TC_ == 1, vC - ax['c_C'], ax['c_C'] - vC) / ax['m_C'] if ax['m_C'] > 0 else np.full(16, np.nan)
    lO = np.where(TO == 1, vO - ax['c_O'], ax['c_O'] - vO) / ax['m_O'] if ax['m_O'] > 0 else np.full(16, np.nan)
    return lS, lC, lO


def judge(ax, nf, pairs, tags=None):
    """nf: (ZA, ZB) noise-free; pairs: list of (ZA, ZB) noisy; tags: row names. Counts, spreads, F, lowest right levels, wrong list."""
    v0 = vals(ax, *nf)
    d = [[], [], []]; w = [0, 0, 0]; low = [[], [], []]; lowall = [[], [], []]; wl = []
    truth = (TS, TC_, TO)
    for n, (ZA, ZB) in enumerate(pairs):
        v = vals(ax, ZA, ZB)
        dec = (np.abs(v[0]) > ax['c_S'], v[1] > ax['c_C'], v[2] > ax['c_O'])
        lv = levels(ax, *v)
        for o in range(3):
            d[o].append(v[o] - v0[o])
            bad = dec[o] != (truth[o] == 1)
            w[o] += int(bad.sum())
            for k in np.nonzero(bad)[0]:
                wl.append(dict(row=(tags[n] if tags else n), slot=int(K[k]), pair=PAIRS[k], output='SCO'[o], level=float(lv[o][k])))
            low[o] += list(lv[o][lv[o] > 0]); lowall[o] += list(lv[o])
    n = 16 * len(pairs)
    sp = [float(np.sqrt(np.mean(np.concatenate(x) ** 2))) if pairs else float('nan') for x in d]
    m = (ax['m_S'], ax['m_C'], ax['m_O'])
    out = dict(n=n, wrong_S=w[0], wrong_C=w[1], wrong_O=w[2], spread_S=sp[0], spread_C=sp[1], spread_O=sp[2])
    for o, nm in enumerate('SCO'):
        out['F_' + nm] = m[o] / sp[o] if pairs else None
        out['lowest_right_' + nm] = float(min(low[o])) if low[o] else None
        out['lowest_all_' + nm] = float(np.nanmin(lowall[o])) if lowall[o] else None
    out['wrong_list'] = wl
    return out


def tune(rows, prefix, lvl='n0.0038'):
    nf, lv = split(rows, prefix)
    pairs = lv.get(lvl, [])
    per = []
    for i in range(nf[0]['Z'].shape[0]):
        ax = axes(nf[0]['Z'][i], nf[1]['Z'][i])
        j = judge(ax, (nf[0]['Z'][i], nf[1]['Z'][i]), [(a['Z'][i], b['Z'][i]) for a, b in pairs], [a['tag'] for a, b in pairs]) \
            if pairs else dict()
        sc = min(j['F_S'], j['F_C']) if pairs and ax['m_S'] > 0 and ax['m_C'] > 0 else -1e9
        per.append(dict(i_tr=i, **ax, **j, score=sc))
    best = max(per, key=lambda d: d['score'])
    allr = [nf[0], nf[1]] + [r for p in pairs for r in p]
    umax_n = max(r['umax'] for p in pairs for r in p) if pairs else None
    return dict(best=best, per_tr=per, umax=umax_n, umax_nf=float(max(nf[0]['umax'], nf[1]['umax'])),
                slowest_s0=float(min(nf[0]['slow0'], nf[1]['slow0'])), slowest_s1=float(min(nf[0]['slow1'], nf[1]['slow1'])),
                dead=int(sum(bool(r['dead']) for r in allr)), n_rows=len(pairs))


def test(rows, prefix, ax, i_tr, nf_rows=None):
    nf, lv = split(rows, prefix)
    if nf_rows is not None:
        nf = nf_rows
    out = {}
    for k, pairs in lv.items():
        j = judge(ax, (nf[0]['Z'][i_tr], nf[1]['Z'][i_tr]), [(a['Z'][i_tr], b['Z'][i_tr]) for a, b in pairs], [a['tag'] for a, b in pairs])
        j['umax'] = float(max(r['umax'] for p in pairs for r in p)); j['margin_ceiling'] = 1 - j['umax'] / 0.429
        j['n_rows'] = len(pairs); j['dead'] = int(sum(bool(r['dead']) for p in pairs for r in p))
        out[k] = j
    return out


def noisefree_check(ax, ZA, ZB):
    """frozen axes on a noise-free pair: is every slot right, and the lowest right level of each output (in units of the frozen margin)."""
    v = vals(ax, ZA, ZB); lv = levels(ax, *v)
    return dict(all_right=bool(all(np.nanmin(l) > 0 for l in lv)), low_S=float(np.nanmin(lv[0])), low_C=float(np.nanmin(lv[1])),
                low_O=float(np.nanmin(lv[2])), resid_eq_max=float(np.abs((ZA - ZB)[K][TS == 0]).max()))
