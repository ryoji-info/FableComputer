import json, os, sys
REV = os.path.dirname(os.path.abspath(__file__)); CON = os.path.dirname(REV)
sys.path.insert(0, os.path.join(CON, "second"))
import numpy as np
d = json.load(open(os.path.join(REV, "t7_first.json")))
print("rule 9, slowest wave against the drift (limit 0.429)")
for i, r in enumerate(d["job"]["rows"]):
    print("  first code %-26s J %.5f R %-5g slow0 %.4f slow1 %.4f umax %.4f dead %s" % (r["tag"], r["J"], r["R"], d["slow0"][i], d["slow1"][i], d["umax"][i], d["dead"][i]))
import drive_rows as R2
for k in "ND":
    print("  second code, design %s: %.4f %.4f" % (k, *R2.slowest(k)))
import math
for k, J in (("N", 0), ("D", 0.05975)):
    pass