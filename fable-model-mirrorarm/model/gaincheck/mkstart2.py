import copy, json, os
H = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(H, "search_c2_U.json")))
r = S["best"]["row"]
a = copy.deepcopy(r)
a["dr"] = [[e, 1, v, ph, w] for e, h, v, ph, w in r["dr"]]
json.dump(dict(best=dict(row=a)), open(os.path.join(H, "start_U_1.json"), "w"))
b = copy.deepcopy(a)
b["len"] = [2 * r["len"][0], 495.0, 2 * r["len"][2]]
json.dump(dict(best=dict(row=b)), open(os.path.join(H, "start_U_05.json"), "w"))
print("ok")
