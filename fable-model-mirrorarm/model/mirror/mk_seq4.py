import os; import json
g=round(169.75*2*250/(150*686.0),4)
def D(A,Si,So): return dict(A=A,clock={"T":1.0},Si=Si,So=So,len=[255.0,50.0,110.0],lc=250.0,gc=g,form="V")
d=os.path.dirname(os.path.abspath(__file__))
json.dump([dict(name="MC1",design=D(A,[-0.5,1.0],[1.0,0.1])) for A in (0.100,0.120,0.140,0.155,0.175)],open(d+r"\seq_4w_in.json","w"),indent=1)
json.dump([dict(name="MC2",design=D(A,[-0.3,0.5],[0.5,0.05])) for A in (0.110,0.130,0.150,0.165,0.185)],open(d+r"\seq_4r_in.json","w"),indent=1)
print(g)
