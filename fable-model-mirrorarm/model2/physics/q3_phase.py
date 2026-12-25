import os; import json, math, cmath
d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "q3_ft.json")))
for k, v in d.items():
    if v["arm"] != "A85":
        continue
    for r in v["rows"]:
        if len(r["Y"]) < 2 or abs(r["A"] - {0.85: 0.185, 0.40: 0.255}[v["tau"]]) > 1e-9:
            continue
        a, b = [[complex(*z) for z in y] for y in r["Y"]]
        D = [q - p for p, q in zip(a, b)]
        g = lambda z: math.degrees(cmath.phase(z))
        i = max(range(len(D)), key=lambda j: abs(D[j]))
        print("%-34s tc %.1f: phases bit 0 %6.1f bit 1 %6.1f ; D %.4f at %6.1f deg ; largest %.4f in period %d at %6.1f deg ; angle of D by period %s ; mean T %.0f %.0f hottest %.0f %.0f ; power %.1f %.1f" % (
            k, r["tc"], g(a[-1]), g(b[-1]), abs(D[-1]), g(D[-1]), abs(D[i]), i + 1, g(D[i]), " ".join("%.0f" % g(z) for z in D), r["T"][0][-1], r["T"][1][-1], max(r["Tmax"][0]), max(r["Tmax"][1]), r["P"][0][-1] * 1e6, r["P"][1][-1] * 1e6))
