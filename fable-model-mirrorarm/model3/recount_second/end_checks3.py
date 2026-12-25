# -*- coding: utf-8 -*-
"""Closing checks (rule 3 of the brief): both packages against the lists of hashes; no file of round 1's folder newer than 24 December 2026, 03:50 JST; no __pycache__ where I read or imported;
the row files still have the hashes with which they were counted; the frozen recount still has its hash.  -> printed (end_checks3.log)"""
import datetime, hashlib, json, os, re, time

P7 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
M3 = os.path.join(P7, "model3"); HERE = os.path.join(M3, "recount_second")
stamp = lambda t: datetime.datetime.fromtimestamp(t).strftime("%Y-%m-%d %H:%M:%S")
print(time.strftime("%Y-%m-%d %H:%M:%S"), "JST by the PC's clock")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


PK = (("Part VI", (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")), "part6_package_before.sha256"), ("Part V", (os.environ.get("DUALGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-dualgate")), "part5_package_before.sha256"))
for name, root, lst in PK:
    want = {}
    for l in open(os.path.join(M3, "common", lst), encoding="utf-8-sig"):
        if l.strip():
            a = re.match(r"\s*([0-9a-fA-F]{64})\s+(\d+)\s+(.+?)\s*$", l)
            assert a, l
            want[a.group(3).replace("/", "\\").lower()] = (a.group(1).lower(), int(a.group(2)))
    have = {os.path.relpath(os.path.join(d, f), root).lower(): os.path.join(d, f) for d, _, fs in os.walk(root) for f in fs}
    gone, new = sorted(set(want) - set(have)), sorted(set(have) - set(want))
    ch = sorted(x for x in set(want) & set(have) if (sha(have[x]), os.path.getsize(have[x])) != want[x])
    print("%s's package: %d files in the list, %d on the disk; missing %d, new %d, changed %d %s" % (name, len(want), len(have), len(gone), len(new), len(ch), (gone + new + ch)[:6] or ""))

lim = datetime.datetime(2026, 12, 24, 3, 50).timestamp()
f1 = [(os.path.getmtime(os.path.join(d, f)), os.path.join(d, f)) for d, _, fs in os.walk(os.path.join(P7, "model")) for f in fs]
late = [p for t, p in f1 if t > lim]
print("round 1's folder: %d files, newest %s; files newer than 24 December 2026, 03:50 JST: %d %s" % (len(f1), stamp(max(f1)[0]), len(late), late[:5] or ""))
f2 = [(os.path.getmtime(os.path.join(d, f)), os.path.join(d, f)) for d, _, fs in os.walk(os.path.join(P7, "model2", "second", "rows")) for f in fs]
print("round 2's rows of this code: %d files, newest %s" % (len(f2), stamp(max(f2)[0])))
start = datetime.datetime(2026, 12, 24, 19, 47).timestamp()
f3 = [p for d, _, fs in os.walk(os.path.join(M3, "second")) for f in fs for p in [os.path.join(d, f)] if os.path.getmtime(p) > start]
print("files of model3\\second newer than my start (19:47): %d %s" % (len(f3), f3[:5] or ""))
for r in (os.path.join(P7, "model"), PK[0][1], PK[1][1], os.path.join(M3, "second"), os.path.join(P7, "model2", "second"), os.path.join(P7, "model2", "recount_second"), HERE):
    c = [os.path.join(d, x) for d, ds, _ in os.walk(r) for x in ds if x == "__pycache__"]
    print("__pycache__ under %s: %d %s" % (r, len(c), c[:3] or ""))
j = json.load(open(os.path.join(HERE, "recount3_second.json"), encoding="utf-8"))
bad = []
for k, h in j["row_files"].items():
    p = os.path.join(P7, "model2", "second", "rows", k[9:]) if k.startswith("round 2: ") else os.path.join(M3, "second", "rows", k)
    if sha(p) != h:
        bad.append(k)
print("row files that were counted: %d, changed since: %d %s" % (len(j["row_files"]), len(bad), bad[:5] or ""))
print("recount3_second.json SHA-256", sha(os.path.join(HERE, "recount3_second.json")))
