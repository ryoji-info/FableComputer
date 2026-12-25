import os; import json
H = os.path.dirname(os.path.abspath(__file__))
json.dump(dict(best=dict(row=dict(stack=[50.84297184441983, 5.787586832655514, 65.76085619195831], len=[334.16589552584645, 219.60086715236585, 40.5], lev={"T": 0.26723793759161807, "Si": 0.0, "So": 0.0}, dr=[["Si", 2, 0.25, 0.0, "win"]]))), open(H + r"\start_free.json", "w"))
