import os; import json
H=os.path.dirname(os.path.abspath(__file__))
s=open(H+r"\lossgrid2.py",encoding="utf-8-sig").read().replace("\r\n","\n")
a='       "M220 0.100":'
assert a in s
s=s.replace(a,'       "MC3 0.140": (mc([-0.3, 1.0], [1.0, 0.1]), 0.140), "MC3 0.165": (mc([-0.3, 1.0], [1.0, 0.1]), 0.165), "MC4 0.140": (mc([-0.2, 1.0], [1.0, 0.1]), 0.140), "MC4 0.165": (mc([-0.2, 1.0], [1.0, 0.1]), 0.165),\n'+a)
open(H+r"\lossgrid3.py","w",encoding="utf-8").write(s)
q=json.load(open(H+r"\seq_4w.json"))["rows"][0]["design"]
L=[]
for n,si in (("MC3",[-0.3,1.0]),("MC4",[-0.2,1.0])):
    for A in (0.120,0.140,0.165):
        L.append(dict(name="%s %.3f"%(n,A),design=dict(q,Si=si,So=[1.0,0.1],A=A)))
json.dump(L,open(H+r"\seq_5_in.json","w"),indent=1)
print(q); print(len(L))
