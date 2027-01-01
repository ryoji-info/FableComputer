# lane check: the tables of REPORT.md from the result files (out\tables_check.md); the text of the report is written by hand around them.
import json, math, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(HERE, "out")
J = lambda n: json.load(open(os.path.join(O, n), encoding="utf-8")) if os.path.exists(os.path.join(O, n)) else None
JL = lambda n: [json.loads(l) for l in open(os.path.join(O, n), encoding="utf-8") if l.strip()] if os.path.exists(os.path.join(O, n)) else []
t = []; w = t.append
def e(x, n=1):
    if x is None: return "-"
    if x == 0: return "0"
    k = math.floor(math.log10(abs(x))); return f"{x / 10 ** k:.{n}f} × 10^{k}"
th = lambda x: format(int(round(x)), ",")
# ---- what was compared
W, U, B, N, ER, C3 = J("c1_workload.json"), J("c1_unit.json"), J("c1_budget.json"), J("c1_netlist.json"), J("c1_errors.json"), J("c3_codes.json")
# ---- exact entries
X = J("c7_exact.json")
if X:
    w("**Table 2. Entries that lane arch prints as \"exact\" and what its own error model expects** (hot arms of Part VII, ideal reader; design arithmetic, a second program: sum over the probabilities of all reads) [`out\\c7_exact.json`].\n")
    w("| table of arch | friction time, ps | case | version | wrong of drawn reads (arch) | expected per read | expected per token |\n|---|---|---|---|---|---|---|")
    for r in sorted([r for r in X["rows"] if r["arch_dB"] is None and r["expected_wrong_reads_per_token"] > 1], key=lambda r: -r["expected_wrong_reads_per_token"]):
        w(f"| {r['table']} | {r['friction_ps']} | {r['case']} | {r['version']} | {r['arch_wrong_reads']} of {th(r['arch_reads'])} | {e(r['expected_share'])} | {th(r['expected_wrong_reads_per_token'])} |")
    w("\n**Table 3. Drawn dB values of arch that lie more than 1.5 dB from the expected value** [the same file].\n")
    w("| table | friction time, ps | case | version | arch prints | from wrong reads | expected, dB |\n|---|---|---|---|---|---|---|")
    for r in X["rows"]:
        if r["arch_dB"] is not None and abs(r["arch_dB"] - r["expected_dB"]) > 1.5: w(f"| {r['table']} | {r['friction_ps']} | {r['case']} | {r['version']} | {r['arch_prints']} | {r['arch_wrong_reads']} | {r['expected_dB']:.1f} |")
# ---- pass line against exact, energies
w("\n**Table 4. What a read of published parts needs, at Part III's line and for less than one wrong read per token** (lane arch's reader model, rebuilt; loads 0.2 to 0.5 fF; stage of 1 W) [`out\\c1_budget.json`, exact_tokens].\n")
w("| version | friction time, ps | slots at the line (arch) | joules per token (arch) | wrong reads per token at the line | slots for less than one | joules then |\n|---|---|---|---|---|---|---|")
f2 = lambda v: "%.1f to %.1f" % tuple(v); sl = lambda v: str(v[0]) if v[0] == v[1] else "%d to %d" % tuple(v)
for k, v in B["exact_tokens"].items():
    n, f = k.rsplit(" ", 1)
    if n != "D32": w(f"| {n} | {f} | {sl(v['slots_at_the_pass_line'])} | {f2(v['J_at_the_pass_line'])} | {th(v['wrong_reads_per_token_at_the_pass_line'])} | {sl(v['slots_for_one_wrong_read_per_token'])} | {f2(v['J_then'])} |")
EN = J("c8_energy.json")
w("\n**Table 5. Energy of the reads per token as the two lanes give it, joules** (arch: stage of 1 W, Part III's line; physics: reader A, one wrong read in 10^9, my sums from its table) [`out\\c8_energy.json`].\n")
w("| cells per read | friction time, ps | arch | physics, at the devices | physics, from the supply (0.2 % at 1 THz) |\n|---|---|---|---|---|")
for f in ("0.85", "0.40"):
    for v, K in (("D1", 1), ("D2", 2), ("D4", 4), ("D8", 8), ("D16", 16)):
        p = [r for r in EN["physics"] if r["reader"] == "A" and r["friction_ps"] == f and r["K"] == K]
        w(f"| {K} | {f} | {f2(EN['arch'][v + ' ' + f])} | " + "; ".join("%.2f (%d tap%s, %d slots)" % (r["J_per_token_devices"], r["taps"], "s" if r["taps"] > 1 else "", r["slots"]) for r in p) + " | " + "; ".join("%.0f" % r["J_per_token_supply"] for r in p) + " |")
