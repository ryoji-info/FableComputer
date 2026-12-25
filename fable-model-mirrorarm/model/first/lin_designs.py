# -*- coding: utf-8 -*-
"""Linear thermal noise of the read for lane C's designs at rest (own program lin_noise.py, exact divisor there; W = 1 um), both bit levels, beside lane C's numbers.  Processor."""
import json, os
import cellmodel as M, lin_noise as LN

d = json.load(open(os.path.join(M.HERE, "designs_lane_C.json"), encoding="utf-8")); out = []
print("| design | bit | levels inner, outer | my linear noise per quadrature, 1 um | lane C's | ratio |\n|---|---|---|---|---|---|")
for s in d["sets"]:
    g = M.Geo("mirror", s["lengths_nm"]); e = s["expected_by_lane_C"]["expected"]
    for b in (0, 1):
        lv = (s["levels"][b]["Si"], s["levels"][b]["SoR"]); v = LN.rms(g, lv, gc=s["g_c"], lc=s["l_c_nm"]); c = e["noise_read_1um_bit%d" % b]; out.append(dict(design=s["name"], bit=b, levels=lv, model=v, lane_C=c))
        print("| %s | %d | %+.2f, %+.2f | %.6f | %.6f | %.4f |" % (s["name"], b, *lv, v, c, v / c), flush=True)
json.dump(out, open(os.path.join(M.HERE, "lin_designs.json"), "w"), indent=1)
