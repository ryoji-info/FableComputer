import os; import json
G=lambda lc: round(169.75*2*lc/(150*686.0),4)
def D(A,ck,Si,So,ln,lc): return dict(A=A,clock=ck,Si=Si,So=So,len=ln,lc=lc,gc=G(lc),form="V")
d=os.path.dirname(os.path.abspath(__file__))
w=[]
for A in (0.155,0.168,0.180): w.append(dict(name="w1 rounded A %.3f"%A,design=D(A,{"T":1.0,"So":-0.115},[-0.5,1.0],[0.973,0.178],[261.1,64.9,114.8],319.2)))
for A in (0.145,0.155,0.165): w.append(dict(name="W1 base T only A %.3f"%A,design=D(A,{"T":1.0},[-0.5,1.0],[0.9,0.1],[260.0,60.0,110.0],300.0)))
r=[]
for A in (0.130,0.142,0.150): r.append(dict(name="r1 rounded A %.3f"%A,design=D(A,{"T":1.0},[-0.295,0.494],[0.469,-0.054],[240.5,67.2,97.4],212.5)))
for A in (0.135,0.145,0.155): r.append(dict(name="R1 base A %.3f"%A,design=D(A,{"T":1.0},[-0.3,0.5],[0.5,0.0],[240.0,60.0,105.0],250.0)))
json.dump(w,open(d+r"\seq_3w_in.json","w"),indent=1); json.dump(r,open(d+r"\seq_3r_in.json","w"),indent=1)
print(len(w),len(r))