# ---- network sample
w("\n**Table 6. Lane err's numbers again, from the rebuilt network with an injection of my own** (2,048 positions; KL from the clean output; mean over my draws ± their standard deviation) [`out\\c2_damage_*.jsonl`, `out\\c2_fixed.jsonl`].\n")
w("| case | draws | KL here | KL, lane err | ratio | in standard errors | top byte changed: here; err |\n|---|---|---|---|---|---|---|")
for n in ("sweep", "cases", "codes", "new"):
    for r in JL(f"c2_damage_{n}.jsonl"):
        k, q = r["mean_sd"]["kl"], r.get("err")
        if not q:
            w(f"| {r['case']} (no case of lane err) | {r['draws']} | {k[0]:.2e} ± {k[1]:.0e} | - | - | - | {100*(1-r['mean_sd']['same_top'][0]):.2f}; - |"); continue
        w(f"| {r['case']} | {r['draws']} | {k[0]:.2e} ± {k[1]:.0e} | {q['kl']:.2e} | {r['kl_ratio']:.3f} | {r['kl_difference_in_standard_errors']:+.1f} | {100*(1-r['mean_sd']['same_top'][0]):.2f}; {100*q['top_changed']:.2f} % |")
w("\n**Table 6b. Fixed errors of unequal arms (no trim), against lane err** (the KL differs much from window to window: lane err scored 4 windows (512 positions) for D16 and 8 for A8; my 16 windows, and for D16 also err's own 4) [`out\\c2_fixed.jsonl`, `out\\c2_fixed4.json`].\n")
w("| case | draws | KL here, 16 windows | KL here, err's windows | KL, lane err | top byte changed: here (16 windows); err | wrong reads: here; err |\n|---|---|---|---|---|---|---|")
F4 = {(r["friction_ps"]): r for r in (J("c2_fixed4.json") or {"rows": []})["rows"]}
for r in JL("c2_fixed.jsonl"):
    q = r["err"]; f4 = F4.get(r["friction_ps"]) if r["version"] == "D16" and r["eps_rms_percent"] == 2.0 else None
    here4 = f"{f4['kl'][0]:.2e} ± {f4['kl'][1]:.0e} ({f4['draws']} draws)" if f4 else (f"{r['kl_first_window_of_every_part'][0]:.2e} (8 windows)" if r["version"] == "A8" else "-")
    th_ = f"{q['kl']['mean']:.2e} ({q['positions']} positions, {q['draws']} draws)" if q else "not run"
    tc = f"{100*(1-r['same_top'][0]):.2f}; " + (f"{100*(1-q['same_top']['mean']):.2f} %" if q else "-")
    wr = (e(r["share"]) if r["share"] else "-") + "; " + (e(q["wrong"] / q["reads"]) if q and q["reads"] else "-")
    w(f"| {r['case']} | {r['draws']} | {r['kl'][0]:.2e} ± {r['kl'][1]:.0e} | {here4} | {th_} | {tc} | {wr} |")# ---- seeds
L = J("c2_seeds_last.json"); I = J("c2_seeds_inside.json")
if L:
    w("\n**Table 7. Only the last read noisy, against sampling at a temperature** (integrals of my own on 2,048 positions; KL from the sampler to the noisy read) [`out\\c2_seeds_last.json`].\n")
    w("| case | equal noise: size; KL; total variation | lane err | the unit's own noise: steps per cell; KL; total variation | lane err |\n|---|---|---|---|---|")
    for r in L["last"]:
        a, b, p, q = r["equal"], r["unit"], r["err"]["equal"], r["err"]["unit"]
        w(f"| {r['key'][5:]} | {a['size']:.3f}; {a['kl_ref_to_got']:.4f}; {a['tv']:.3f} | {p['sigma']:.3f}; {p['kl_ref_to_got']:.4f}; {p['tv']:.3f} | {b['sigma_cell']:.3f}; {b['kl_ref_to_got']:.4f}; {b['tv']:.3f} | {q['sigma_cell']:.3f}; {q['kl_ref_to_got']:.4f}; {q['tv']:.3f} |")
    for r in L.get("unit_as_it_is", []): w(f"\nThe unit as it is, {r['key'].split(', reads')[0]}: stands for T = {r['best_T']:.4f} (err {r['err']['best_T']:.4f}) and keeps the clean top byte at {100*r['clean_top_kept']:.2f} % (err {100*r['err']['argmax_kept']:.2f} %).")
