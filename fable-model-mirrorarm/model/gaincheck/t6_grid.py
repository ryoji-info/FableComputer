import os; import json, warnings
warnings.filterwarnings("ignore")
from tdg import *
R = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "search_c2_W.json")))["best"]["row"]
a = DG([R], ne=(5, 4, 2), p=4, grade=0.8); b = DG([R], ne=(5, 4, 2), p=4, grade=("geo", 2, 16))
print(a.npp, b.npp, a.xe[0], b.xe[-1], np.round((a.xe[1:, 0] - a.xe[:-1, 0]) * LU, 1), np.round((b.xe[1:, 0] - b.xe[:-1, 0]) * LU, 1))
