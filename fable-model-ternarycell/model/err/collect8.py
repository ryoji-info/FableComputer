# -*- coding: utf-8 -*-
"""collect8.py: gathers the results of lane err into result_err.json and writes the tables of the report (out\\tables8.md).
usage: collect8.py [network]      (default: ternary)"""
import os, sys, json, time, re, hashlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(HERE, "out")
net = sys.argv[1] if len(sys.argv) > 1 else "ternary"
LABEL = "a small ternary network (one program; lane check rebuilds its forward pass with a second)"
CAVEAT = ("This is a small network (4 blocks of width 256, 2.75 million parameters) trained on the series' own papers on this computer, not the "
          "27-billion-parameter language model of the request; what holds for it need not hold for 27 billion parameters, and the whitepaper "
          "remarks (p. 4) that agentic coding is hurt most by compression because one bad action can derail a long episode.")


def jl(name):
    p = os.path.join(O, name)
    d = {}
    if os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            if l.strip():
                r = json.loads(l); d[r["key"]] = r
    return d


def js(name):
    p = os.path.join(O, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None


def f(x, n=3):
    if x is None:
        return "-"
    if isinstance(x, str):
        return x
    if x == 0:
        return "0"
    a = abs(x)
    return ("%.*e" % (n - 1, x)) if (a < 1e-3 or a >= 1e5) else ("%.*g" % (n, x))


def pm(s, n=2):
    return "%s +- %s" % (f(s["mean"], n), f(s["sd"], 1)) if isinstance(s, dict) else f(s)


def pc(s):
    return "%.2f +- %.2f %%" % (100 * (1 - s["mean"]), 100 * s["sd"]) if isinstance(s, dict) else "-"


md = []
R = dict(lane="err", made_by="lane err, collect8.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), label=LABEL, caveat=CAVEAT, device="processor (PY_SYS, PyTorch 2.6.0+cpu, 3 threads); the graphics card was blocked (WinError 4551)")
import torch
R.update(python=sys.version.split()[0], torch=torch.__version__, numpy=np.__version__)

# ---------------------------------------------------------------------------------------------- the network
def logtail(tag):
    p = os.path.join(O, tag + ".log")
    if not os.path.exists(p):
        return None
    L = [l for l in open(p, encoding="utf-8") if " step " in l and "held-out" in l]
    last = L[-1] if L else ""
    m = re.search(r"step\s+(\d+).*train ([\d.]+)\s+held-out ([\d.]+)\s+([\d.]+) min", last)
    e = [l for l in open(p, encoding="utf-8") if " end " in l]
    return dict(steps=int(m.group(1)), train_loss_last_look=float(m.group(2)), held_out_loss_4_windows_per_part=float(m.group(3)), minutes=float(m.group(4)), finished=bool(e), log="out\\%s.log" % tag) if m else None


nw = {}
for tag in (net, "full"):
    p = os.path.join(HERE, "net", tag + ".npz")
    if os.path.exists(p):
        z = np.load(p); c = json.loads(str(z["cfg"]))
        nw[tag] = dict(file="net\\%s.npz" % tag, bytes=os.path.getsize(p), sha256=sha(p), cfg=c, training=logtail(c.get("tag", tag)))
t_eng = js("t_engine8_%s.json" % net)
R["network"] = dict(networks=nw, positions="net\\positions8.json", positions_sha256=sha(os.path.join(HERE, "net", "positions8.json")), description="net\\README.md", tests=t_eng["tests"] if t_eng else None)
d1 = jl("d1_%s.jsonl" % net)
if "base" in d1:
    R["network"]["base"] = d1["base"]
R["network"]["reference_numbers"] = js("reference8_%s.json" % net)

# ---------------------------------------------------------------------------------------------- D1
yard = dict(whitepaper=dict(kl_stock_llama_cpp_vs_runtime=3.6e-4, same_top_stock_llama_cpp=0.993, kl_mlx_per_chunk=[4e-6, 3e-5], kl_mtp_on_off=5.2e-5, kl_other_summing_order=1.2e-4, source="whitepaper, p. 6 (published work)", range_named_in_the_plan=[5e-5, 4e-4]),
            part_III=dict(pass_line_dB=42.5, source="Part III, Section 5.1 (external): error power of the reads equal to that of the 8-bit blocks"))
R["yardsticks"] = yard
rows = lambda pre: [dict(v, key=k) for k, v in d1.items() if k.startswith(pre)]
R["D1"] = dict(rates=rows("rate "), pass_lines=rows("pass line "), analogue=rows("analogue "), where=rows("where "),
               cases=list({k: v for n_ in sorted(os.listdir(O)) if n_.startswith("d1_cases_%s" % net) and n_.endswith(".jsonl") for k, v in jl(n_).items()}.values()), single_read=js("d1_single_%s.json" % net), layers=js("d3_layers_%s.json" % net),
               greedy=list(jl("d1_greedy_%s.jsonl" % net).values()))
md.append("## Tables made by collect8.py (%s)\n" % R["time"])
if "base" in d1:
    b = d1["base"]
    md.append("**Base.** 8-bit blocks (odd form) against no 8-bit blocks: KL %s, same top byte at %.2f %%; Q8_0 form: KL %s, %.2f %%; loss %.4f nats per byte (with blocks). Entropy of the output %.3f nats; mean largest probability %.3f.\n" % (
        f(b["8-bit blocks (odd form) against no 8-bit blocks"]["kl"]), 100 * b["8-bit blocks (odd form) against no 8-bit blocks"]["same_top"], f(b["8-bit blocks (Q8_0 form) against no 8-bit blocks"]["kl"]), 100 * b["8-bit blocks (Q8_0 form) against no 8-bit blocks"]["same_top"],
        b["8-bit blocks (odd form) against no 8-bit blocks"]["loss_b"], b["entropy of the output, nats"], b["mean largest probability"]))
md.append("**Table D1-a. Wrong reads at a rate p** (one valid spacing up or down; 2,048 positions, 20 draws; mean +- standard deviation over the draws)\n")
md.append("| version | p | wrong reads counted (of reads) | KL | top byte changed | loss added, nats per byte | signal to error of the sums, dB |\n|---|---|---|---|---|---|---|")
for r in sorted(R["D1"]["rates"] + R["D1"]["pass_lines"], key=lambda r: (r["version"], r["p"])):
    md.append("| %s%s | %s | %d of %s | %s | %s | %s | %s |" % (r["version"], " (pass line)" if r["key"].startswith("pass") else "", f(r["p"]), r["wrong_reads"], f(float(r["reads"])), pm(r["kl"]), pc(r["same_top"]), pm(r["loss_added"]), f(r.get("signal_to_error_dB_all"))))
# equal error power: a rate p of version v stands for lane arch's ratio 42.5 - 10 log10(p / pass_rate(v)); the dense noise of that ratio
# is read off the A8 sweep (straight line in log KL against dB between the two nearest points)
EM = json.load(open(os.path.join(HERE, "..", "arch", "error_model.json"), encoding="utf-8"))
an = sorted(R["D1"]["analogue"], key=lambda r: r["nominal_dB"])
def a8_at(db, what):
    xs = [r["nominal_dB"] for r in an]; ys = [np.log(r[what]["mean"]) if what == "kl" else (1 - r[what]["mean"]) for r in an]
    if not xs or db < xs[0] or db > xs[-1]:
        return None
    v = float(np.interp(db, xs, ys))
    return float(np.exp(v)) if what == "kl" else v
eq = []
for r in sorted(R["D1"]["rates"] + R["D1"]["pass_lines"], key=lambda r: (r["version"], r["p"])):
    db = 42.5 - 10 * np.log10(r["p"] / EM["versions"][r["version"]]["pass_rate"])
    eq.append(dict(version=r["version"], p=r["p"], equal_power_dB=float(db), kl_counts=r["kl"]["mean"], kl_counts_sd=r["kl"]["sd"], kl_dense_noise_at_equal_power=a8_at(db, "kl"),
                   top_changed_counts=1 - r["same_top"]["mean"], top_changed_dense_noise=a8_at(db, "same_top"), signal_to_error_dB_counts=r.get("signal_to_error_dB_all")))
R["D1"]["equal_power"] = dict(rule="lane arch's yardstick: dB = 42.5 - 10 log10(p / pass_rate); dense noise (A8) read off its sweep by straight lines in log KL", rows=eq)
md.append("\n**Table D1-a2. Sparse large errors against dense small ones of equal power** (A8 values interpolated in its sweep)\n")
md.append("| version | p | ratio of equal power, dB | KL, wrong counts | KL, dense noise | top byte changed, counts | dense noise |\n|---|---|---|---|---|---|---|")
for e in eq:
    if e["kl_dense_noise_at_equal_power"] is not None:
        md.append("| %s | %s | %.1f | %s | %s | %.2f %% | %.2f %% |" % (e["version"], f(e["p"]), e["equal_power_dB"], f(e["kl_counts"]), f(e["kl_dense_noise_at_equal_power"]), 100 * e["top_changed_counts"], 100 * e["top_changed_dense_noise"]))
md.append("\n**Table D1-b. Unrounded reads (A8): normal noise given as lane arch's ratio in dB** (42.5 dB = Part III's pass line)\n")
md.append("| ratio, dB | sigma_cell, steps | KL | top byte changed | loss added | signal to error measured, dB |\n|---|---|---|---|---|---|")
for r in sorted(R["D1"]["analogue"], key=lambda r: -r["nominal_dB"]):
    md.append("| %s | %s | %s | %s | %s | %s |" % (f(r["nominal_dB"]), f(r["sigma_cell"]), pm(r["kl"]), pc(r["same_top"]), pm(r["loss_added"]), f(r.get("signal_to_error_dB_all"))))
if R["D1"]["cases"]:
    md.append("\n**Table D1-c. The cases** (source and label in result_err.json, D1.cases)\n")
    md.append("| case | kind | size of the error | wrong reads counted | KL | top byte changed | loss added |\n|---|---|---|---|---|---|---|")
    for r in R["D1"]["cases"]:
        size = ("sigma of a read %s steps, rate %s (normal estimate)" % (f(r["sigma_row"]), f(r["rate_normal_estimate"]))) if r["kind"] == "reads" else ("sigma_cell %s, %s dB" % (f(r["sigma_cell"]), f(r["nominal_dB"]))) if r["kind"] == "analogue" else r["what"]
        if "not_run" in r:
            extra = (", D16 at %s by equal power" % f(r["d16_equivalent_rate"])) if r.get("d16_equivalent_rate") else (", %s wrong reads expected in 20 passes" % f(r.get("expected_wrong_reads")) if r.get("expected_wrong_reads") is not None else "")
            md.append("| %s | %s | %s | not run: %s%s | - | - | - |" % (r["id"], r["kind"], size, r["not_run"].split(":")[0], extra))
        else:
            md.append("| %s | %s | %s | %s | %s | %s | %s |" % (r["id"], r["kind"], size, ("%d of %s" % (r["wrong_reads"], f(float(r["reads"])))) if r.get("reads") else "-", pm(r["kl"]), pc(r["same_top"]), pm(r["loss_added"])))
if R["D1"]["single_read"]:
    s = R["D1"]["single_read"]
    md.append("\n**Table D1-d. One wrong read of D16** (two counts in one slot; total KL over the rest of the window)\n")
    md.append("| place | mean total KL | median | 99th percentile | share that changes a top byte |\n|---|---|---|---|---|")
    for k, v in s["by_slot"].items():
        md.append("| %s | %s +- %s | %s | %s | %.3f |" % (k, f(v["mean_total_kl"]), f(v["standard_error"], 1), f(v["median"]), f(v["quantile_99"]), v["share_that_changes_a_top_token"]))
    md.append("| any | %s +- %s | %s | %s | %.3f |" % (f(s["any_read"]["mean_total_kl"]), f(s["any_read"]["standard_error"], 1), f(s["any_read"]["median"]), f(s["any_read"]["quantile_99"]), s["any_read"]["share_that_changes_a_top_token"]))
    md.append("\nBy matrix: " + "; ".join("%s %s" % (k, f(v["mean_total_kl"])) for k, v in s["by_matrix"].items()) + ". By block: " + "; ".join("%s %s" % (k, f(v["mean_total_kl"])) for k, v in s["by_block"].items()) + ".")
if R["D1"]["layers"]:
    L = R["D1"]["layers"]
    md.append("\n**Table D1-e. Error over signal of the residual stream after each block** (20 draws)\n")
    md.append("| errors | put into | after block 0 | 1 | 2 | 3 | after the last norm | logits | KL |\n|---|---|---|---|---|---|---|---|---|")
    for r in L["rows"]:
        a = r["error_over_signal_after_block"]
        md.append("| %s | %s | %s | %s |" % (r["errors"], r["put_into"], " | ".join(f(x) for x in a), " | ".join((f(r["after_the_last_norm"]), f(r["logits"]), pm(r["kl"])))))
gr = R["D1"]["greedy"]
if gr:
    md.append("\n**Table D1-f. Greedy runs of 512 bytes from 8 held-out prompts (one per Part), 20 runs each**, each compared with the clean run of the same batch (errors in every read, also of the prompt)\n")
    md.append("| run | runs that leave the clean run within 512 bytes | median first difference | chance to leave per byte | runs in a loop | distinct 8-grams | log-probability per byte, clean network | the same, full-precision network |\n|---|---|---|---|---|---|---|---|")
    for r in gr:
        a = r.get("against_clean") or {}
        t = r.get("text", {})
        md.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (r["key"], f(a.get("left_within_512")), f(a.get("median_first_difference")), f(a.get("chance_to_leave_per_token")), f(t.get("share_in_a_loop")), f(t.get("distinct_8_grams")), f(r.get("log_probability_clean_network")), f(r.get("log_probability_full_precision_reference"))))

# ---------------------------------------------------------------------------------------------- D2
d2 = jl("d2_%s.jsonl" % net)
R["D2"] = dict(check_of_the_integral=d2.get("check of the integral"), unit_head_noise=d2.get("unit head noise"), last=[v for k, v in d2.items() if k.startswith("last ")],
               unit_as_it_is=[dict(v, key=k) for k, v in d2.items() if k.startswith("unit as it is")], inside=[dict(v, key=k) for k, v in d2.items() if k.startswith("inside ")],
               seeds={k: ({(a if a != "share_left_within_768" else "share_left_within_512"): b for a, b in v.items()}) for k, v in jl("d1_greedy_%s.jsonl" % net).items() if k.startswith("seed") or k.startswith("noise again")})
if R["D2"]["last"]:
    md.append("\n**Table D2-a. Only the last read noisy, largest output taken, against sampling at temperature T** (2,048 positions; exact integrals)\n")
    md.append("| T | filter | equal normal noise: sigma | KL(sampler, noisy) | total variation | unit's noise (A8): sigma_cell | dB | KL | total variation |\n|---|---|---|---|---|---|---|---|---|")
    for r in R["D2"]["last"]:
        e, u = r["equal_noise"], r["unit_noise"]
        md.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (f(r["T"]), r["filter"], f(e["sigma"]), f(e["kl_ref_to_got"]), f(e["tv"]), f(u["sigma_cell"]), f(u["nominal_dB"]), f(u["kl_ref_to_got"]), f(u["tv"])))
