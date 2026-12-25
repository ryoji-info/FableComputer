# -*- coding: utf-8 -*-
"""Closing checks (rule 3 of the brief): both packages against the hash lists of round 3; no file of round 1 newer than 24 December 2026, 03:50 JST; no __pycache__;
round 2's folder of this code and the contact test untouched since the start of this subagent (11:01 JST).  After round 2's closing.py; writes logs\\closing.txt."""
import hashlib, os, re, time
P7 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); COMMON = os.path.join(P7, "model3", "common"); ME = os.path.dirname(os.path.abspath(__file__)); out = []; say = lambda s: (print(s), out.append(s))
for name, root in (("part6", (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate"))), ("part5", (os.environ.get("DUALGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-dualgate")))):
    L = {}
    for x in open(os.path.join(COMMON, name + "_package_before.sha256"), encoding="utf-8-sig").read().splitlines():
        m = re.match(r"^\s*([0-9a-fA-F]{64})\s+(\d+)\s+(.+?)\s*$", x)
        if m:
            L[os.path.normcase(os.path.normpath(m.group(3)))] = (m.group(1).lower(), int(m.group(2)))
    have = {os.path.normcase(os.path.normpath(os.path.relpath(os.path.join(p, f), root))): os.path.join(p, f) for p, dd, ff in os.walk(root) for f in ff}
    miss = [k for k in L if k not in have]; new = [k for k in have if k not in L]; diff = [k for k, (h, n) in L.items() if k in have and (os.path.getsize(have[k]) != n or hashlib.sha256(open(have[k], "rb").read()).hexdigest() != h)]
    say("%s package: %d files in the list, %d files there; different %d, missing %d, new %d; folders __pycache__: %d" % (name, len(L), len(have), len(diff), len(miss), len(new), sum("__pycache__" in dd for p, dd, ff in os.walk(root)))); [say("   " + str(x[:5])) for x in (diff, miss, new) if x]


def newer(root, lim, what, skip=()):
    n = 0; late = []
    for p, dd, ff in os.walk(root):
        for f in ff:
            n += 1; t = os.path.getmtime(os.path.join(p, f))
            if t > lim and f not in skip:
                late.append((time.strftime("%d %H:%M:%S", time.localtime(t)), os.path.relpath(os.path.join(p, f), root)))
    say("%s: %d files, newer than %s: %d" % (what, n, time.strftime("%d %B %Y %H:%M JST", time.localtime(lim)), len(late))); [say("   " + str(x)) for x in late[:10]]


at = lambda h, m: time.mktime((2026, 12, 24, h, m, 0, 0, 0, -1))
newer(os.path.join(P7, "model"), at(3, 50), "round 1 (part7\\model)")
newer(os.path.join(P7, "model2", "second"), at(11, 1), "round 2, this code (part7\\model2\\second)")
newer(os.path.join(P7, "model2", "common"), at(11, 1), "round 2, common files without the lock's state files (part7\\model2\\common)", ("gpu.lock", "gpu.last"))
newer(os.path.join(P7, "contact"), at(11, 1), "contact test (part7\\contact)")
say("folders __pycache__: my folder %d, round 2's folder of this code %d, contact test %d" % tuple(sum("__pycache__" in dd for p, dd, ff in os.walk(r)) for r in (ME, os.path.join(P7, "model2", "second"), os.path.join(P7, "contact"))))
say(time.strftime("checked %Y-%m-%d %H:%M:%S")); open(os.path.join(ME, "logs", "closing.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
