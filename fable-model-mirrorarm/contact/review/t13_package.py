"""Review, test 13: Part VI's package against common/package_before.sha256 (hash, size, relative path), and a look for __pycache__ folders and new files."""
import hashlib, os, sys, time
PACK = (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")); LIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common", "package_before.sha256")
want = {}
for l in open(LIST, encoding="utf-8-sig"):
    p = l.strip().split(None, 2)
    if len(p) == 3:
        want[p[2].replace("\\", "/")] = (p[0].lower(), int(p[1]))
have = {}; cache = []
for d, sub, fs in os.walk(PACK):
    if "__pycache__" in sub:
        cache.append(os.path.join(d, "__pycache__"))
    for f in fs:
        q = os.path.join(d, f); have[os.path.relpath(q, PACK).replace("\\", "/")] = q
miss, new, diff = [k for k in want if k not in have], [k for k in have if k not in want], []
for k, (h, s) in want.items():
    if k in have:
        x = hashlib.sha256(open(have[k], "rb").read()).hexdigest()
        if x != h or os.path.getsize(have[k]) != s:
            diff.append(k)
print(time.strftime("%H:%M:%S"), "files in the list %d, in the package %d; missing %s; new %s; changed %s; __pycache__ folders %s" % (len(want), len(have), miss[:5] or 0, new[:5] or 0, diff[:5] or 0, cache or "none"))