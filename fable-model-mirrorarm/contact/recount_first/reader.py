# My own reader of the half adder, written from the text of Part VI's Appendix C (rules 1 to 9), Section 6.2 and
# Section 7.9 (what Table 5 calls sizes, phase and wave for unequal bits). No reading code of the package or of the
# driver was opened or copied for it.
#
# Shapes: ZA, ZB are complex arrays [read end][slot], slots 0 ... 16; a, b are the 17 bits of the two arms.
# Slot 0 is the warm-up and is never counted (rule 2: k = 1 ... 16).
import numpy as np

COUNTED = np.arange(1, 17)
SCAN = np.arange(720) * 0.5            # rule 4: 0 to 359.5 degrees in steps of 0.5
SPEED_LIMIT = 0.386                    # rule 9
WAVE_LIMIT = 0.429                     # rule 9


def truth(a, b):
    a = np.asarray(a)[COUNTED]
    b = np.asarray(b)[COUNTED]
    return a, b, (a != b), (a == 1) & (b == 1), (a == 1) | (b == 1)


def scan_axis(ZP, ones):
    """Rules 4 and 5: axis scanned for the largest gap between the smallest projection of the slots that must give 1
    and the largest projection of the other slots."""
    rot = np.exp(-1j * np.deg2rad(SCAN))
    v = np.real(rot[:, None] * ZP[None, :])          # [angle][slot]
    gap = v[:, ones].min(axis=1) - v[:, ~ones].max(axis=1)
    i = int(np.argmax(gap))
    lo = v[i, ones].min()
    hi = v[i, ~ones].max()
    return dict(theta=float(SCAN[i]), c=float(0.5 * (lo + hi)), m=float(0.5 * (lo - hi)))


def frozen_read(ZA, ZB, a, b):
    """Axes, thresholds and margins from the noise-free pair at ONE read end. ZA, ZB: [17] complex."""
    _, _, uneq, both, some = truth(a, b)
    aa = np.asarray(a)[COUNTED]
    bb = np.asarray(b)[COUNTED]
    D = (ZA - ZB)[COUNTED]
    P = (ZA + ZB)[COUNTED]
    ten = (aa == 1) & (bb == 0)
    thS = float(np.angle(D[ten].mean()))             # rule 3
    vS = np.real(D * np.exp(-1j * thS))
    lo = np.abs(vS[uneq]).min()
    hi = np.abs(vS[~uneq]).max()
    S = dict(theta=float(np.rad2deg(thS)), c=float(0.5 * (lo + hi)), m=float(0.5 * (lo - hi)))
    C = scan_axis(P, both)
    O = scan_axis(P, some)
    return dict(SUM=S, CARRY=C, OR=O)


def project(ZA, ZB, fr):
    """Projections v_S (signed), v_C, v_O of the counted slots with frozen axes."""
    D = (ZA - ZB)[COUNTED]
    P = (ZA + ZB)[COUNTED]
    return dict(SUM=np.real(D * np.exp(-1j * np.deg2rad(fr['SUM']['theta']))),
                CARRY=np.real(P * np.exp(-1j * np.deg2rad(fr['CARRY']['theta']))),
                OR=np.real(P * np.exp(-1j * np.deg2rad(fr['OR']['theta']))))


def decide(v, fr, a, b):
    """For each output: array of wrong flags and the signed distance from the threshold in units of the margin
    (positive = right side)."""
    _, _, uneq, both, some = truth(a, b)
    out = {}
    for k, want in (('SUM', uneq), ('CARRY', both), ('OR', some)):
        x = np.abs(v[k]) if k == 'SUM' else v[k]
        one = x > fr[k]['c']                          # rules 3 to 5: 1 if above the threshold
        wrong = one != want
        dist = np.where(want, x - fr[k]['c'], fr[k]['c'] - x)
        out[k] = (wrong, dist / fr[k]['m'] if fr[k]['m'] != 0 else dist * np.nan, one)
    return out


def read_level(pairs, nf, fr, t):
    """One noise level at read end index t. pairs: list of (ZA, ZB, a, b) with ZA [5][17]; nf the noise-free pair."""
    v0 = project(nf[0][t], nf[1][t], fr)
    diff = {k: [] for k in v0}
    diffabs = []
    wrong = {k: 0 for k in v0}
    low = {k: np.inf for k in v0}
    lst = []
    near = {k: np.inf for k in v0}
    for ip, (ZA, ZB, a, b) in enumerate(pairs):
        v = project(ZA[t], ZB[t], fr)
        d = decide(v, fr, a, b)
        for k in v0:
            diff[k].append(v[k] - v0[k])
            w, dist, one = d[k]
            wrong[k] += int(w.sum())
            near[k] = min(near[k], float(np.abs(dist).min()))
            if (~w).any():
                low[k] = min(low[k], float(dist[~w].min()))
            for s in np.nonzero(w)[0]:
                lst.append(dict(pair=ip, slot=int(COUNTED[s]), a=int(a[COUNTED[s]]), b=int(b[COUNTED[s]]), output=k,
                                level=float(dist[s])))
        diffabs.append(np.abs(v['SUM']) - np.abs(v0['SUM']))
    spread = {k: float(np.sqrt(np.mean(np.concatenate(diff[k]) ** 2))) for k in v0}
    F = {k: fr[k]['m'] / spread[k] for k in v0}
    Fabs = fr['SUM']['m'] / float(np.sqrt(np.mean(np.concatenate(diffabs) ** 2)))
    return dict(slots=16 * len(pairs), wrong=wrong, lowest_right={k: (low[k] if np.isfinite(low[k]) else None) for k in low},
                spread=spread, F=F, F_SUM_with_sizes=Fabs, wrong_list=lst, nearest_to_threshold=near)


def noise_free_waves(ZA, ZB, a, b, t):
    """Section 7.9, Table 5: sizes, phase and wave for unequal bits as means over the counted slots without noise."""
    aa = np.asarray(a)[COUNTED]
    bb = np.asarray(b)[COUNTED]
    A = ZA[t][COUNTED]
    B = ZB[t][COUNTED]
    z0 = np.concatenate([A[aa == 0], B[bb == 0]])
    z1 = np.concatenate([A[aa == 1], B[bb == 1]])
    un = aa != bb
    return dict(size0=float(np.abs(z0).mean()), size1=float(np.abs(z1).mean()),
                size0_of_mean=float(abs(z0.mean())), size1_of_mean=float(abs(z1.mean())),
                angle_deg=float(np.rad2deg(np.angle(z1.mean() * np.conj(z0.mean())))),
                wave_unequal=float(np.abs((A - B)[un]).mean()),
                wave_unequal_of_means=float(abs(z1.mean() - z0.mean())),
                residue_equal=float(np.abs((A - B)[~un]).max()))


def tune_clock(nf, thermal):
    """All five read ends of one clock; rule 8 picks the end. nf = (ZA, ZB, a, b); thermal = list of the same."""
    ends = []
    for t in range(5):
        fr = frozen_read(nf[0][t], nf[1][t], nf[2], nf[3])
        v0 = project(nf[0][t], nf[1][t], fr)
        d0 = decide(v0, fr, nf[2], nf[3])
        w0 = {k: int(d0[k][0].sum()) for k in d0}
        lv = read_level(thermal, nf, fr, t)
        ends.append(dict(t=t, frozen=fr, wrong_noise_free=w0, level=lv, minF=min(lv['F']['SUM'], lv['F']['CARRY']),
                         waves=noise_free_waves(nf[0], nf[1], nf[2], nf[3], t)))
    best = max(range(5), key=lambda i: ends[i]['minF'])
    return ends, best
