import os; import sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lin
f=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fdt_mirror.json")))
for r in f["rows"]:
    a=lin.sigma("mirror", r["Si"], gc=r["g_c"], lc=r["l_c_nm"])
    print("%-5s Si %+.2f file %.9f again %.9f ratio %.9f"%(r["contact"], r["Si"], r["sigma"], a, a/r["sigma"]))
