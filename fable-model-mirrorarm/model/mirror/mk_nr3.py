import os; import json
H=os.path.dirname(os.path.abspath(__file__))
x=[q for q in json.load(open(H+r"\nr_FC_in.json")) if q["name"]=="MC3"][0]
x.update(clocks=[0.14,0.165],pairs=8,scales=[1])
json.dump([x],open(H+r"\nr_3_in.json","w"),indent=1)
