# lane check: three ways in which the energy of the reads per token stands in this round, side by side.
#  (1) lane arch: Part VII's stage of about 1 W for the time of a read (result_arch.json, versions), at Part III's pass line
#  (2) lane physics, P3: energy of a read at the devices (arms, oscillator, amplifiers, converter), one wrong read in 10^9 (physics\REPORT.md, table read here)
#  (3) lane physics, P3: the same with the 1-THz power counted at the supply (0.2 % efficiency)
# and what the arms' clock alone takes beside a plain adder tree in silicon (energies of adders from memory, NOT checked at a source: no network here).
import json, os, re, time
HERE = os.path.dirname(os.path.abspath(__file__)); macs = 25598361600; bits = macs * 8
A = json.load(open(os.path.join(HERE, "..", "arch", "result_arch.json"), encoding="utf-8"))["machine"]["versions"]
t = open(os.path.join(HERE, "..", "physics", "REPORT.md"), encoding="utf-8").read()
rows = []
for m in re.finditer(r"^\| (A|B|C) \| (0\.85|0\.40) \| (\d+) \| (\d+) \| (\d+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \|", t, re.M):
    g = m.groups(); K = int(g[2]); pj = float(g[10])
    rows.append(dict(reader=g[0], friction_ps=g[1], K=K, taps=int(g[3]), slots=int(g[4]), pJ_per_read=pj, fJ_per_bit_product=float(g[11]), J_per_token_devices=pj * 1e-12 * bits / K, J_per_token_supply=float(g[14])))
print(len(rows), "rows read from lane physics' table")
out = dict(made_by="lane check, c8_energy.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), label="arithmetic on two lanes' numbers", physics=rows, arch={})
for f in ("0.85", "0.40"):
    for v, K in (("D1", 1), ("D2", 2), ("D4", 4), ("D8", 8), ("D16", 16)):
        a = A[v]["friction"][f]["reads_J_per_token_stage"]; out["arch"][f"{v} {f}"] = a
        p = [r for r in rows if r["reader"] == "A" and r["friction_ps"] == f and r["K"] == K]
        print(f, "K", K, "arch, 1-W stage, pass line: %.2f to %.2f J | physics, reader A, 1e-9:" % tuple(a), "; ".join("%d tap(s), %d slots: %.3f J at the devices, %.1f J from the supply" % (r["taps"], r["slots"], r["J_per_token_devices"], r["J_per_token_supply"]) for r in p))
blocks = macs / 32
add8 = {"7 nm": 0.007e-12, "45 nm": 0.03e-12}          # J per 8-bit addition: from memory (Jouppi et al., ISCA 2021, Table 2; Horowitz, ISSCC 2014); to be checked at the source
out["plain_adder_tree_J_per_token_from_memory"] = {k: 248 / 8 * e * blocks for k, e in add8.items()}
out["arms_clock_J_per_token"] = {f: A["D16"]["friction"][f]["clock_J_per_token_one_slot_per_read"] for f in ("0.85", "0.40")}
print("248 full adders per block of 32 as 31 additions of 8 bits:", {k: "%.2e J per token" % v for k, v in out["plain_adder_tree_J_per_token_from_memory"].items()}, "| the arms' clock alone, one slot per read:", {k: "%.2e J" % v for k, v in out["arms_clock_J_per_token"].items()})
print("a trim of 5 bits per cell for held weights: %.1f GB, weights %.2f GB" % (macs * 5 / 8 / 1e9, 5.6685))
out["trim_GB"] = macs * 5 / 8 / 1e9
json.dump(out, open(os.path.join(HERE, "out", "c8_energy.json"), "w", encoding="utf-8"), indent=1)
