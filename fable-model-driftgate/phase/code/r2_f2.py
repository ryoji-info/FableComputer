# F2 (round 2, one code): unequal arms, linear. T = top-gate clock -> y = h(L) - h_ref(L) at the carrier (p6core.Lin).
# usage: r2_f2.py G01,G04,...   For each point and each bit level: T of the nominal G1 cell, of a cell with every stretch
# x 1.01, of a cell with the source-side S stretch alone x 1.01, and of the nominal cell at 1.01 J. Then the source-side
# S-gate offset d that takes the phase error of the 1 % longer cell out (solved at bit 0 and at bit 1 separately; the trim
# applied is the one of bit 0, added to both levels), and what is left on the difference port for equal bits, before and
# after the trim, as a share of the SUM level |T(s1) - T(s0)|.
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P
import r2_mkcfg as MK
from scipy.optimize import brentq
OUT = os.path.join(HERE, "..", "r2", "runs", "f2.json")
JT = 0.119222
ST = (136.056, 85.290, 136.056)
VPS = 0.272518   # V per unit sigma, 5-nm gate, parallel plates (round 1 t_cells.json: 0.27252)
cells = dict(nom=P.make_cell("G1", d_top=5e-9, d_S=5e-9, d_back=5e-9, frac=P.FRAC0, st_fixed=ST),
             long=P.make_cell("G1L", d_top=5e-9, d_S=5e-9, d_back=5e-9, frac=P.FRAC0, st_fixed=tuple(1.01 * x for x in ST)),
             srcS=P.make_cell("G1S", d_top=5e-9, d_S=5e-9, d_back=5e-9, frac=P.FRAC0, st_fixed=(1.01 * ST[0], ST[1], ST[2])))


def T(cell, J, s, both):
    L = P.Lin(cell, J, s, s if both else 0.0, visc=True); L.steady()
    return L.resp(P.F0, kind="href", W=np.ones(L.g["n"]), W0v=1.0) - 1.0


zr = lambda z: [z.real, z.imag]
out = json.load(open(OUT)) if os.path.exists(OUT) else {}
for pn in sys.argv[1].split(","):
    i = [p[0] for p in MK.PTS].index(pn)
    n, f, gts, s0, s1, a = MK.PTS[i]
    both = gts == "both"; J = f * JT
    rec = dict(point=n, f=f, gates=gts, s0=s0, s1=s1, A_clk=a, levels={})
    Tn = {}; Tl = {}
    for lab, s in (("s0", s0), ("s1", s1)):
        tn = T(cells["nom"], J, s, both); tl = T(cells["long"], J, s, both); ts = T(cells["srcS"], J, s, both)
        tj = T(cells["nom"], 1.01 * J, s, both)
        Tn[lab] = tn; Tl[lab] = tl
        d = {}
        for k, z in (("long", tl), ("srcS", ts), ("J1.01", tj)):
            d[k] = dict(dB=20 * math.log10(abs(z) / abs(tn)), ddeg=math.degrees(np.angle(z / tn)))
        rec["levels"][lab] = dict(s=s, T_nom=zr(tn), G_nom=abs(tn), ph_nom=math.degrees(np.angle(tn)), **d)
        P.log(n, lab, d)
    # trim: offset d on the source-side gate of the long cell so that its phase at level s0 (resp. s1) equals the nominal
    def perr(dd, s, lab):
        return math.degrees(np.angle(T(cells["long"], J, s + dd, both) / Tn[lab]))
    trims = {}
    for lab, s in (("s0", s0), ("s1", s1)):
        try:
            dd = brentq(lambda x: perr(x, s, lab), -0.12, 0.12, xtol=1e-6)
        except Exception as ex:
            dd = None
        trims[lab] = dd
    rec["trim_s0"] = trims["s0"]; rec["trim_s1"] = trims["s1"]
    rec["trim_mV_s0"] = None if trims["s0"] is None else 1000 * VPS * trims["s0"]
    rec["trim_mV_s1"] = None if trims["s1"] is None else 1000 * VPS * trims["s1"]
    sumlev = abs(Tn["s1"] - Tn["s0"])
    left = {}
    if trims["s0"] is not None:
        dd = trims["s0"]
        Tt = {lab: T(cells["long"], J, s + dd, both) for lab, s in (("s0", s0), ("s1", s1))}
        for lab in ("s0", "s1"):
            left[lab] = dict(before=abs(Tl[lab] - Tn[lab]) / sumlev, after=abs(Tt[lab] - Tn[lab]) / sumlev,
                             after_dB=20 * math.log10(abs(Tt[lab]) / abs(Tn[lab])))
    rec["sum_level_perA"] = sumlev; rec["left_equal_bits"] = left
    out[n] = rec
    P.log(n, "trim", trims, "left", left)
    P.save_json(OUT, out)
P.log("DONE")
