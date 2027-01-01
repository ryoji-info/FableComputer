# -*- coding: utf-8 -*-
"""g_g4.py: G4 of lane err's second sitting: the small network (first sitting, 4 blocks of width 256) against the two larger ones
(6 x 384 and 8 x 512, trained on the card), every main number side by side with its spread.
usage: PY_VENV -B -X utf8 g_g4.py      -> card\\g4_table.md, card\\g4_table.json    (processor; reads stores only)
Sources: result_err.json (first sitting; processor), card\\eval_<net>.jsonl, card\\single_<net>.json, card\\layers_<net>.json,
card\\<tag>_train.json, card\\net\\<tag>_pack.json (this sitting; card).  Spreads: standard deviation over the draws (20 unless named);
the standard error of a mean is that over the root of the draws.
Label: a small ternary network (one program); three small networks trained on the series' own papers, not the 27-billion-parameter
model of the request; nothing here is extrapolated to it."""
import os, json, time, math

HERE = os.path.dirname(os.path.abspath(__file__)); CARD = os.path.join(HERE, "card")
R1 = json.load(open(os.path.join(HERE, "result_err.json"), encoding="utf-8"))


def jl(p):
    d = {}
    if os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            if l.strip():
                r = json.loads(l); d[r["key"]] = r
    return d


def js(p):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


small = {}
for part in ("rates", "analogue", "pass_lines", "where", "cases"):
    for r in R1["D1"][part]:
        small[r["key"]] = r
small["base"] = R1["network"]["base"]
for r in R1["D2"]["last"] + R1["D2"]["unit_as_it_is"] + R1["D2"]["inside"]:
    small[r["key"]] = r
small["unit head noise"] = R1["D2"]["unit_head_noise"]
NETS = [("4 x 256 (first sitting)", "ternary", small, R1["D1"]["single_read"], R1["D1"]["layers"])]
for tag in ("t6x384", "t8x512"):
    NETS.append(("%s x %s (card)" % (tag[1], tag[3:]), tag, jl(os.path.join(CARD, "eval_%s.jsonl" % tag)), js(os.path.join(CARD, "single_%s.json" % tag)), js(os.path.join(CARD, "layers_%s.json" % tag))))
card_small = jl(os.path.join(CARD, "eval_ternary.jsonl"))         # the small network's base again on the card (loss on all held-out windows)


def f(x, n=3):
    if x is None:
        return "-"
    if isinstance(x, int) and not isinstance(x, bool):
        return "{:,}".format(x)
    if x == 0:
        return "0"
    a = abs(x)
    return ("%.*e" % (n - 1, x)) if (a < 1e-3 or a >= 1e5) else ("%.*g" % (n, x))


def klcell(r):
    if not r or "kl" not in r:
        return "-"
    return "%s +- %s" % (f(r["kl"]["mean"]), f(r["kl"]["sd"], 1))


def topcell(r):
    if not r or "same_top" not in r:
        return "-"
    return "%.2f +- %.2f %%" % (100 * (1 - r["same_top"]["mean"]), 100 * r["same_top"]["sd"])


rows = []


def row(group, what, cells, src):
    rows.append(dict(group=group, what=what, cells=cells, source=src))


# ---------------------------------------------------------------------------------------------------- the networks
info = []
for nm, tag, st, sg, ly in NETS:
    if tag == "ternary":
        n = R1["network"]["networks"]["ternary"]
        info.append(dict(net=nm, parameters=2754816, ternary_weights=2686976, zero_share=0.3257, steps="3,300 (last state)", minutes="62.9 (processor, 3 threads)", packed_bytes=n["bytes"]))
    else:
        tr = js(os.path.join(CARD, "%s_train.json" % tag)) or {}; pk = js(os.path.join(CARD, "net", "%s_pack.json" % tag)) or {}
        b = tr.get("best") or {}
        info.append(dict(net=nm, parameters=pk.get("parameters"), ternary_weights=pk.get("ternary_weights"), zero_share=pk.get("zero_share"), steps="%s of %s (best selection loss %s)" % (b.get("step"), tr.get("steps_done"), f(b.get("loss"), 4)),
                         minutes="%.1f (card)" % tr["minutes_on_the_card"] if tr.get("minutes_on_the_card") else "-", packed_bytes=pk.get("bytes")))
