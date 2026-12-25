import os; import json
H=os.path.dirname(os.path.abspath(__file__))
c={x["name"]:x for x in json.load(open(H+r"\nr_C2_in.json",encoding="utf-8-sig"))}
m={x["name"]:x for x in json.load(open(H+r"\nr_M2_in.json",encoding="utf-8-sig"))}
def mk(x,name,clocks,**kw):
    d=dict(x["design"],**kw)
    return dict(name=name,geom="mirror",design=d,clocks=clocks,pairs=8,scales=[2])
json.dump([mk(c["MC1"],"MC1",[0.12,0.14]),mk(c["MC2"],"MC2",[0.165]),mk(c["MC1"],"MC3",[0.165],Si=[-0.3,1.0])],open(H+r"\nr_FC_in.json","w"),indent=1)
json.dump([mk(m["M50"],"M50",[0.14]),mk(m["M220"],"M220",[0.14])],open(H+r"\nr_FM_in.json","w"),indent=1)
