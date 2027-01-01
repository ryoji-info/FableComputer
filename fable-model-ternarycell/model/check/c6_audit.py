# lane check: numbers and statements of err\REPORT.md against err\result_err.json (its own stored data); prints what a sentence says and what the file holds.
import os; import json, math
d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "err", "result_err.json"), encoding="utf-8"))
c8 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "err", "out", "cases8.json"), encoding="utf-8"))["cases"]
rd = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "err", "out", "t_round8_ternary.json"), encoding="utf-8"))
print("item 1, rounding:", json.dumps(rd)[:900])
print("\nitem 2: rates of the versions with the parity and of single cells, arms' own noise (cases8.json)")
r = [c for c in c8 if c["kind"] == "reads" and c["version"] in ("D16", "D1", "D8", "D32") and ("code" in c["what"] or "arms" in c["what"]) and "reader" not in c["what"] and "published" not in c["what"]]
for v in ("D1", "D8", "D16", "D32"):
    q = [(c["rate_normal_estimate"], c["id"]) for c in r if c["version"] == v]
    print("  ", v, len(q), "cases; largest rate", max(q) if q else None, "; smallest", min(q) if q else None, "; hot arms among them:", sum("hot" in i for _, i in q))
print("   D32 with hot arms at 0.40 ps would be 2 Q(2*16/sqrt(32)) = %.2e" % math.erfc(2 * 16 / math.sqrt(32) / math.sqrt(2)))
w = {e["key"]: e["kl"]["mean"] for e in d["D1"]["where"]}
print("\nitem 10: KL by block:", {k: round(v, 6) for k, v in w.items() if "block" in k})
print("item 10: KL by kind:", {k: round(v, 7) for k, v in w.items() if "all " in k or "head" in k})
L = d["D1"]["layers"]
for k, s in L["sum_rule"].items():
    a, b = s["sum_of_single_blocks"], s["all_blocks_together"]
    print("item 10, sum rule", k, "stream after every block: sum over all =", [round(x / y, 3) for x, y in zip(a, b)], "KL:", round(s["kl_sum_of_single_blocks"] / s["kl_all_blocks"], 3))
print("signal power of the stream:", L["signal_power_of_the_stream"], "growth", L["signal_power_of_the_stream"][3] / L["signal_power_of_the_stream"][0])
for r_ in L["rows"]:
    if r_["put_into"] in ("block 0",):
        e = r_["error_over_signal_after_block"]; print("  first block only", r_["errors"], [f"{x:.2e}" for x in e], "error power grows by", round(e[3] * L["signal_power_of_the_stream"][3] / (e[0] * L["signal_power_of_the_stream"][0]), 2), "after the last norm", r_["after_the_last_norm"], "logits", r_["logits"])
B = d["D1"]["single_read"]["by_block"]; tot = sum(v["samples"] * v["mean_total_kl"] for v in B.values()) + 62 * d["D1"]["single_read"]["by_matrix"]["head"]["mean_total_kl"]
print("\nitem 11: share of the total KL of single reads by block:", {k: round(v["samples"] * v["mean_total_kl"] / tot, 3) for k, v in B.items()})
print("\nitem 13: equal noise size over T and KL, unit's noise")
for e in d["D2"]["last"]:
    q, u = e["equal_noise"], e["unit_noise"]
    print("  ", e["key"], "sigma/T %.3f KL %.4f tv %.4f loss %.2f vs %.2f | unit sigma_cell %.3f dB %.2f KL %.4f tv %.3f" % (q["sigma_over_T"], q["kl_ref_to_got"], q["tv"], q["loss_got"], q["loss_ref"], u["sigma_cell"], u["nominal_dB"], u["kl_ref_to_got"], u["tv"]))
print("\nitem 14: inside")
for e in d["D2"]["inside"]:
    m, l, o = e["mean_distribution"], e["largest_output"], e["one_draw"]
    print("  ", e["key"], "best T %.3f removed %.0f %%, own T of every position leaves %.0f %%, left over scatter of halves %.1f | largest output T %.3f tv %.4f scatter %.4f ratio %.1f | loss clean %.4f mean %.4f" % (
        m["best_T"], 100 * (1 - m["kl_at_best_T"] / m["kl_at_T_1"]), 100 * m["kl_at_best_T_of_every_position"] / m["kl_at_T_1"], m["kl_at_best_T_of_every_position"] / (m["kl_between_halves_of_the_draws"] / 4), l["best_T"], l["tv_at_best_T"], l["tv_that_the_scatter_of_64_draws_gives"], l["tv_at_best_T"] / l["tv_that_the_scatter_of_64_draws_gives"], e["loss"]["clean"], e["loss"]["mean_distribution"]))
print("\nnumbers of cases:", len(c8), "ran", sum(1 for e in d["D1"]["cases"] if e.get("kl")), "placed", sum(1 for e in d["D1"]["cases"] if "not_run" in e), "listed", len(d["D1"]["cases"]))
