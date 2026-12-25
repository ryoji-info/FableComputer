import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch
torch.set_num_threads(1)
from des import *
def D_(A,ck,Si,So,ln,lc): return dict(A=A,clock=dict(T=1.0,**({"So":ck} if ck else {})),Si=Si,So=So,len=ln,lc=lc,gc=round(g_contact(lc),4),form="V")
ds=[D_(0.18,-0.30,[-0.5,1.0],[1.0,0.15],[260.0,50.0,115.0],300.0), D_(0.155,0,[-0.5,1.0],[1.0,0.15],[255.0,50.0,115.0],300.0), D_(0.155,0,[-0.3,0.5],[0.5,0.0],[240.0,60.0,105.0],250.0)]
for N,f in ((50,0.75),(50,1.5),(50,1.9),(100,0.75),(100,1.5),(100,1.9)):
    r,o=evaluate_switch(ds,N=N,dt_factor=f)
    for x in r: print("N %d dt_factor %.2f npp %d: D %.5f u %.4f (%.4f %.4f) sizes %.4f %.4f sig %.5f D/sig %.2f"%(N,f,o["npp"],x["D"],x["u"],x["u0"],x["u1"],x["s0"],x["s1"],x["sig"],x["DoS"]))
    print("   %.0f s"%o["seconds"],flush=True)
