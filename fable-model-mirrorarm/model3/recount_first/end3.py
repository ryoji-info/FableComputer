# -*- coding: utf-8 -*-
"""end3.py - the end checks of rule 3. Reads only (writes end3.json in my own folder).
Both packages against the lists in model3\\common; round 1's folder: no file later than 24 December 2026, 03:50 JST; the folders that I read (round 2's first and
recount_first, round 3's first): no __pycache__; the driver's row files and result files still have the hashes that I counted from; my own frozen files too."""
import datetime
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.environ.get("WORK_FOLDER", ".")
JST = datetime.timezone(datetime.timedelta(hours=9))
good = True
text = []


def say(s):
    print(s)
    text.append("- " + s)


def sha(p):
    with open(p, "rb") as fh:
        b = fh.read()
    return hashlib.sha256(b).hexdigest(), len(b)


def walk(root):
    for d, _, fs in os.walk(root):
        for f in fs:
            yield os.path.relpath(os.path.join(d, f), root).replace("\\", "/"), os.path.join(d, f)


for part, root, lst in (("Part VI's package", r"part6\package\fable-model-driftgate", "part6_package_before.sha256"), ("Part V's package", r"part5\package\fable-model-dualgate", "part5_package_before.sha256")):
    want = {}
    for line in open(os.path.join(W, "part7", "model3", "common", lst), encoding="utf-8-sig"):
        if line.strip():
            h, size, rel = line.strip().split(None, 2)
            want[rel.replace("\\", "/")] = (h.lower(), int(size))
    have = {rel: sha(p) for rel, p in walk(os.path.join(W, root))}
    changed = sorted(k for k in want if k in have and have[k] != want[k])
    missing, new = sorted(set(want) - set(have)), sorted(set(have) - set(want))
    say("%s: %d files in the list, %d on disk; changed %d, missing %d, new %d.%s" % (part, len(want), len(have), len(changed), len(missing), len(new), " " + str((changed, missing, new)) if changed or missing or new else ""))
    good &= not (changed or missing or new)
limit = datetime.datetime(2026, 12, 24, 3, 50, tzinfo=JST).timestamp()
t = sorted((os.path.getmtime(p), rel) for rel, p in walk(os.path.join(W, "part7", "model")))
late = [r for m, r in t if m > limit]
say("Round 1's folder: %s files, the newest from %s JST (`%s`). Later than 03:50 JST: %s." % ("{:,}".format(len(t)), datetime.datetime.fromtimestamp(t[-1][0], JST).strftime("%d %B %Y, %H:%M:%S"), t[-1][1], late or "none"))
good &= not late
n = {r: sum(os.path.basename(d) == "__pycache__" for d, _, _ in os.walk(os.path.join(W, r))) for r in (r"part7\model", r"part7\model2\first", r"part7\model2\recount_first", r"part7\model3\first", r"part7\model3\recount_first",
                                                                                                        r"part6\package\fable-model-driftgate", r"part5\package\fable-model-dualgate")}
say("No `__pycache__` in both packages, round 1's folder, round 2's `first` and `recount_first`, round 3's `first` and this folder." if not any(n.values()) else "`__pycache__` found: %s" % n)
good &= not any(n.values())
M = json.load(open(os.path.join(HERE, "recount3_first.json"), encoding="utf-8"))
F = os.path.join(W, "part7", "model3", "first")
R2 = os.path.join(W, "part7", "model2", "first", "rows")
bad = []
for f, h in M["files_read"].items():
    p = [q for q in (os.path.join(F, "rows", f), os.path.join(F, "c2_rows", f), os.path.join(F, f)) if os.path.exists(q)] if not (f.startswith(("tune_A", "test_A"))) else [os.path.join(R2, f)]
    if len(p) != 1 or sha(p[0])[0] != h:
        bad.append(f)
for f, h in (("result3_first.json", "09f39d30dded7d54964d63845360e21680573898e9d5d44358aea45e5ddd17b3"), ("c2_result3_first.json", "aadc9704c3d5c2e9c71b9b74aad42ccce26eb8a78cf62d2d7f9487693c6c494e")):
    if sha(os.path.join(F, f))[0] != h:
        bad.append(f)
own = sha(os.path.join(HERE, "recount3_first.json"))[0] == "460e6a00347122d7b7db190c47d46cf641019a8b66257261d41ff3e03650bbba"
say("The %d files that I counted from and the driver's two result files still have the hashes of my count%s. `recount3_first.json` still has the hash of section 3: %s." % (len(M["files_read"]), "" if not bad else ", except " + str(bad), "yes" if own else "NO"))
good &= own and not bad
now = datetime.datetime.now(JST).strftime("%H:%M:%S")
print("all as it should be:", good, now)
json.dump(dict(good=bool(good), time=now, text="`end3.py`, %s JST (`end3.log`): %s\n\n" % (now, "everything as it should be." if good else "NOT everything as it should be.") + "\n".join(text)), open(os.path.join(HERE, "end3.json"), "w", encoding="utf-8"), indent=1)
