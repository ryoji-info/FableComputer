# -*- coding: utf-8 -*-
"""Do two ways of doing the same thing agree?  And how large is the effect of the state at the middle of the time step?  From the stored rows of the second code.  -> method_checks.json
Subagent "gap", 23 December 2026."""
import json, os
import analyse as A
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = {}
W, U = ("size 0", "size 1", "unequal"), ("speed 0", "speed 1")


def compare(name, S, k1, k2, designs=A.DESIGNS):
    w, u, g = [], [], []
    for d in designs:
        a, b = A.Q(S.get(k1), d), A.Q(S.get(k2), d)
        if a and b:
            w += [(100 * (a[q] / b[q] - 1), d, q) for q in W]; u += [(100 * (a[q] / b[q] - 1), d, q) for q in U]; g += [(a[q] - b[q], d, q) for q in ("phase 0", "phase 1", "angle")]
    if w:
        big = lambda v: max(v, key=lambda x: abs(x[0])); OUT[name] = dict(waves=big(w), speeds=big(u), phases=big(g), states=len(w) // 3)
        print("%-95s waves %+.2f %% (%s, %s), speeds %+.2f %% (%s, %s), phases %+.2f deg (%s, %s)" % ((name,) + big(w) + big(u) + big(g)))


for n in (240, 480):
    S = A.second(n)
    compare("%d: number alone, ghost current from the waves against from the speed" % n, S, ("outside/waves", "one", "outside", "-"), ("outside", "one", "outside", "-"))
    compare("%d: number and drain, the same" % n, S, ("outside/waves", "one", "end", "-"), ("outside", "one", "end", "-"))
    compare("%d: place alone, engine of this morning against the ghost cell at 2 H0 - h" % n, S, ("x0", "two", "outside", "start"), ("mirror", "two", "outside", "-"))
    compare("%d: place and drain, the same" % n, S, ("x0", "two", "end", "start"), ("mirror", "two", "end", "-"))
    compare("%d: place and number (density), the same" % n, S, ("x0", "one", "outside", "start"), ("mirror", "one", "outside", "-"))
    for num in ("two", "one", "pressure"):
        for dr in ("outside", "end"):
            compare("%d: state at the middle against the start of the step (%s, drain %s)" % (n, num, dr), S, ("x0", num, dr, "mid"), ("x0", num, dr, "start"))
json.dump(OUT, open(os.path.join(HERE, "method_checks.json"), "w"), indent=1)
