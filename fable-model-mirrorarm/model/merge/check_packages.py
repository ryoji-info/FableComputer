# My own closing check of round 1: both packages and the contact test against the
# lists of hashes made before the round; no __pycache__.  Reads only; prints.
import hashlib, os, time

W = os.environ.get("WORK_FOLDER", ".")
C = os.path.join(W, "part7", "model", "common")


def listed(path):
    rows = {}
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if not line.strip() or line.startswith("#"):
                continue
            h, size, rel = line.split(None, 2)
            rows[rel] = (h.upper(), int(size))
    return rows


def sha(path):
    m = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            m.update(block)
    return m.hexdigest().upper()


def compare(label, root, want, allow_new=False):
    have = {}
    for a, ds, fs in os.walk(root):
        for fn in fs:
            p = os.path.join(a, fn)
            have[os.path.relpath(p, root)] = p
    changed = [r for r in want if r in have and (os.path.getsize(have[r]) != want[r][1] or sha(have[r]) != want[r][0])]
    missing = [r for r in want if r not in have]
    new = [r for r in have if r not in want]
    print("%s: %d in the list, %d found, changed %d, missing %d, new %d" % (label, len(want), len(have), len(changed), len(missing), len(new)))
    for r in (changed + missing)[:10]:
        print("    !", r)
    if new and not allow_new:
        for r in new[:10]:
            print("    new:", r)
    return len(changed), len(missing), len(new)


p6 = os.path.join(W, "part6", "package", "fable-model-driftgate")
p5 = os.path.join(W, "part5", "package", "fable-model-dualgate")
compare("Part VI's package", p6, listed(os.path.join(C, "part6_package_before.sha256")))
compare("Part V's package", p5, listed(os.path.join(C, "part5_package_before.sha256")))
ct = os.path.join(W, "part7", "contact")
compare("The contact test (files of before 16:22 on 23 December)", ct, listed(os.path.join(C, "contact_before.sha256")), allow_new=True)
pc = [os.path.join(a, d) for r in (p6, p5, ct, os.path.join(W, "part7", "model")) for a, ds, _ in os.walk(r) for d in ds if d == "__pycache__"]
print("__pycache__ folders in the packages, the contact test and part7\\model: %d" % len(pc))
for p in pc[:10]:
    print("    ", p)
print("time:", time.strftime("%Y-%m-%d %H:%M:%S"))
