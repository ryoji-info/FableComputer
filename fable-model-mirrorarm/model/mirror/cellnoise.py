import os; import sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from par import *
th=THETA1/0.686
print("theta at 0.686 um", th, "MK1", MK1)
for lab,L in (("arm 415 nm",415.0),("arm 357 nm",sum(MAIN))):
    for N in (50,100,200,240):
        dx=L/LU/N
        for h in (0.5,1.0):
            mK=math.sqrt(h)*float(K_of(h,G_S))
            print(lab,N,"cells of %.2f nm, rest density %.1f: scatter of the density of one cell at noise 1: %.4f, noise 2: %.4f"%(L/N,h,math.sqrt(th/(mK*dx)),2*math.sqrt(th/(mK*dx))))