if I:
    w("\n**Table 8. Noise inside the network against one temperature** (mean output over the passes) [`out\\c2_seeds_inside.json`].\n")
    w("| case | passes here | best T: here; err | share of the KL that T removes: here; err | a T of its own for every position leaves: here; err |\n|---|---|---|---|---|")
    for r in I["rows"]:
        m = r["err"]; w(f"| {r['key'][7:]} | {r['draws']} | {r['best_T']:.3f}; {m['best_T']:.3f} | {100*r['removed']:.0f}; {100*(1-m['kl_at_best_T']/m['kl_at_T_1']):.0f} % | {100*r['own_temperature_leaves']:.0f}; {100*m['kl_at_best_T_of_every_position']/m['kl_at_T_1']:.0f} % |")
# ---- codes
w("\n**Table 9. Detect and repeat: the price in slots when rows share their clock lines** (arithmetic of one read) [`out\\c3b_repeat.json`].\n")
S = J("c3b_repeat.json"); ks = list(S["rows"][0]["slots"])
w("| read noise, steps | wrong results | reads of one row (err's price) | slots, unit of 16 rows | slots, one output of 320 rows | slots, FFN gate and up as a whole | beside it: mean of 2; mean of 3 reads |\n|---|---|---|---|---|---|---|")
for r in S["rows"]:
    q = r["slots"]; w(f"| {r['sigma']} | {e(r['wrong_results'])} | {q[ks[0]]:.2f} | {q[ks[1]]:.2f} | {q['one output, 320 rows']:.1f} | {q[[k for k in ks if k.startswith('FFN')][0]]:.1f} | {e(r['mean_of_2'])}; {e(r['mean_of_3'])} |")
# ---- training
T = J("c4_summary.json")
if T:
    w("\n**Table 10. Training on with the errors switched on** (my own fine-tunes of lane err's ternary network, which starts at 2.0606 nats per byte; loss of the network trained with noise minus the control of the same seed, all 121,600 held-out bytes, graphics card; the controls reach 2.0441 after 250 steps and 2.0685 after 1,500: longer training overfits this small text) [`out\\c4_summary.json`].\n")
    w("| steps | trained with | tested with | seeds | difference | what the noise costs the control |\n|---|---|---|---|---|---|")
    nm = dict(hot="noise of hot arms (F 24)", clean="no noise", **{"10dB": "10 dB", "5dB": "5 dB"})
    for r in T["rows"]: w(f"| {r['steps']} | {nm[r['trained_with']]} | {nm[r['tested_with']]} | {r['seeds']} | {r['difference']:+.4f} ± {r['standard_error']:.4f} | {r['noise_costs_the_control']:.4f} |")
# ---- averaged noise
M = [m for m in (J("c2_mean_10dB.json"), J("c2_mean_15dB.json")) if m]
if M:
    w("\n**Table 11. The averaged noisy output with a temperature of its own, against the clean output with its own** (one slot per activation, noise in all matrices but the head; 128 windows of the held-out text, 16,384 positions; each temperature is fitted on the other half of the windows; nats per byte) [`out\\c2_mean_*.json`].\n")
    w("| noise | passes averaged | T = 1: clean; averaged | best T: clean; averaged | difference at the best T |\n|---|---|---|---|---|")
    for m in M:
        for r in m["rows"]: w(f"| {m['dB']:g} dB | {r['draws']} | {r['clean_T1']:.4f}; {r['mean_T1']:.4f} | {r['clean_best_T']:.4f}; {r['mean_best_T']:.4f} | {r['difference']:+.4f} ± {r['standard_error']:.4f} |")
D = J("c2_more_dead.json")
if D:
    w("\n**Table 12. Dead and stuck cells** (a share of the cells of the small network, " + str(D["draws"]) + " patterns each, 2,048 positions; dead cells read 0, stuck cells a random trit) [`out\\c2_more_dead.json`].\n")
    w("| kind | share of cells | cells per pattern | KL | top byte changed |\n|---|---|---|---|---|")
    for r in D["rows"]: w(f"| {r['kind']} | {r['share']:.0e} | {r['cells_per_draw']:.0f} | {r['kl'][0]:.1e} ± {r['kl'][1]:.0e} | {100*r['top_changed']:.2f} % |")
open(os.path.join(O, "tables_check.md"), "w", encoding="utf-8").write("\n".join(t) + "\n")
print("tables written:", sum(x.startswith("**Table") or x.startswith("\n**Table") for x in t), "of 11"); print("\n".join(t)[:6000])
