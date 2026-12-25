# -*- coding: utf-8 -*-
"""Reads t7_<ends>_99.json: the drain end in the steps before a failure.  Choking: the drain end draws the bias current J from fluid of density h(L).  Its speed is J / h(L); the
waves run with sqrt(K h).  Both are equal at h_c = (J^2 / K)^(1/3); below it no wave can run from the drain end into the cell, and q = J at x = L cannot be kept.  numpy only."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); J = 0.05975; K = 0.361032; hc = (J * J / K) ** (1 / 3)
print("critical density at the drain end for J = %.5f, K = %.4f: h_c = %.4f, speed there %.4f" % (J, K, hc, J / hc))
for ends in sys.argv[1:] or ["wave", "published"]:
    D = json.load(open(os.path.join(HERE, "t7_%s_99.json" % ends)))
    for b, r in enumerate(D["rows"]):
        p = D["prof"][b]
        if p is None:
            continue
        print("\n%s, contact %g, clock %.2f: density and speed at the last node, node before, and 5 and 20 nodes before the drain end" % (ends, r["R"], r["A"]))
        for t, h, q, P in p[-44::6] + [p[-1]]:
            h, q = np.array(h), np.array(q); u = q / h
            print("  t = %.3f: h %s   u %s   smallest density of the cell %.3f at node %d" % (t, " ".join("%.4f" % h[k] for k in (-1, -2, -6, -21)), " ".join("%+.4f" % u[k] for k in (-1, -2, -6, -21)), h.min(), h.argmin() + 1))
