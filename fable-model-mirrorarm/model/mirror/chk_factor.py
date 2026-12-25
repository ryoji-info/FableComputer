import os; import json, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from par import *
import numpy as np
r=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "seq_4w.json")))["rows"][3]
for b in (0,1):
    k="Z%d"%b
    y,p,e=[complex(*r["reads"][q][k][1]) for q in ("y","plan","exact")]
    c=p/e
    print("bit",b,"|y| %.4f |plan| %.4f |exact| %.4f  plan/exact %.4f at %.2f deg   exact/y %.4f at %.2f deg"%(abs(y),abs(p),abs(e),abs(c),np.degrees(np.angle(c)),abs(e/y),np.degrees(np.angle(e/y))))
