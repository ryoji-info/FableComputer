import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch
torch.set_num_threads(1)
from des import *
def D_(A,ck,Si,So,ln,lc): return dict(A=A,clock=dict(T=1.0,**({"So":ck} if ck else {})),Si=Si,So=So,len=ln,lc=lc,gc=round(g_contact(lc),4),form="V")
ds=[D_(0.18,-0.30,[-0.5,1.0],[1.0,0.15],[260.0,50.0,115.0],300.0), D_(0.155,0,[-0.5,1.0],[1.0,0.15],[255.0,50.0,115.0],300.0), D_(0.155,0,[-0.3,0.5],[0.5,0.0],[240.0,60.0,105.0],250.0), dict(A=0.14,contact="c220"), dict(A=0.14,contact="none")]
nm=["W So clock","W T only","R T only","M0 c220","M0 none"]
out=[]
for N in [int(v) for v in sys.argv[1].split(",")]:
    r,o=evaluate_switch(ds,N=N,dt_factor=1.5,every=1)
    for n,x in zip(nm,r):
        print("%-10s N %d npp %d: D %.5f u %.4f (%.4f %.4f) held %.4f at %s sizes %.4f %.4f angle %.1f sig %.5f D/sig %.2f 2f end %.3f %.3f"%(n,N,o["npp"],x["D"],x["u"],x["u0"],x["u1"],x["uheld"],np.round(x["where"],1),x["s0"],x["s1"],x["ang"],x["sig"],x["DoS"],x["h2"][1],x["h2"][3]))
        out.append(dict(name=n,cells=N,result=x))
    print("   %.0f s"%o["seconds"],flush=True)
json.dump(out,open(sys.argv[2],"w"),indent=1)
