# -*- coding: utf-8 -*-
"""Second sitting: how much does the linear thermal noise of the quarter cell fall when there is no random stress within 15 nm of x = 0 (the plan's part A)?  Own linear program lin_noise.py; only the source strengths there are changed."""
import json, math, os
import numpy as np
import lin_noise as LN
import cellmodel as M
src = open(os.path.join(M.HERE, "lin_noise.py"), encoding="utf-8").read()
old = "    Q[ip] = 2 * NU0 * hc / (mc * TEE ** 2 * dx)\n"; assert src.count(old) == 1
ns = {"__name__": "lin_clear", "__file__": LN.__file__}; exec(compile(src.replace(old, old + "    Q[ip[(xc - x0) * LU < CLEAR]] = 0.0\n").replace("import cellmodel as M\n", "import cellmodel as M\nCLEAR = 0.0\n"), "lin_clear", "exec"), ns)
q = M.Geo("quarter"); out = []
for R in (0, 57.2, 150):
    for lv in (0.0, -0.20, 0.40):
        ns["CLEAR"] = 0.0; a = ns["rms"](q, (lv, 0), R=R); ns["CLEAR"] = 15.0; b = ns["rms"](q, (lv, 0), R=R); out.append(dict(R=R, level=lv, all=a, clear15=b))
        print("R = %-5g level %+.2f: random stress everywhere %.6f, none within 15 nm of x = 0 %.6f, ratio %.5f" % (R, lv, a, b, b / a), flush=True)
json.dump(out, open(os.path.join(M.HERE, "lin_clear15.json"), "w"), indent=1)