row("network", "parameters; ternary weights (share of zeros)", ["%s; %s (%s)" % (f(i["parameters"], 4), f(i["ternary_weights"], 4), f(i["zero_share"], 3)) for i in info], "net\\README.md; card\\net\\<tag>_pack.json")
row("network", "training steps kept (of the run); minutes", ["%s; %s" % (i["steps"], i["minutes"]) for i in info], "out\\ternary.log; card\\<tag>_train.json")
row("network", "packed file, bytes", [f(i["packed_bytes"], 6) for i in info], "net\\ternary.npz; card\\net\\<tag>.npz")
cl = []
for nm, tag, st, sg, ly in NETS:
    b = st.get("base") or {}
    cl.append(b)
row("clean", "loss on the 2,048 scored positions, nats per byte", [f(b.get("loss on the scored positions, nats per byte"), 4) if b.get("loss on the scored positions, nats per byte") else (f(1.9687, 5) if i == 0 else "-") for i, b in enumerate(cl)], "out\\reference8_ternary.json; eval base")
allh = [(card_small.get("base") or {}).get("loss on all held-out windows")] + [b.get("loss on all held-out windows") for b in cl[1:]]
row("clean", "loss on all held-out windows (all positions), nats per byte", [f(a["loss_all_positions"], 4) + " (%d positions)" % a["positions"] if a else "-" for a in allh], "eval base (card)")
row("clean", "top byte right (2,048 positions)", [("%.1f %%" % (100 * b["top byte right"])) if b.get("top byte right") else ("57.3 %" if i == 0 else "-") for i, b in enumerate(cl)], "out\\temperature8.json; eval base")
row("clean", "8-bit blocks against none: KL; same top byte", ["%s; %.2f %%" % (f(b["8-bit blocks (odd form) against no 8-bit blocks"]["kl"]), 100 * b["8-bit blocks (odd form) against no 8-bit blocks"]["same_top"]) if b.get("8-bit blocks (odd form) against no 8-bit blocks") else "-" for b in cl], "eval base")
row("clean", "8-bit blocks' own signal to error, all matrices (power mean), dB", [f(b.get("signal to error of the 8-bit blocks, dB, odd form, all matrices (power mean)"), 3) for b in cl], "eval base")
row("clean", "loss-optimal temperature; loss there", ["%s; %s" % (f(b["temperature"]["loss_optimal_T"], 3), f(b["temperature"]["loss_at_optimal_T"], 4)) if b.get("temperature") else ("1.52; 1.778" if i == 0 else "-") for i, b in enumerate(cl)], "out\\temperature8.json; eval base")
# ---------------------------------------------------------------------------------------------------- D1
for p in ("1e-09", "1e-08", "1e-07", "1e-06", "1e-05", "1e-04", "1e-03", "1e-02", "1e-01"):
    k = "rate D16 p=%s" % p
    row("D1 wrong counts (rows of 16, parity)", "p = %s: KL; top byte changed" % p, ["%s; %s" % (klcell(st.get(k)), topcell(st.get(k))) for _, _, st, _, _ in NETS], k)
for db in ("50.0", "42.5", "35.0", "30.0", "25.0", "20.0", "15.0", "10.0", "5.0"):
    k = "analogue %s dB" % db
    row("D1 dense noise (A8)", "%s dB (nominal scale of lane arch): KL; top byte changed; the network's own signal to error, dB" % db,
        ["%s; %s; %s" % (klcell(st.get(k)), topcell(st.get(k)), f((st.get(k) or {}).get("signal_to_error_dB_all"), 3)) for _, _, st, _, _ in NETS], k)
for v in ("D1", "D8", "D16", "D32", "A2"):
    k = "pass line %s" % v
    row("D1 pass lines (lane arch)", "%s: KL; top byte changed" % v, ["%s; %s" % (klcell(st.get(k)), topcell(st.get(k))) for _, _, st, _, _ in NETS], k)
row("D1 one wrong read (D16)", "mean total KL of one wrong read +- standard error; share that changes a later top byte",
    ["%s +- %s; %.1f %%" % (f(sg["any_read"]["mean_total_kl"]), f(sg["any_read"]["standard_error"], 2), 100 * sg["any_read"]["share_that_changes_a_top_token"]) if sg else "-" for _, _, _, sg, _ in NETS], "single_read")
row("D1 one wrong read (D16)", "share of its total KL from the first block (by samples)",
    ["%.0f %%" % (100 * sg["by_block"]["0"]["mean_total_kl"] * sg["by_block"]["0"]["samples"] / sum(v["mean_total_kl"] * v["samples"] for v in sg["by_block"].values())) if sg else "-" for _, _, _, sg, _ in NETS], "single_read.by_block")
