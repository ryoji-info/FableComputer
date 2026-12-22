# -*- coding: utf-8 -*-
"""Where does the larger margin with the density kept come from?  In that form the full level of a cell is lower than in the control, and the links between the cells
were not set again, so every gate gets weaker inputs.  This script runs the start of the noise-free half adder at depth 0.1407 three times in one batch: the control, the
density kept, and the density kept with every link stronger by the ratio of the two full levels (cell a in out/, control to density kept), so that every gate gets
inputs as strong as in the control.
usage: links.py first | second        needs PyTorch; a few minutes on the processor
       first    the whole half adder on 99 grid cells, first slot
       second   the four cells that the OR gate needs (a, b, T, OR) on 240 grid cells, up to t = 48; the largest speed of the whole stored
                run comes later, at t = 514, but is at most 0.0002 higher
The source end is that of forms.py; everything else is as in out/.
Result: links_first.json, links_second.json in the folder named by the environment variable SE_RESULTS; without it in ends/ beside this script."""
import json
import math
import os
import sys
import tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); PACK = os.path.dirname(HERE)
for k in ("SE_FORMS", "SE_STRESS"):                              # left over from another command they would change the forms here
    os.environ.pop(k, None)
os.environ["SE_ENDS"] = "as_out"                                 # ends.py is used only for its batches with a form for every row
os.environ["HA_DEVICE"] = "cpu"
J = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
if sys.argv[1:] not in (["first"], ["second"]):
    sys.exit(__doc__)
code = sys.argv[1]


def level(form):
    """mean size of the wave of cell a, a cell at full level, in the stored noise-free row"""
    if code == "first":
        r = [x for x in J(HERE, "out", "first", form, "ha1_x0.95_f0.json")["runs"] if x["noiseA"] == 0][0]; v = [math.hypot(a, b) for a, b in zip(r["Zre"][0], r["Zim"][0])]
    else:
        r = [x for x in J(HERE, "out", "second", form, "va_circ_A_n0_p0.1407.json")["rows"] if x["circ"].startswith("HA") and x["name"] == "a"][0]; v = [math.hypot(*s["zh"]) for s in r["slots"]]
    return sum(v) / len(v)


factor = level("both_end") / level("density")
runs = [("both_end", 1.0), ("density", 1.0), ("density", factor)]
for d in (HERE, os.path.join(PACK, "ha" if code == "first" else "va")):
    sys.path.insert(0, d)
import torch
import ends
torch.set_num_threads(1)
if code == "first":
    job = J(PACK, "ha", "jobs", "ha1_x0.95_f0.json"); r = [x for x in job["rows"] if x["noiseA"] == 0][0]; n = 1
    rows = [dict(r, name="%s, links x %.4f" % v, loss=[x - 20 * math.log10(v[1]) for x in r["loss"]], streams=[[s[0][:n]] + s[1:] for s in r["streams"]]) for v in runs]
    with tempfile.TemporaryDirectory() as tmp:
        json.dump(dict(job, nslots=n, rows=rows), open(os.path.join(tmp, "links.json"), "w"))
        os.environ.update(HA_JOBS=tmp, HA_OUT=os.path.join(tmp, "res")); sys.argv = ["ha_run.py", "links"]
        import ha_run
        ends.rows[:] = [f for f, _ in runs]; ends.first(ha_run.E, "rows")
        assert ha_run.run("links", 1e9) == 0
        d = J(tmp, "res", "links.json")
    names = ["a", "b", "T", "F", "AND", "OR", "F2", "XOR", "C1", "C2", "S1", "S2"]; assert d["C"] == len(names) and not any(x["dead"] for x in d["runs"])
    top = [(max(x["umax"]), names[x["umax"].index(max(x["umax"]))], math.hypot(x["Zre"][0][0], x["Zim"][0][0])) for x in d["runs"]]
    what = dict(grid="MC%d" % d["N"], length="first slot", cells=names)
else:
    import va_cell
    import va_h_core as VH
    cfg = J(PACK, "va", "cfg_va_A_n0_p0.1407.json"); S = 14.49 / VH.UT_PS; nc = 240
    ends.rows[:] = [f for f, _ in runs for _ in range(4)]; ends.second(VH, "rows")
    base = lambda p: dict(spec=va_cell.spec(pedge=10.0), J=0.0, tau=VH.TAU, p=p, follow=1.0, vis=(VH.NU0_353, VH.TEE_353))
    m = int(VH.PEngine([base(0.1)], "RM", nc, "cpu", torch.float64).m[0])      # time steps in half a carrier period: the unit of the links' delay
    C = [c for c in cfg["circuits"] if c["kind"] == "HA"][0]; keep = ["a", "b", "T", "OR"]; rows = []
    for k, (_, f) in enumerate(runs):
        for c in (x for q in keep for x in C["cells"] if x["name"] == q):
            r = dict(base(C["p"]), gate=dict(slot=S, duty=0.8, edge=4.0, off=c["level"] * S / 3))
            if "bits" in c:
                r["sig"] = dict(kind="bits", amp=c.get("a_in", cfg["a_in"]), ph=cfg["axis"], bits=c["bits"], gated=True)
            if "ins" in c:
                r["links"] = [(4 * k + keep.index(s), f * 10 ** (-loss / 20) / cfg["P0"], int(round(ph / 360 * 2 * m))) for s, loss, ph in c["ins"]]
            rows.append(r)
    u = VH.PEngine(rows, "RM", nc, "cpu", torch.float64, sample=0.04).run(48.0, graph=False)["umax"]
    top = [(max(u[4 * k:4 * k + 4]), keep[max(range(4), key=lambda i: u[4 * k + i])], None) for k in range(3)]
    what = dict(grid="RM%d" % nc, length="up to t = 48", cells=keep)
out = dict(code=code, job="ha1_x0.95_f0, row without noise" if code == "first" else "A_n0_p0.1407", full_level=dict(control=level("both_end"), density_kept=level("density")), **what,
           rows=[dict(source_end=f, links=x, umax=float(t[0]), cell=t[1], **({"level_of_a": t[2]} if t[2] else {})) for (f, x), t in zip(runs, top)])
O = os.environ.get("SE_RESULTS") or os.path.join(HERE, "ends"); os.makedirs(O, exist_ok=True)
json.dump(out, open(os.path.join(O, "links_%s.json" % code), "w"))
for x in out["rows"]:
    print("%s code, %-8s links x %.4f: largest speed %.4f (cell %s), margin %.2f %%" % (code, x["source_end"], x["links"], x["umax"], x["cell"], 100 * (1 - x["umax"] / 0.429)))