if R["D2"]["unit_as_it_is"]:
    md.append("\n**Table D2-b. The unit's own noise in the last read, as it is: which temperature it stands for**\n")
    md.append("| case | sigma_cell | best T | KL at best T | total variation | share of the clean top byte |\n|---|---|---|---|---|---|")
    for r in R["D2"]["unit_as_it_is"]:
        md.append("| %s | %s | %s | %s | %s | %s |" % (r["key"].replace("unit as it is: ", ""), f(r["sigma_cell"]), f(r["best_T"]), f(r["kl_ref_to_got"]), f(r["tv"]), f(r["argmax_kept"])))
if R["D2"]["inside"]:
    md.append("\n**Table D2-c. Noise inside the network (all matrices but the head), 64 draws**\n")
    md.append("| errors | mean distribution: best T | KL at T = 1 | KL at best T | KL with a best T for every position | largest output: best T | its total variation | total variation of 64 true samples |\n|---|---|---|---|---|---|---|---|")
    for r in R["D2"]["inside"]:
        m, l = r["mean_distribution"], r["largest_output"]
        md.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (r["key"].replace("inside ", ""), f(m["best_T"], 4), f(m["kl_at_T_1"]), f(m["kl_at_best_T"]), f(m["kl_at_best_T_of_every_position"]), f(l["best_T"]), f(l["tv_at_best_T"]), f(l["tv_that_the_scatter_of_64_draws_gives"])))

