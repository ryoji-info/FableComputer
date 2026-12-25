import os; import json, math, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lin
from par import *
p=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "predictions.json")))
w=1/math.sqrt(0.686)
C=(255.0,50.0,110.0)
def rest(n,b):
    if n in ("M50","M220"): return lin.sigma("mirror",(-0.2,0.4)[b],0.0,MAIN,*((0.1650,50.0) if n=="M50" else (0.7258,220.0)))
    if n=="MC1": return lin.sigma("mirror",(-0.5,1.0)[b],(1.0,0.1)[b],C,0.8248,250.0)
    if n=="MC2": return lin.sigma("mirror",(-0.3,0.5)[b],(0.5,0.05)[b],C,0.8248,250.0)
    return lin.sigma("quarter",(-0.2,0.4)[b],R=0.0 if n=="QB0" else 150.0)
for s in p["sets"]:
    if "75 cells" in s["name"]: continue
    r=[rest(s["name"],b)*w for b in (0,1)]
    for c in s["clocks"]:
        o=c["noise"]["1"]["one_arm_along_the_axis"]
        if o[0]!=o[0]: continue
        print("%-6s clock %.3f: noise of one arm along the axis %.5f %.5f, linear at rest %.5f %.5f, ratio %.2f %.2f (chance %.2f)"%(s["name"],c["clock"],*o,*r,o[0]/r[0],o[1]/r[1],1/math.sqrt(2*c["noise"]["1"]["own_pairs"]*16)))
