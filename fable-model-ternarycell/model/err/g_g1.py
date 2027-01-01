# -*- coding: utf-8 -*-
"""g_g1.py: G1 of lane err's second sitting: the first sitting's packed ternary network (net\\ternary.npz, 4 blocks of width 256)
through the card engine g_engine.py, against the first sitting's processor engine (unitnet8.py) and its stored numbers.

usage: with_gpu.py err_g1 PY_VENV -B -X utf8 g_g1.py          -> card\\g1_test.json
Label: a small ternary network (one program)."""
import os
os.environ["OMP_NUM_THREADS"] = "2"; os.environ["MKL_NUM_THREADS"] = "2"; os.environ["OPENBLAS_NUM_THREADS"] = "2"
import json, time, math
import numpy as np
import torch
import g_common as GC
import g_engine as G
import unitnet8 as U8                                   # the first sitting's engine (processor), read-only use

t_start = time.time()
OUT = os.path.join(GC.CARD, "g1_test.json")
res = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
res.update(what=__doc__, label=GC.LABEL, caveat=GC.CAVEAT, libraries=GC.libs(), time_started=time.strftime("%Y-%m-%d %H:%M:%S"))


def save():
    res["time"] = time.strftime("%Y-%m-%d %H:%M:%S")
    json.dump(res, open(OUT + ".tmp", "w", encoding="utf-8"), indent=1, allow_nan=False); os.replace(OUT + ".tmp", OUT)


parts, pos, idx, tgt = GC.held()
fl = lambda z: z[:, GC.FROM:].reshape(-1, 256)
tg = tgt[:, GC.FROM:].reshape(-1)

# ------------------------------------------------------------------------------------------------ 1. the clean pass
t0 = time.time(); cpu = U8.Engine("ternary"); z_cpu = cpu.forward(idx); t_cpu = time.time() - t0
t0 = time.time(); card = G.Engine("ternary"); z_card = card.forward(idx); torch.cuda.synchronize(); t_card1 = time.time() - t0
t0 = time.time(); z_card2 = card.forward(idx); torch.cuda.synchronize(); t_card2 = time.time() - t0
zc = z_card.cpu()
c = G.compare(fl(z_cpu), fl(zc), tg)
ref = json.load(open(os.path.join(GC.HERE, "out", "reference8_ternary.json"), encoding="utf-8"))
lg = {p: [float(x) for x in zc[0, int(p), :8]] for p in ref["logits_window0"]}
dl = max(abs(a - b) for p in ref["logits_window0"] for a, b in zip(lg[p], ref["logits_window0"][p]))
tops = zc[0, GC.FROM:].argmax(-1).tolist()
# 8-bit values of the first matrix's input on both engines
x_cpu = cpu.norm("b0.n1", cpu.emb[idx.reshape(-1)]); q_cpu, _ = cpu.quant(x_cpu)
x_card = card.norm("b0.n1", card.emb[idx.reshape(-1).cuda()]); q_card, _ = card.quant(x_card)
res["clean_pass"] = dict(
    card_against_processor_engine=dict(kl_mean=float(c["kl"].mean()), kl_largest=float(c["kl"].max()), same_top=float(c["same"].mean()), loss_processor=float(c["loss0"].mean()), loss_card=float(c["loss1"].mean()),
                                       largest_logit_difference=float((fl(z_cpu) - fl(zc)).abs().max()), positions=int(len(tg))),
    stored_numbers=dict(loss_stored=ref["loss_scored_positions_nats_per_byte"], loss_card=float(c["loss1"].mean()), loss_difference=float(c["loss1"].mean()) - ref["loss_scored_positions_nats_per_byte"],
                        largest_difference_of_the_24_stored_logits=dl, top_bytes_window0_equal=int(sum(int(a == b) for a, b in zip(tops, ref["top_bytes_window0"]))), of=len(ref["top_bytes_window0"])),
    first_input_8bit_values_that_differ=dict(differ=int((q_cpu != q_card.cpu()).sum()), of=int(q_cpu.numel())),
    card_same_pass_twice_largest_difference=float((z_card - z_card2).abs().max()),
    seconds=dict(processor_pass=round(t_cpu, 2), card_first_pass_with_loading=round(t_card1, 2), card_second_pass=round(t_card2, 3)),
    number_format="float32 on both engines")
save(); print("clean pass", res["clean_pass"], flush=True)

# 64-bit pass on the card against the 64-bit pass on the processor (both g_engine): only the order of sums differs
e64c = G.Engine("ternary", device="cuda", dtype=torch.float64); e64p = G.Engine("ternary", device="cpu", dtype=torch.float64)
za, zb = e64c.forward(idx).cpu(), e64p.forward(idx)
c2 = G.compare(fl(zb), fl(za), tg)
res["clean_pass"]["card_64bit_against_processor_64bit"] = dict(kl_mean=float(c2["kl"].mean()), same_top=float(c2["same"].mean()), largest_logit_difference=float((fl(za) - fl(zb)).abs().max()))
c3 = G.compare(fl(z_cpu), fl(zb), tg)
res["clean_pass"]["processor_32bit_against_64bit"] = dict(kl_mean=float(c3["kl"].mean()), same_top=float(c3["same"].mean()), largest_logit_difference=float((fl(z_cpu) - fl(zb)).abs().max()))
del e64c, e64p
save(); print("64 bit", res["clean_pass"]["card_64bit_against_processor_64bit"], res["clean_pass"]["processor_32bit_against_64bit"], flush=True)

