import json, os, sys
os.environ["HA_DEVICE"] = "cpu"
REV = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(REV), "first"))
import rows_first as R1
f = os.path.join(REV, "t17_table.json"); json.dump(dict(A_n={"57.2": 0.009305}, sets=[["N", 57.2, "B"]], test_pairs={"0.5": 64, "0.25": 64}), open(f, "w"))
try:
    print("test_pairs 0.5 and 0.25 in the table of the first driver ->", R1.Table(f).tp)
except Exception as ex:
    print("test_pairs 0.5 and 0.25 in the table of the first driver ->", type(ex).__name__, ex)
json.dump(dict(A_n={"57.2": 0.009305, "65 law 0.5": 0.009862}, sets=[["N", 57.2, "B"]]), open(f, "w"))
try:
    print("A_n with the key 65 law 0.5 ->", R1.Table(f).An)
except Exception as ex:
    print("A_n with the key 65 law 0.5 ->", type(ex).__name__, ex)
os.remove(f)