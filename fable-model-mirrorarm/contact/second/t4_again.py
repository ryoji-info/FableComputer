# -*- coding: utf-8 -*-
"""T4 ran before the last change of contact_second.py (09:28, an option for the faster step).  Here its balance on 240 grid cells runs again with the final module: is every number the same?
usage: python t4_again.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); fn = os.path.join(HERE, "t4_power.py")
sys.argv = [fn, "240"]; src = open(fn, encoding="utf-8").read(); assert src.count('"t4.json"') == 1
exec(compile(src.replace('"t4.json"', '"t4_again.json"'), fn, "exec"), dict(__name__="t4_again", __file__=fn))
a = [r for r in json.load(open(os.path.join(HERE, "raw", "t4.json"), encoding="utf-8")) if r["cells"] == 240]; b = json.load(open(os.path.join(HERE, "raw", "t4_again.json"), encoding="utf-8"))
print("\nT4 on 240 grid cells again: %d states; largest change of any of the numbers, as a fraction of the power fed in: %.1e" % (
    len(b), max(abs(x[k] - y[k]) / abs(x["G"]) for x, y in zip(a, b) for k in ("G", "friction", "viscous", "viscous_end", "contact_loss", "F", "M"))))
