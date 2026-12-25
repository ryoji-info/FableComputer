# -*- coding: utf-8 -*-
"""How much the form of the viscous force at a density step (dP/dx as in Part VI, or (1/m) d(m P)/dx, which is a pure loss) changes the answers to the clock without drift; and how much the noise ratios
depend on the quantity that is read (reference subagent, 23 December 2026)."""
import os; import sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lin_cell import *
Zs = np.array(CONTACTS)/ZU
o = {}
for p in (False, True):
    for s in (-0.20, 0.40):
        o[p, s] = Cell(s, 0.0, 16, 1.0, p).answer(1j*W0, Zs, "half")[0][:, 0]
a = {p: abs(o[p, 0.40]-o[p, -0.20]) for p in (False, True)}
print("R", CONTACTS)
print("bit 0, passive over model size", np.round(abs(o[True,-0.20])/abs(o[False,-0.20]), 4), "phase", np.round(np.degrees(np.angle(o[True,-0.20]/o[False,-0.20])), 2))
print("bit 1, passive over model size", np.round(abs(o[True,0.40])/abs(o[False,0.40]), 4), "phase", np.round(np.degrees(np.angle(o[True,0.40]/o[False,0.40])), 2))
print("unequal bits, passive over model", np.round(a[True]/a[False], 4))
print("what is left at R over R = 0: model", np.round(a[False]/a[False][0], 4), "passive", np.round(a[True]/a[True][0], 4))
json.dump(dict(contacts=CONTACTS, bit0_size=(abs(o[True,-0.20])/abs(o[False,-0.20])).tolist(), bit1_size=(abs(o[True,0.40])/abs(o[False,0.40])).tolist(), unequal=(a[True]/a[False]).tolist(), left_model=(a[False]/a[False][0]).tolist(), left_passive=(a[True]/a[True][0]).tolist()), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lin_passive.json'),'w'), indent=1)
f = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'noise_fdt.json')))["sigma"]
b = lambda k: np.sqrt(0.5*(np.array(f["-0.20"]["pres"][k])**2+np.array(f["+0.40"]["pres"][k])**2))
print("terminal over wave, bits", np.round(b("terminal")/b("wave"), 4), "ratios over R=0: wave", np.round(b("wave")/b("wave")[0], 4), "terminal", np.round(b("terminal")/b("terminal")[0], 4))
bd = lambda k: np.sqrt(0.5*(np.array(f["-0.20"]["dens"][k])**2+np.array(f["+0.40"]["dens"][k])**2))
print("dens reading of the contact law in the noise: over pres", np.round(bd("wave")/b("wave"), 4))