cells = []
for _, _, st, sg, _ in NETS:
    if not sg:
        cells.append("-"); continue
    pr = sg["prediction"]["kl_per_position_over_p"]
    a, b = st.get("rate D16 p=1e-06"), st.get("rate D16 p=1e-03")
    cells.append("predicted %s p; measured / predicted at 1e-6: %s, at 1e-3: %s" % (f(pr, 4), f(a["kl"]["mean"] / (pr * 1e-6), 2) if a else "-", f(b["kl"]["mean"] / (pr * 1e-3), 2) if b else "-"))
row("D1 one wrong read (D16)", "KL per position if single wrong reads added up, against the sweep", cells, "single_read.prediction; rates")
for en in ("D16 p=1e-3", "analogue 25 dB", "analogue 15 dB"):
    cells = []
    for _, _, _, _, ly in NETS:
        if not ly:
            cells.append("-"); continue
        r0 = [x for x in ly["rows"] if x["errors"] == en and x["put_into"] == "block 0"]
        sr = ly["sum_rule"].get(en)
        if not r0 or not sr:
            cells.append("-"); continue
        e = r0[0]["error_over_signal_after_block"]
        cells.append("%s -> %s (x%s); head %s; KL single blocks / all %s" % (f(e[0], 2), f(e[-1], 2), f(e[-1] / e[0], 2), f(r0[0]["logits"] / r0[0]["after_the_last_norm"], 2), f(sr["kl_sum_of_single_blocks"] / sr["kl_all_blocks"], 3)))
    row("D3 (c) damping (layers)", "%s put into block 0: error over signal after block 0 -> after the last block (factor); logits over last norm; sum rule" % en, cells, "layers")
for en, k0 in (("D16 p=1e-03", "where D16 p=1e-03"), ("analogue 25 dB", "where analogue 25 dB")):
    cells = []
    for (_, tag, st, _, _), L in zip(NETS, (4, 6, 8)):
        a, b, dn = st.get("%s block 0" % k0), st.get("%s block %d" % (k0, L - 1)), st.get("%s all down" % k0)
        cells.append("first %s; last %s; all down %s" % (klcell(a), klcell(b), klcell(dn)))
    row("D1 where", "%s in one place only: first block; last block; all down matrices (KL)" % en, cells, "where")
# ---------------------------------------------------------------------------------------------------- D2
for T, fil in ((1.0, "no filter"), (1.0, "top-k 20, top-p 0.95"), (0.5, "no filter")):
    k = "last T=%.2f %s" % (T, fil)
    row("D2 (a) last read noisy", "T = %.1f, %s: equal noise size (logits); KL from sampling; unit's own noise (steps per cell); KL" % (T, fil),
        ["%s; %s; %s; %s" % (f(st[k]["equal_noise"]["sigma"], 3), f(st[k]["equal_noise"]["kl_ref_to_got"], 3), f(st[k]["unit_noise"]["sigma_cell"], 3), f(st[k]["unit_noise"]["kl_ref_to_got"], 3)) if st.get(k) else "-" for _, _, st, _, _ in NETS], k)
for ps in (0.85, 0.4):
    for nm in ("hot arms", "hot arms, kinetic noise (physics P2)"):
        k = "unit as it is: %.2f ps, %s, reads averaged 1, clock size 1.00" % (ps, nm)
        row("D2 (a) last read noisy", "the unit as it is, %.2f ps, %s: temperature it stands for; clean top byte kept" % (ps, nm), ["%s; %.1f %%" % (f(st[k]["best_T"], 3), 100 * st[k]["argmax_kept"]) if st.get(k) else "-" for _, _, st, _, _ in NETS], k)
for nm in ("analogue 20 dB", "analogue 10 dB", "rate D16 p=1e-03"):
    k = "inside " + nm
    row("D2 (b) noise inside", "%s, 64 passes: best T of the mean output; share of its KL that T removes; a T for every position leaves" % nm,
        ["%s; %.0f %%; %.0f %%" % (f(st[k]["mean_distribution"]["best_T"], 4), 100 * (1 - st[k]["mean_distribution"]["kl_at_best_T"] / st[k]["mean_distribution"]["kl_at_T_1"]), 100 * st[k]["mean_distribution"]["kl_at_best_T_of_every_position"] / st[k]["mean_distribution"]["kl_at_T_1"]) if st.get(k) else "-" for _, _, st, _, _ in NETS], k)
