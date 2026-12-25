import os; import sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import dlaw, dtime
from par import *
A=0.0005
t=time.time()
rows=[dict(A=A,form="P",J=J,R=R,Si=0.0) for J in (0.002,0.05975) for R in (0.0,57.2,150.0)]
rows+= [dict(x,A=0.0) for x in rows]
o=dtime.held(rows,N=40,nslot=1,fric="p",t_pre=40.0)
n=len(rows)//2
z=(o["Z"][:n]-o["Z"][n:])/A
for i in range(n):
    ref=complex(dlaw.Drift("dirac",rows[i]["J"],0.0,"p",dx=0.001).answer(1j*W0,rows[i]["R"]/ZU)[0])
    print("J %.5f R %5.1f: time %s linear %.4f at %.1f deg; phases in time %s"%(rows[i]["J"],rows[i]["R"],np.round(abs(z[i]),4),abs(ref),np.degrees(np.angle(ref)),np.round(np.degrees(np.angle(z[i])),1)))
print("%.0f s, npp %d"%(time.time()-t,o["npp"]))
