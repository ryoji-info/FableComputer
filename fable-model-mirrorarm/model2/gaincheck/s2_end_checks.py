# -*- coding: utf-8 -*-
"""End checks (rule 3), second sitting; reads only.
(1) Both packages against the lists made before the work (hash, size, relative path): missing, new, changed files.
(2) Round 1's folder: any file with a modification time later than 24 December 2026, 03:50 JST?   Newest file.
(3) No __pycache__ in my own folder.
(4) SHA-256 and time of my result files -> s2_files.txt"""
import datetime
import hashlib
import os

W = os.environ.get("WORK_FOLDER", ".")
JST = datetime.timezone(datetime.timedelta(hours=9))


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


print("end checks", datetime.datetime.now(JST).strftime("%Y-%m-%d %H:%M:%S JST"))
for name, root, lst in (("Part VI's package", W + r"\part6\package\fable-model-driftgate", "part6_package_before.sha256"), ("Part V's package", W + r"\part5\package\fable-model-dualgate", "part5_package_before.sha256")):
    want = {}
    for line in open(os.path.join(W, "part7", "model2", "common", lst), encoding="utf-8-sig"):
        line = line.rstrip("\r\n")
        if not line.strip():
            continue
        h, size, rel = line.split(None, 2)
        want[rel.replace("/", "\\")] = (h.lower().rstrip(","), int(size.rstrip(",")))
    have = {}
    for d, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(d, f)
            have[os.path.relpath(p, root)] = p
    miss = [k for k in want if k not in have]
    new = [k for k in have if k not in want]
    changed = [k for k in want if k in have and (os.path.getsize(have[k]) != want[k][1] or sha(have[k]) != want[k][0])]
    print("%s: %d files in the list, %d now; missing %d, new %d, changed %d %s" % (name, len(want), len(have), len(miss), len(new), len(changed), (miss + new + changed)[:5]))
lim = datetime.datetime(2026, 12, 24, 3, 50, tzinfo=JST).timestamp()
n, late, newest = 0, [], (0, "")
for d, _, fs in os.walk(W + r"\part7\model"):
    for f in fs:
        p = os.path.join(d, f)
        t = os.path.getmtime(p)
        n += 1
        newest = max(newest, (t, p))
        if t > lim:
            late.append(p)
print("round 1's folder: %d files, %d later than 24 December 2026, 03:50 JST %s; newest %s of %s" % (n, len(late), late[:3], os.path.basename(newest[1]), datetime.datetime.fromtimestamp(newest[0], JST).strftime("%Y-%m-%d %H:%M:%S")))
me = os.path.dirname(os.path.abspath(__file__))
print("__pycache__ in my folder:", [d for d, _, _ in os.walk(me) if d.endswith("__pycache__")])
with open(os.path.join(me, "s2_files.txt"), "w", encoding="utf-8") as o:
    for f in sorted(os.listdir(me)):
        p = os.path.join(me, f)
        if os.path.isfile(p) and f not in ("s2_files.txt", "REPORT.md", "notes.md"):
            o.write("%s  %8d  %s  %s\n" % (sha(p), os.path.getsize(p), datetime.datetime.fromtimestamp(os.path.getmtime(p), JST).strftime("%m-%d %H:%M:%S"), f))
print("hashes of my files written to s2_files.txt")
