import json, os
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
c = json.load(open(os.path.join(H, "cells_final.json"), encoding="utf-8"))["loaded"]
s = json.load(open(os.path.join(H, "cells_wired_start.json"), encoding="utf-8"))
L = json.load(open(os.path.join(H, "e1c_L85c.json"), encoding="utf-8"))["best"]
print([(b.get("island", b.get("electrode", b.get("kind"))), b["cell"]["len"], b["cell"]["pump"]) for b in L])
json.dump({"what": "starts for the search of directly wired rows with a real overlap: the loaded law-G cell", "Si": dict(c, zeta=1.0, theta=90.0)}, open(os.path.join(H, "cells_wired_start2.json"), "w"), indent=1)
print(s["Si"])
