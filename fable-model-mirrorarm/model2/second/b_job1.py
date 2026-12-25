# -*- coding: utf-8 -*-
"""Stage B, one hold of the card with several steps; a step that would begin after the limit is left out.
usage (through with_gpu.py): b_job1.py <limit in s> <step> ...      steps: test | held | pump:<batch> | closed:<cell>:<law>[:<times the cells>]"""
import sys, time, traceback

T0 = time.time(); lim = float(sys.argv[1]); say = lambda s: print(time.strftime("[%H:%M:%S] ") + s, flush=True)
for s in sys.argv[2:]:
    if time.time() - T0 > lim:
        say("%s: left out, %.0f s gone" % (s, time.time() - T0)); continue
    t = time.time(); a = s.split(":", 1)
    try:
        if a[0] == "test":
            import b_test; b_test.card()
        elif a[0] == "held":
            import b_held; b_held.run()
        elif a[0] == "pump":
            import b_pump; b_pump.free(a[1]) if a[1] in b_pump.FREE else b_pump.go(a[1])
        elif a[0] == "shape":
            import b_shape; b_shape.go(a[1])
        elif a[0] == "diag":
            import b_diag; b_diag.go(a[1])
        elif a[0] == "closed":
            import b_closed; b_closed.go(a[1])
        else:
            say("unknown step " + s); continue
        say("%s: %.0f s" % (s, time.time() - t))
    except Exception:
        say("%s: FAILED" % s); traceback.print_exc(); sys.stderr.flush()
say("all steps done, %.0f s" % (time.time() - T0))
