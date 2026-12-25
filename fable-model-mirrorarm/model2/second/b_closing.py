# -*- coding: utf-8 -*-
"""Stage B's copy of closing.py, writes b_logs\\b_closing.txt.  Closing checks (rule 3 of the brief): both packages against the hash lists; no file of round 1 newer than 24 December 2026, 03:50 JST; no __pycache__."""
import hashlib, os, re, time
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"); out = []; say = lambda s: (print(s), out.append(s))
for name, root in (("part6", (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate"))), ("part5", (os.environ.get("DUALGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-dualgate")))):
    L = {}
    for x in open(os.path.join(C, name + "_package_before.sha256"), encoding="utf-8-sig").read().splitlines():
        m = re.match(r"^\s*([0-9a-fA-F]{64})\s+(\d+)\s+(.+?)\s*$", x)
        if m:
            L[os.path.normcase(os.path.normpath(m.group(3)))] = (m.group(1).lower(), int(m.group(2)))
    have = {}
    for p, dd, ff in os.walk(root):
        for f in ff:
            q = os.path.join(p, f); have[os.path.normcase(os.path.normpath(os.path.relpath(q, root)))] = q
    pre = [k for k in L if k not in have]
    if pre and len(pre) == len(L):                                          # paths in the list may begin with the package's name
        L = {os.path.normcase(os.path.normpath(k.split(os.sep, 1)[1])): v for k, v in L.items()}
    miss = [k for k in L if k not in have]; new = [k for k in have if k not in L]; diff = [k for k, (h, n) in L.items() if k in have and (os.path.getsize(have[k]) != n or hashlib.sha256(open(have[k], "rb").read()).hexdigest() != h)]
    say("%s package: %d files in the list, %d files there; different %d, missing %d, new %d; folders __pycache__: %d" % (name, len(L), len(have), len(diff), len(miss), len(new), sum("__pycache__" in dd for p, dd, ff in os.walk(root)))); [say("   " + str(x[:5])) for x in (diff, miss, new) if x]
lim = time.mktime((2026, 12, 24, 3, 50, 0, 0, 0, -1)); n = 0; late = []
for p, dd, ff in os.walk(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model")):
    for f in ff:
        n += 1; t = os.path.getmtime(os.path.join(p, f))
        if t > lim:
            late.append((time.strftime("%d %H:%M:%S", time.localtime(t)), os.path.relpath(os.path.join(p, f), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model"))))
say("round 1 (part7\\model): %d files, newer than 24 December 2026 03:50 JST: %d" % (n, len(late))); [say("   " + str(x)) for x in late[:10]]
say("my folder: folders __pycache__: %d" % sum("__pycache__" in dd for p, dd, ff in os.walk(os.path.dirname(os.path.abspath(__file__)))))
say(time.strftime("checked %Y-%m-%d %H:%M:%S")); open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "b_logs", "b_closing.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
