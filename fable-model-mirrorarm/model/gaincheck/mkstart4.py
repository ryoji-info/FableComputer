import os; import json
H = os.path.dirname(os.path.abspath(__file__))
json.dump(dict(best=dict(row=dict(stack=[28, 6, 50], len=[339.50314133528735, 201.97824595939963, 57.79712706354892], lev={"T": 0.224178726536608}, form="V", dr=[["So", 2, 0.3512137769964725, 0.0, "cw"]]))), open(H + r"\runB.json", "w"))
