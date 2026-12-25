import os; import json, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from par import *
H=os.path.dirname(os.path.abspath(__file__))
NH=NU0*1j*W0/(1+1j*W0*TEE)
lev={"MC1":(1.0,0.1),"MC2":(0.5,0.05),"M22":(0.0,0.0),"M50":(0.0,0.0),"MC3":(1.0,0.1),"MC4":(1.0,0.1)}
bits=np.array(SEQ)
for f in ("loss_100_30.json","loss_100_0.json","loss_200_30.json"):
    for r in json.load(open(H+"\\"+f))["rows"]:
        if r["noise"]!=1.0: continue
        q=np.array(r["quiet_wall"]); z=q[...,0]+1j*q[...,1]
        fac=[1/(1+NH/(float(K_of(1+v,G_S))*(1+v))) for v in lev[r["name"][:3]]]
        b=bits[1:1+z.shape[1]].T
        z=z*np.array(fac)[b]
        a0,a1=z[b==0],z[b==1]
        print(f,r["name"],r["cells"],"D %.4f (sizes %.4f %.4f) memory %.4f, speed %.4f"%(abs(a1.mean()-a0.mean()),abs(a0.mean()),abs(a1.mean()),max(np.abs(a0-a0.mean()).max(),np.abs(a1-a1.mean()).max())/abs(a1.mean()-a0.mean()),r["speed_quiet"]))