# ------------------------------------------------------------------------------------------------ 2. cases against the stored numbers
st1 = {}
for n in ("d1_ternary.jsonl", "d1_cases_ternary.jsonl"):
    for l in open(os.path.join(GC.HERE, "out", n), encoding="utf-8"):
        if l.strip():
            r = json.loads(l); st1[r["key"]] = r
cs = {c_["id"]: c_ for c_ in json.load(open(os.path.join(GC.HERE, "out", "cases8.json"), encoding="utf-8"))["cases"]}
e80 = G.Engine("ternary", form="q80")
z80 = e80.forward(idx)
h4, h2 = slice(0, None, 4), slice(0, None, 2)
zh4, zh2 = card.forward(idx[h4]), card.forward(idx[h2])


def fixed_make(cc):
    if cc["version"] == "A8":
        return lambda s: G.Analogue(cc["sigma_cell"], s, offsets=G.case_offsets(card, cc, s + 17))
    return lambda s: G.Fixed(G.case_offsets(card, cc, s + 17), cc["version"], cc["sigma_cell"], s)


tests = [("rate D16 p=1e-03", "main: wrong counts at a rate", card, idx, tgt, z_card, lambda s: G.Reads(G.rate_pmf(1e-3), "D16", s), True),
         ("analogue 20.0 dB", "main: dense noise at a ratio in dB", card, idx, tgt, z_card, lambda s: G.Analogue(GC.sigma_of_db(20), s), True),
         ("D16 0.85 ps arms 2.0 % unequal, no trim", "main: fixed errors per cell", card, idx[h4], tgt[h4], zh4, fixed_make(cs["D16 0.85 ps arms 2.0 % unequal, no trim"]), False),
         ("rate D16 p=1e-06", "extra: sparse wrong counts near the floor", card, idx, tgt, z_card, lambda s: G.Reads(G.rate_pmf(1e-6), "D16", s), False),
         ("rate D16 p=1e-01", "extra: the table way of drawing", card, idx, tgt, z_card, lambda s: G.Reads(G.rate_pmf(1e-1), "D16", s), True),
         ("rate A2 p=1e-03", "extra: two bits per slot", card, idx, tgt, z_card, lambda s: G.Reads(G.rate_pmf(1e-3), "A2", s), True),
         ("rate D1 p=1e-04", "extra: Q8_0 form, single cells", e80, idx, tgt, z80, lambda s: G.Reads(G.rate_pmf(1e-4), "D1", s), True),
         ("A8 0.85 ps arms 2.0 % unequal, no trim", "extra: fixed errors in A8", card, idx[h2], tgt[h2], zh2, fixed_make(cs["A8 0.85 ps arms 2.0 % unequal, no trim"]), False)]
res.setdefault("cases", {})
for key, role, eng, ii, tt, zz, mk, tap in tests:
    if key in res["cases"]:
        continue
    r = GC.run_case(eng, ii, tt, zz, mk, key, 20, tap=tap)
    s = st1[key]
    cmp = {}
    for q in ("kl", "same_top", "loss_added"):
        a, b = r[q], s[q]
        se = math.sqrt(a["sd"] ** 2 / r["draws"] + b["sd"] ** 2 / s["draws"])
        cmp[q] = dict(card=a["mean"], card_sd=a["sd"], first_sitting=b["mean"], first_sitting_sd=b["sd"], difference=a["mean"] - b["mean"], z=(a["mean"] - b["mean"]) / se if se > 0 else None,
                      within_one_sd_of_the_first_sitting=abs(a["mean"] - b["mean"]) <= b["sd"])
    cmp["wrong_reads"] = dict(card=r["wrong_reads"], first_sitting=s["wrong_reads"], reads_card=r["reads"], reads_first_sitting=s["reads"])
    ok = all(abs(cmp[q]["z"]) < 3 for q in ("kl", "same_top") if cmp[q]["z"] is not None) and r["reads"] == s["reads"]
    res["cases"][key] = dict(role=role, passed=bool(ok), compare=cmp, seconds_card=r["seconds"], seconds_first_sitting=s.get("seconds"), positions=r["positions"], draws=r["draws"])
    save(); print(key, "passed" if ok else "FAILED", {q: (round(cmp[q]["z"], 2) if cmp[q]["z"] is not None else None) for q in ("kl", "same_top", "loss_added")}, cmp["wrong_reads"], r["seconds"], "s", flush=True)
res["seconds_total"] = round(time.time() - t_start, 1)
save()
print("done", time.strftime("%H:%M:%S"), res["seconds_total"], "s")