# ---------------------------------------------------------------------------------------------- D3
code = js("d3_code.json"); codenet = jl("d3_code_%s.jsonl" % net); tr = jl("d3_train.jsonl")
R["D3"] = dict(code_closed_forms=code, code_in_the_network=list(codenet.values()), training_with_errors=list(tr.values()))
if code:
    md.append("\n**Table D3-a. Ways of reading a row with the sign input** (wrong results per result; closed forms checked by drawing: %d compared, largest deviation %.1f standard errors)\n" % (code["compared"], code["largest_deviation_in_standard_errors"]))
    ways = []
    for r in code["rows"]:
        if r["way"] not in ways:
            ways.append(r["way"])
    md.append("| sigma of a read, steps | " + " | ".join(ways) + " |\n|---|" + "---|" * len(ways))
    for s in sorted({r["sigma_row_steps"] for r in code["rows"]}):
        md.append("| %s | " % f(s) + " | ".join("%s (%s reads)" % (f(r["wrong_results"], 2), f(r["reads_per_result"], 3)) for w in ways for r in code["rows"] if r["sigma_row_steps"] == s and r["way"] == w) + " |")
if codenet:
    md.append("\n**Table D3-b. The same ways of reading inside the network** (rows of 16, sign input; 20 draws)\n")
    md.append("| sigma of a read | way | wrong results | reads per result | KL | top byte changed | loss added |\n|---|---|---|---|---|---|---|")
    for r in codenet.values():
        md.append("| %s | %s | %s | %s | %s | %s | %s |" % (f(r["sigma_row"]), r["way"], f(r["wrong_results"]), f(r["reads_per_result"]), pm(r["kl"]) if "kl" in r else r.get("note", "-"), pc(r["same_top"]) if "same_top" in r else "-", pm(r["loss_added"]) if "loss_added" in r else "-"))
