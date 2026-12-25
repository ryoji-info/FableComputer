import os; import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cell3 as C, b_loaded as L, numpy as np
st, stack, c = L.cell(); s = C.Stack(*stack); print("K_S(1) %.5f t_S %.5f (1 - t_S)/K_S(1) = %.4f; X of the file %.6f; charge per potential of a 94.3-nm S gate, (1 - t_S)/K_S(1) x length = %.6f" % (s.KS1, s.tS, (1 - s.tS) / s.KS1, c["load"]["capacitance_in_model_units_X"], (1 - s.tS) / s.KS1 * 94.3 / C.LU))
d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "b_raw", "b3_law_G_loaded_574.npz")); print("m", d["m"], "cells", d["cells"], "seconds", d["seconds"])
import json; print(json.dumps(c["load"], indent=1)[:900])
