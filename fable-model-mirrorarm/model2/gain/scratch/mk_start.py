import json, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
d = json.load(open(os.path.join(P, "e1c_slope_S85.json"), encoding="utf-8"))
a = [b for b in d["best"] if b["kind"] == "T" and b["cell"]["len"][0] < 40][0]
s = [b for b in d["best"] if b["kind"] == "So" and b["cell"]["len"][2] > 60 and b["rate"] > -0.2][0]
json.dump(dict(source="e1c_slope_S85.json: two cells of other kinds than the best closed cell (short inner and long outer gate, pumped on the top gate; outer gate of 76 nm, pumped there)", best=[dict(kind="T+So", cell=a["cell"], rate=a["rate"]), dict(kind="So+Si", cell=s["cell"], rate=s["rate"])]), open(os.path.join(P, "cells_survey_start.json"), "w", encoding="utf-8"), indent=1)
print(a["cell"], a["rate"]); print(s["cell"], s["rate"])
