import os; import sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drive3 as D
S = D.sets(); R = D.stored(); J = json.load(open(D.DESIGN, encoding="utf-8")); out = []
A = {a["name"]: a for a in J["arms"]}; ref = dict(J["noise_free_rows_of_the_known_arms"], **{"A85-G-85": A["A85"]["noise_free_rows"], "A40-G-40": A["A40"]["noise_free_rows"]})
print("| set | clock | wave for unequal bits at read end 42.864: this code, design program, difference | largest speed: this code, design program | lowest density: this code, design program |\n|---|---|---|---|---|")
for n, L in ref.items():
    for r in L:
        nf = [R.get(D.key(x)) for x in D.rows_of(S[n], "tune", 0, r["clock"])]
        if None in nf or any(x["lost"] for x in nf):
            print("| %s | %.3f | %s |" % (n, r["clock"], "not run yet" if None in nf else "lost in this code; %.4f | - ; %.4f | - ; %.4f" % (r["wave_unequal"], r["umax"], r["density_min"]))); continue
        w = D.bits_of(nf[1], 1)[2]["wave_unequal"]; u, h = max(x["umax"] for x in nf), min(x["density_min"] for x in nf); out.append(w / r["wave_unequal"] - 1); print("| %s | %.3f | %.4f, %.4f, %+.1f %% | %.4f, %.4f | %.4f, %.4f |" % (n, r["clock"], w, r["wave_unequal"], 100 * out[-1], u, r["umax"], h, r["density_min"]))
print("\nlargest difference of a wave: %+.1f %%" % (100 * max(out, key=abs)))
