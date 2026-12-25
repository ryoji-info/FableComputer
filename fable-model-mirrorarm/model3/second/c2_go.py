# -*- coding: utf-8 -*-
"""Runs steps of c2_analogue.py and c2_state.py one after the other inside one hold of the card; every part is stored when it is done; a part that would end after the limit is not begun.

through with_gpu.py:   c2_go.py <limit in s> <step> <step> ...
What is stored already is left out, so the same command goes on where the last job stopped.
Subagent "second, part 2" of round 3, 24 December 2026 (Claude Opus 5.6)."""
import sys
import time

import arms4 as A
import c2_analogue as Q
import c2_state as S


def main(limit, steps):
    t0 = time.time()
    for s in steps:
        m = S if S.mine(s) else Q
        while True:
            P = m.parts(s)                                                      # made anew after every part: what is stored is left out
            if not P:
                break
            name, need, f = P[0]; gone = time.time() - t0
            if gone + need > limit:
                A.say("%s: %.0f s gone, the part needs about %.0f s: left for the next job" % (name, gone, need)); return 0
            A.say("%s: %.0f s gone, about %.0f s" % (name, gone, need)); t = time.time(); f(); A.say("%s done in %.0f s" % (name, time.time() - t))
            if s in ("cases", "freeze") or s.startswith("freeze:"):
                break
    A.say("all steps done, %.0f s" % (time.time() - t0)); return 0


if __name__ == "__main__":
    sys.exit(main(float(sys.argv[1]), sys.argv[2:]))
