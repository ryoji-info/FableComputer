# -*- coding: utf-8 -*-
"""End checks (rule 3 of the brief): both packages against the lists of hashes made before round 2; no file of round 1's folder newer than 24 December 2026, 03:50 JST; no __pycache__ in the folders used;
the row files and raw files of the second code still have the hashes that check_rows.py found.   -> end_checks.log (printed)"""
import datetime, hashlib, json, os, re, time

M2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); print(time.strftime("%Y-%m-%d %H:%M:%S"), "JST by the PC's clock")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


for name, root, lst in (("Part VI", (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")), "part6_package_before.sha256"), ("Part V", (os.environ.get("DUALGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-dualgate")), "part5_package_before.sha256")):
    want = {}
    for l in open(os.path.join(M2, "common", lst), encoding="utf-8-sig"):
        if l.strip():
            a = re.match(r"\s*([0-9a-fA-F]{64})\s+(\d+)\s+(.+?)\s*$", l); assert a, l; want[a.group(3).replace("/", "\\").lower()] = (a.group(1).lower(), int(a.group(2)))
    have = {}
    for d, _, fs in os.walk(root):
        for f in fs: p = os.path.join(d, f); have[os.path.relpath(p, root).lower()] = p
    k = set(want); pre = os.path.basename(root).lower() + "\\"
    if not k & set(have) and all(x.startswith(pre) for x in k): want = {x[len(pre):]: v for x, v in want.items()}
    gone = sorted(set(want) - set(have)); new = sorted(set(have) - set(want)); ch = sorted(x for x in set(want) & set(have) if (sha(have[x]), os.path.getsize(have[x])) != want[x]); print("%s's package: %d files in the list, %d on the disk; missing %d, new %d, changed %d %s" % (name, len(want), len(have), len(gone), len(new), len(ch), (gone + new + ch)[:6] or ""))
lim = datetime.datetime(2026, 12, 24, 3, 50).timestamp(); n = 0; late = []; top = (0, "")
for d, _, fs in os.walk(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model")):
    for f in fs:
        p = os.path.join(d, f); t = os.path.getmtime(p); n += 1; top = max(top, (t, p)); (t > lim) and late.append(p)
print("round 1's folder: %d files, newest %s; files newer than 03:50 JST: %d %s" % (n, datetime.datetime.fromtimestamp(top[0]).strftime("%Y-%m-%d %H:%M:%S"), len(late), late[:5] or ""))
for r in (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "contact"), (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")), (os.environ.get("DUALGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-dualgate")), os.path.join(M2, "second"), os.path.join(M2, "recount_second"), os.path.join(M2, "design"), os.path.join(M2, "common")):
    c = [os.path.join(d, x) for d, ds, _ in os.walk(r) for x in ds if x == "__pycache__"]; print("__pycache__ under %s: %d %s" % (r, len(c), c[:3] or ""))
f = os.path.join(M2, "second", "hashes.json"); h = json.load(open(f, encoding="utf-8")); flat = {}


def walk(x, key=""):
    if isinstance(x, dict):
        if "sha256" in x and isinstance(x["sha256"], str): flat[key] = x["sha256"]
        else: [walk(v, k) for k, v in x.items()]
    elif isinstance(x, list): [walk(v, v.get("file", v.get("name", str(i))) if isinstance(v, dict) else str(i)) for i, v in enumerate(x)]
    elif isinstance(x, str) and re.fullmatch(r"[0-9a-f]{64}", x): flat[key] = x


walk(h); ok = bad = 0; no = []
for k, v in flat.items():
    p = os.path.join(M2, "second", k.replace("/", "\\"))
    if os.path.isfile(p):
        if sha(p) == v: ok += 1
        else: bad += 1; no.append(k)
print("files of the second code against its own hashes.json: %d entries, %d equal, %d changed since then %s" % (len(flat), ok, bad, no[:12]))
