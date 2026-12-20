# Round 2: the read rule of BRIEF4 Section 4, exactly as written there (fixed before any run). New file.
import json, numpy as np

BITS_A = np.array([0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0])
BITS_B = np.array([0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0])
K = np.arange(1, 17)                       # counted slots
TS = (BITS_A ^ BITS_B)[K]; TC_ = (BITS_A & BITS_B)[K]


def load(files):
    rows = []
    for f in files:
        d = json.load(open(f))
        Z = np.array(d['Zre']) + 1j * np.array(d['Zim'])
        for b, r in enumerate(d['job']['rows']):
            rows.append(dict(tag=r['tag'], noiseA=r.get('noiseA', 0.0), seed=r.get('seed', 0), Z=Z[b], umax=d['umax'][b],
                             slow0=d['slow0'][b], slow1=d['slow1'][b], dead=d['dead'][b], Zfree=d['Zfree'][b], Zfree20=d['Zfree20'][b],
                             file=f))
    return rows


def axes(ZA, ZB):
    """ZA, ZB: (17,) noise-free phasors at one read end -> the axes, thresholds and margins of BRIEF4 Section 4."""
    ZD = (ZA - ZB)[K]; ZP = (ZA + ZB)[K]
    a = BITS_A[K]; b = BITS_B[K]
    thS = np.angle(ZD[(a == 1) & (b == 0)].mean())
    vS = (ZD * np.exp(-1j * thS)).real
    one_min = np.abs(vS[TS == 1]).min(); zero_max = np.abs(vS[TS == 0]).max()
    cS = 0.5 * (one_min + zero_max); mS = 0.5 * (one_min - zero_max)
    best = None
    for thd in np.arange(0.0, 360.0, 0.5):
        vC = (ZP * np.exp(-1j * np.radians(thd))).real
        gap = vC[TC_ == 1].min() - vC[TC_ == 0].max()
        if best is None or gap > best[1] + 1e-15:
            best = (thd, gap, 0.5 * (vC[TC_ == 1].min() + vC[TC_ == 0].max()))
    thC, gap, cC = best
    return dict(th_S=float(np.degrees(thS)), c_S=float(cS), m_S=float(mS), th_C=float(thC), c_C=float(cC), m_C=float(0.5 * gap))


def vals(ax, ZA, ZB):
    ZD = (ZA - ZB)[K]; ZP = (ZA + ZB)[K]
    vS = (ZD * np.exp(-1j * np.radians(ax['th_S']))).real
    vC = (ZP * np.exp(-1j * np.radians(ax['th_C']))).real
    return vS, vC


def judge(ax, nf, pairs):
    """nf: (ZA, ZB) noise-free at this read end; pairs: list of (ZA, ZB) noisy. Counts, spreads, F, lowest right levels."""
    vS0, vC0 = vals(ax, *nf)
    dS, dC, wS, wC, lS, lC, lSa, lCa = [], [], 0, 0, [], [], [], []
    for ZA, ZB in pairs:
        vS, vC = vals(ax, ZA, ZB)
        dS.append(vS - vS0); dC.append(vC - vC0)
        decS = np.abs(vS) > ax['c_S']; decC = vC > ax['c_C']
        wS += int((decS != (TS == 1)).sum()); wC += int((decC != (TC_ == 1)).sum())
        levS = np.where(TS == 1, np.abs(vS) - ax['c_S'], ax['c_S'] - np.abs(vS)) / ax['m_S'] if ax['m_S'] > 0 else np.full(16, np.nan)
        levC = np.where(TC_ == 1, vC - ax['c_C'], ax['c_C'] - vC) / ax['m_C'] if ax['m_C'] > 0 else np.full(16, np.nan)
        lS += list(levS[levS > 0]); lC += list(levC[levC > 0]); lSa += list(levS); lCa += list(levC)
    n = 16 * len(pairs)
    spS = float(np.sqrt(np.mean(np.concatenate(dS) ** 2))) if pairs else float('nan')
    spC = float(np.sqrt(np.mean(np.concatenate(dC) ** 2))) if pairs else float('nan')
    return dict(n=n, wrong_S=wS, wrong_C=wC, spread_S=spS, spread_C=spC, F_S=ax['m_S'] / spS if pairs else None,
                F_C=ax['m_C'] / spC if pairs else None,
                lowest_right_S=float(min(lS)) if lS else None, lowest_right_C=float(min(lC)) if lC else None,
                lowest_S_all=float(np.nanmin(lSa)) if lSa else None, lowest_C_all=float(np.nanmin(lCa)) if lCa else None)


def split(rows, prefix):
    """rows of one design (tags prefix_A_nf, prefix_B_nf, prefix_A_n<lvl>_<k>, prefix_B_n<lvl>_<k>) -> nf pair and noisy pairs per level."""
    by = {r['tag']: r for r in rows if r['tag'].startswith(prefix + '_')}
    nf = (by[prefix + '_A_nf'], by[prefix + '_B_nf']) if prefix + '_A_nf' in by else None
    lv = {}
    for t, r in by.items():
        p = t[len(prefix) + 1:].split('_')
        if p[0] == 'A' and p[1] != 'nf':
            key = '_'.join(p[1:]); tb = prefix + '_B_' + key
            lv.setdefault(p[1], []).append((r, by[tb]))
    return nf, lv


def tune(rows, prefix, lvl='n0.0038'):
    nf, lv = split(rows, prefix)
    pairs = lv.get(lvl, [])
    per = []
    for i in range(nf[0]['Z'].shape[0]):
        ax = axes(nf[0]['Z'][i], nf[1]['Z'][i])
        j = judge(ax, (nf[0]['Z'][i], nf[1]['Z'][i]), [(a['Z'][i], b['Z'][i]) for a, b in pairs])
        per.append(dict(i_tr=i, **ax, **j, score=min(j['F_S'], j['F_C'])))
    best = max(per, key=lambda d: d['score'])
    allr = [nf[0], nf[1]] + [r for p in pairs for r in p]
    umax_n = max(r['umax'] for p in pairs for r in p)
    return dict(best=best, per_tr=per, umax=float(umax_n), umax_nf=float(max(nf[0]['umax'], nf[1]['umax'])),
                slowest_s0=float(min(nf[0]['slow0'], nf[1]['slow0'])), slowest_s1=float(min(nf[0]['slow1'], nf[1]['slow1'])),
                dead=int(sum(bool(r['dead']) for r in allr)), zfree=float(max(r['Zfree'] for r in allr)),
                zfree20=float(max(r['Zfree20'] for r in allr)), n_rows=len(pairs))


def test(rows, prefix, ax, i_tr, nf_rows=None):
    """frozen axes ax and read-end index; nf for the spreads: nf_rows (the tuning noise-free pair) or the noise-free pair in rows."""
    nf, lv = split(rows, prefix)
    if nf_rows is not None:
        nf = nf_rows
    out = {}
    for k, pairs in lv.items():
        j = judge(ax, (nf[0]['Z'][i_tr], nf[1]['Z'][i_tr]), [(a['Z'][i_tr], b['Z'][i_tr]) for a, b in pairs])
        j['umax'] = float(max(r['umax'] for p in pairs for r in p)); j['margin_ceiling'] = 1 - j['umax'] / 0.429
        j['n_rows'] = len(pairs); j['dead'] = int(sum(bool(r['dead']) for p in pairs for r in p))
        out[k] = j
    return out
