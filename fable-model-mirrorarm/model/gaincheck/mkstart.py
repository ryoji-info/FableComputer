import json, math
from search import *
B = dict(l1=339.50314133528735, l2=201.97824595939963, l3=57.79712706354892, dt=28, ds=6, db=50, nT=0.224178726536608, nI=0.0, nO=0.0)
z = [math.log(B[k] / LO[k]) / math.log(HI[k] / LO[k]) if k[0] in "ld" else (B[k] - LO[k]) / (HI[k] - LO[k]) for k in GEO]
so = 0.3512137769964725 / 0.4
json.dump(dict(best=dict(x=z + [0, 0, 0, 0, so, 0])), open("start_B2.json", "w"))
json.dump(dict(best=dict(x=z + [0, 0, 0, 0, so, 0])), open("start_B1.json", "w"))
json.dump(dict(best=dict(x=z + [0, 0, 0, 0, 0.3, 0] + [0, 0, 0, 0, so, 0])), open("start_B12.json", "w"))
print(build(z + [0, 0, 0, 0, so, 0], "2", 0.85))
