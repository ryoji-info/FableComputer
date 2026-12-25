import os; import json
o = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "c3_scan.json")))
base = {(v["cell"], v["scale"]): v for v in o if v["amp"] == 0}
rows = []
for v in o:
    b = base[v["cell"], v["scale"]]
    if v["amp"] and not v["dead"] and v["speed"] <= 0.429 and v["one"]:
        r0 = max([x[0] for x in (b["one"], b["half"]) if x])
        rows.append((v["one"][0] - r0, v["one"][0], r0, v["cell"], v["scale"], v["drive"], v["amp"], round(v["speed"], 3), round(v["one"][1])))
rows.sort(reverse=True)
print("rows inside the ceiling:", len(rows), " slower decay than without clock:", sum(1 for r in rows if r[0] > 0.001))
for r in rows[:8]:
    print("change %+.3f rate %.3f (without clock %.3f) %s x %.1f, %s %.2f, speed %.3f, turn %d" % r)
