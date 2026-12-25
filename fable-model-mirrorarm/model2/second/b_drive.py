# -*- coding: utf-8 -*-
"""Stage B, part B1: Part VI's published quarter cell under both laws, with stage A's driver (drive3.py: rows, tuning, frozen choice, counting) on sets of its own.

The rows go to b_rows (stage A's folder rows stays as it is); layout as in ROWS.md, list in ROWS_B.md.  Nothing of drive3.py is changed on the disk: its list of sets and its
folder of rows are replaced in memory.

usage (through with_gpu.py):   b_drive.py go <limit in s> tune:<set> freeze:<set> test:<set>:1 ...      sets P6N-M, P6N-G, P6D-M, P6D-G
without the card:              b_drive.py read      -> b_B1.json (sets in the form of result_schema2.md, part 2, with drift_J) and b_logs\\b1_tables.md
                               b_drive.py sets      prints the sets
                               b_drive.py list      writes ROWS_B.md's table of files (b_logs\\rows_b_table.md)"""
import glob, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import drive3 as D

D.OUT = os.path.join(HERE, "b_rows"); D._D.clear()
CELL = dict(kind="quarter", lengths=[136.056, 85.29, 136.056], stack=[5.0, 5.0, 5.0], levels={"Ss": [-0.2, 0.4]}, clock={"T": 1.0}, form="P", kappa=0.45, gc=0.0, lc=0.0, friction="85", friction_ps=0.85, tau=D.PV["friction_times"]["85"]["tau"], R=0.0)
B1 = D.PV["stage_B"]["B1_part_VI"]["designs"]
ORDER = (("P6N-M", "N", "M", 8), ("P6N-G", "N", "G", 9), ("P6D-M", "D", "M", 10), ("P6D-G", "D", "G", 11))        # S = 8 ... 11: seeds 5,160,000,000 and up; stage A used S = 0 ... 7


def sets():
    return {n: dict(CELL, name=n, S=S, arm="Part VI, design " + d, law=law, J=float(B1[d]["drift_J"]), clocks=[float(B1[d]["clock"])], nominal=float(B1[d]["clock"])) for n, d, law, S in ORDER}


D.sets = sets


def read():
    dd = D.stored(); S = sets(); R = []
    for n in S:
        s = D.one_set(dd, S[n])
        if s:
            s.update(drift_J=S[n]["J"], R_ohm_um=0.0, cell="quarter", stack_nm=S[n]["stack"], tau=S[n]["tau"]); R.append(s)
    other = {v: [dict(name=s["name"], clocks=[dict(clock=c["clock"], read_end=c["read_end"], wave_unequal=c["wave_unequal"], F=c["F"]) for c in x["clocks"]], tests=[{k: y[k] for k in ("clock", "noise_scale", "slots_read", "wrong", "F", "rows_lost")} for y in x["tests"]]) for s in R for x in [D.one_set(dd, S[s["name"]], v)]] for v in D.READS[1:]}
    rec = dict(code="second", part="B1", written=time.strftime("%Y-%m-%d %H:%M:%S"), read="PLAN2.md, 1.5", row_files=sorted({r["file"] for r in dd.values()}), sets=R, same_rows_with_other_reads=other); f = os.path.join(HERE, "b_B1.json"); json.dump(rec, open(f + ".tmp", "w"), indent=1); os.replace(f + ".tmp", f)
    t = D.tables(R) + "\n\n### The same rows with other reads\n\n| set | read | wave for unequal bits | F SUM / CARRY / OR of the test rows | wrong |\n|---|---|---|---|---|"
    for i, s in enumerate(R):
        for lab, x in [("1.5", s)] + [({"Z_plan": "round 1's main read", "Z_part6": "Part VI's y"}[v], other[v][i]) for v in other]:
            y = x["tests"][0] if x["tests"] else None; t += "\n| %s | %s | %.4f | %s | %s |" % (s["name"], lab, x["clocks"][0]["wave_unequal"], D.tr(y["F"], "%.2f") if y else "-", D.tr(y["wrong"], "%d") if y else "-")
    open(os.path.join(HERE, "b_logs", "b1_tables.md"), "w", encoding="utf-8").write(t + "\n"); print(t); D.say("b_B1.json: %d sets, SHA-256 %s" % (len(R), D.sha(f)))


def listing():
    P = ["| file | SHA-256 | finished | set, what, clock, noise scale: rows |", "|---|---|---|---|"]
    for f in sorted(glob.glob(os.path.join(D.OUT, "*.json"))):
        b = os.path.basename(f); x = D.load(f)
        if b.startswith("choice"):
            P.append("| `%s` | %s | %s | frozen choice: clock %s, read end %s |" % (b, D.sha(f), x["written"], x["clocks"]["own choice"]["clock"], x["clocks"]["own choice"]["read_end"])); continue
        c = {}
        for r in x["rows"]:
            k = (r["set"], r["what"], r["clock"], r["scale"]); c[k] = c.get(k, 0) + 1
        P.append("| `%s` | %s | %s | %s |" % (b, D.sha(f), x["finished"], "; ".join("%s, %s, %.3f, %g: %d" % (*k, v) for k, v in c.items())))
    t = "\n".join(P); open(os.path.join(HERE, "b_logs", "rows_b_table.md"), "w", encoding="utf-8").write(t + "\n"); print(t)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "go":
        D.go(float(a[1]), a[2:])
    elif a[0] == "read":
        read()
    elif a[0] == "list":
        listing()
    elif a[0] == "sets":
        for n, s in sets().items():
            print(n, json.dumps(s))