if tr:
    md.append("\n**Table D3-c. Training with the errors switched on** (250 steps from the trained network; loss in nats per byte on the 2,048 positions; 20 draws)\n")
    md.append("| network | errors in the test | loss | KL from its own clean output | top byte changed |\n|---|---|---|---|---|")
    for r in tr.values():
        md.append("| %s | %s | %s | %s | %s |" % (r["network"], r["errors"], pm(r["loss"], 4) if isinstance(r["loss"], dict) else f(r["loss"], 4), pm(r.get("kl")) if r.get("kl") else "-", pc(r.get("same_top")) if isinstance(r.get("same_top"), dict) else "-"))

R["cases_source"] = js("cases8.json") and dict(time=js("cases8.json")["time"], state_of_the_codes=js("cases8.json")["state_of_the_codes"])
for tag, v in R["network"]["networks"].items():                      # steps from the packed file (the log's last look may be earlier)
    if v.get("training"):
        v["training"]["steps_done"] = v["cfg"].get("steps_done"); v["training"]["minutes_total"] = v["cfg"].get("minutes")
R["network"]["temperature"] = js("temperature8.json")
R["expectations_PLAN8_section_10_no_9"] = [
    dict(expectation="wrong counts at the rates of the model's F change nothing measurable", verdict="holds", numbers="rates of 1e-15 to 1e-256 per read: no wrong read expected in 1.1e11 reads; output identical to the error-free unit", source="D1.cases"),
    dict(expectation="errors of 20 to 30 dB change the top token at several per cent of positions", verdict="holds", numbers="A8: 4.67 % at 20 dB, 2.53 % at 25 dB, 1.57 % at 30 dB", source="D1.analogue"),
    dict(expectation="a noisy last read is close to, but not equal to, sampling at a temperature", verdict="holds only in part", numbers="equal normal noise at T = 1: KL 0.028 (0.0069 with top-k 20, top-p 0.95); the unit's own noise: KL 0.15 (0.023 with the filter), and 14 to 33 times too small", source="D2.last, D2.unit_as_it_is"),
    dict(expectation="noise inside the network is not a temperature", verdict="holds", numbers="best single T removes 0 to 46 % of the KL of the mean output; a single noisy pass is fitted by no temperature", source="D2.inside"),
    dict(expectation="parity is a real code", verdict="holds", numbers="at 0.25 steps of read noise: plain 4.6e-2, parity 6.3e-5, detect-and-repeat 2.1e-9 wrong results", source="D3.code_closed_forms"),
    dict(expectation="noise corrects nothing by itself", verdict="holds", numbers="training with errors on did not win the loss back; loops broken only at the cost of likelihood, as a sampler does; held-out loss helped only through over-confidence, which T = 1.52 fixes better", source="D3.training_with_errors, D1.greedy, network.temperature")]
R["not_done"] = ["stage 3 of the cases: D16 without parity and A2 with fixed errors (unequal arms, budgets): not run; their damage follows from the equal-power rule (inferred)",
                 "stage 2 in part: D16 with 1 % arms, the loose budget and the 0.40 ps budgets did not reach their turn; see D1.cases for what ran",
                 "codes in the network at read noise 0.60 and 0.90 steps (only detect-and-repeat at 0.60 ran)",
                 "lane physics' strip as one line: placed by its rate only (inferred)",
                 "training with errors switched on from the start or longer than 250 steps",
                 "correlated errors of a clock line or a reader's scale (taken as independent per cell)",
                 "a second program for the network (lane check's task)",
                 "the 27-billion-parameter model (not run, weights not downloaded)"]
json.dump(R, open(os.path.join(HERE, "result_err.json"), "w", encoding="utf-8"), indent=1, allow_nan=False)
open(os.path.join(O, "tables8.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("result_err.json and out\\tables8.md written;", len(md), "lines of tables")
