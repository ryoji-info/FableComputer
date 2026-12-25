import os; import json
H=os.path.dirname(os.path.abspath(__file__))
q=json.load(open(H+r"\nr_Q2_in.json"))
for x in q:
    x["pairs"]=16
    x["scales"]=[2] if x["name"]=="QB0" else [1,2]
json.dump(q,open(H+r"\nr_Q3_in.json","w"),indent=1)