# ---------------------------------------------------------------------------------------------------- floor and dead cells (added 18:54)
cells = []
for _, tag, st, _, _ in NETS:
    r = (card_small if tag == "ternary" else st).get("float64 against float32")
    cells.append(("%s; same top %.2f %%" % (f(r["kl"]), 100 * r["same_top"])) if r else ("7.0e-5 (numpy, first sitting, out\\t_round8_ternary.json)" if tag == "ternary" else "-"))
row("clean", "the same pass in 64-bit against 32-bit floats: KL", cells, "eval floor64; first sitting t_round8")
for kind in ("dead", "stuck"):
    for sh in ("1e-05", "1e-04", "1e-03", "1e-02"):
        k = "%s cells share=%s" % (kind, sh)
        row("B1 dead and stuck cells", "%s cells, share %s: KL; top byte changed" % (kind, sh), ["%s; %s" % (klcell((card_small if tag == "ternary" else st).get(k)), topcell((card_small if tag == "ternary" else st).get(k))) for _, tag, st, _, _ in NETS], k + " (small network: this sitting, processor)")
# ---------------------------------------------------------------------------------------------------- cases
CASES = ["A8 0.85 ps code first, set A8-85, K = 16", "A8 0.40 ps code second, set A8-40, K = 16", "A8 0.85 ps hot arms", "A8 0.85 ps hot arms, kinetic noise", "A8 0.40 ps hot arms, kinetic noise",
         "A2 0.40 ps hot arms", "A2 0.40 ps hot arms, kinetic noise, read of one period", "D16-SG-plain 0.40 ps hot arms, kinetic noise, read of one period", "D16 0.40 ps hot arms, kinetic noise, read of one period",
         "D16 0.85 ps arms 2.0 % unequal, no trim", "D16 0.40 ps arms 2.0 % unequal, no trim", "D16 0.85 ps code first, set U", "D16 0.40 ps code second, set U", "D16 0.85 ps budget middle, no trim",
         "D2 0.85 ps published parts, one slot per read, 0.5 fF", "D1 0.85 ps published parts, one slot per read, 0.5 fF", "D1-SG 0.40 ps physics reader A, 1 slot per read",
         "D16 0.85 ps physics reader A, 10 slots per read", "D16 strip as a line, head 200 x 100 nm, one tap in the middle"]
g1b = jl(os.path.join(CARD, "g1b_cases.jsonl"))
for c in CASES:
    cells = []
    for _, tag, st, _, _ in NETS:
        r = st.get(c) if tag == "ternary" else st.get("case " + c)
        if tag == "ternary" and (r is None or "kl" not in r):
            r = g1b.get(c + " | files of 17:00") or g1b.get(c) or r
        cells.append("%s; %s" % (klcell(r), topcell(r)) if r and "kl" in r else ("placed: " + r["not_run"][:40] if r and "not_run" in r else "-"))
    row("cases", c + ": KL; top byte changed", cells, "cases (first sitting's list as it stands at 17:00, card\\g_cases2.json)")
head = "| group | measure | " + " | ".join(nm for nm, _, _, _, _ in NETS) + " |"
md = ["# G4. The small network against the two larger ones", "",
      "Made by g_g4.py at %s. **Label: a small ternary network (one program) - three small networks trained on the series' own papers, not the 27-billion-parameter model of the request; nothing here is extrapolated to it.** Spread: +- the standard deviation over the draws (20, or 64 in D2 (b)); the standard error of a mean is that over the root of the draws. KL per byte. The first column is the first sitting's network and numbers (processor), the other two this sitting's (card); G1 showed that the card's engine gives the first sitting's numbers within their spread." % time.strftime("%Y-%m-%d %H:%M:%S"), "", head, "|---|---|" + "---|" * len(NETS)]
for r in rows:
    md.append("| %s | %s | %s |" % (r["group"], r["what"], " | ".join(r["cells"])))
open(os.path.join(CARD, "g4_table.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
json.dump(dict(what=__doc__, time=time.strftime("%Y-%m-%d %H:%M:%S"), networks=[n[0] for n in NETS], rows=rows), open(os.path.join(CARD, "g4_table.json"), "w", encoding="utf-8"), indent=1)
print(len(rows), "rows")
