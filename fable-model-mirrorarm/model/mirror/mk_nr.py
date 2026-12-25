import os; import json
d=os.path.dirname(os.path.abspath(__file__))
MAIN=[136.056,85.290,136.056]
ck=[0.060,0.100,0.140,0.180,0.240]
m0=lambda gc,lc: dict(clock={"T":1.0},Si=[-0.2,0.4],So=[0.0,0.0],len=MAIN,gc=gc,lc=lc,form="V")
json.dump([dict(name="M50",geom="mirror",design=m0(0.1650,50.0),clocks=ck,pairs=16,scales=[1]),dict(name="M220",geom="mirror",design=m0(0.7258,220.0),clocks=ck,pairs=16,scales=[1])],open(d+r"\nr_M_in.json","w"),indent=1)
c=json.load(open(d+r"\design_choice.json"))
L=[]
for x in c["designs"]:
    l=x["lengths_nm"]; b0,b1=x["levels"]["bit0"],x["levels"]["bit1"]
    L.append(dict(name=x["name"],geom="mirror",design=dict(clock={"T":1.0},Si=[b0["Si"],b1["Si"]],So=[b0["SoR"],b1["SoR"]],len=[l["inner_S"],l["gap"],l["outer_S"]],gc=x["contact"]["g_c"],lc=x["contact"]["l_c_nm"],form="V"),clocks=x["clocks"],pairs=16,scales=[1]))
json.dump(L,open(d+r"\nr_C_in.json","w"),indent=1)
q=lambda R,f: dict(R=R,form=f,Si=[-0.2,0.4])
json.dump([dict(name="QB0",geom="quarter",row=q(0.0,"P"),clocks=[0.120],pairs=48,scales=[1,2]),dict(name="QB150",geom="quarter",row=q(150.0,"P"),clocks=[0.400],pairs=48,scales=[1,2]),dict(name="QV150",geom="quarter",row=q(150.0,"V"),clocks=[0.400],pairs=48,scales=[1,2])],open(d+r"\nr_Q_in.json","w"),indent=1)
