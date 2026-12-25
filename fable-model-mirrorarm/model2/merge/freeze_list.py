# My own closing step of round 2: a list of SHA-256, size and time of every file of
# part7\model2 (without the lock of the graphics card and without this list itself),
# and the count of __pycache__ folders.  Reads only; writes model2\merge\model2_files.sha256.
import hashlib, os, time

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "merge", "model2_files.sha256")
SKIP = {os.path.join("common", "gpu.lock"), os.path.join("merge", "model2_files.sha256")}


def sha(path):
    m = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            m.update(block)
    return m.hexdigest().upper()


rows = []
total = 0
pyc = 0
for a, ds, fs in os.walk(ROOT):
    pyc += sum(1 for d in ds if d == "__pycache__")
    for fn in fs:
        p = os.path.join(a, fn)
        rel = os.path.relpath(p, ROOT)
        if rel in SKIP:
            continue
        st = os.stat(p)
        total += st.st_size
        rows.append((rel, st.st_size, time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime)), sha(p)))
rows.sort()
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write("# part7\\model2 at the end of round 2: SHA-256, bytes, time (JST), path\n")
    f.write("# made %s\n" % time.strftime("%Y-%m-%d %H:%M:%S"))
    for rel, size, t, h in rows:
        f.write("%s %d %s %s\n" % (h, size, t, rel.replace("\\", "/")))
newest = max(rows, key=lambda r: r[2])
print("files: %d, bytes: %d, newest: %s  %s" % (len(rows), total, newest[2], newest[0]))
print("__pycache__ folders in part7\\model2: %d" % pyc)
print("list:", OUT, "SHA-256", sha(OUT))
print("time:", time.strftime("%Y-%m-%d %H:%M:%S"))
