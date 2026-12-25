# -*- coding: utf-8 -*-
"""C2: one arm for both sets of levels? Rows of two slots, 100 cells per half (lane C, second sitting). usage: near3.py <w|r> <out.json>"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch
torch.set_num_threads(1)
from des import *
w=sys.argv[1]=="w"
G=[(250,50,110,250),(255,50,110,250),(255,50,115,250),(260,60,110,250),(250,50,115,250),(260,50,110,250),(250,55,110,250),(250,50,110,220),(250,50,110,280),(245,50,105,220),(260,55,115,250),(250,60,105,250)]
AA=(0.155,0.170)
ds=[dict(A=A,clock=dict(T=1.0),Si=[-0.5,1.0] if w else [-0.3,0.5],So=[1.0,0.1] if w else [0.5,0.05],len=[float(a),float(g),float(o)],lc=float(lc),gc=round(g_contact(lc),4),form="V") for a,g,o,lc in G for A in AA]
t0=time.time()
r,o=evaluate_switch(ds,N=100,dt_factor=1.5,every=2)
out=[]
for i,g in enumerate(G):
    q=r[2*i:2*i+2]
    f=(0.350-q[0]["u"])/(q[1]["u"]-q[0]["u"])
    D=q[0]["D"]+f*(q[1]["D"]-q[0]["D"])
    out.append((D/q[0]["sig"],g,AA[0]+f*(AA[1]-AA[0]),D,q))
for x in sorted(out,key=lambda x:-x[0]):
    q=x[4]
    print("%s %s: at u 0.350 A %.3f D %.4f D/sig %.2f | A %.3f D %.4f u %.4f (%.4f %.4f) | A %.3f D %.4f u %.4f (%.4f %.4f)"%(sys.argv[1],x[1],x[2],x[3],x[0],AA[0],q[0]["D"],q[0]["u"],q[0]["u0"],q[0]["u1"],AA[1],q[1]["D"],q[1]["u"],q[1]["u0"],q[1]["u1"]))
print("%.0f s"%(time.time()-t0))
json.dump(out,open(sys.argv[2],"w"),indent=1)
