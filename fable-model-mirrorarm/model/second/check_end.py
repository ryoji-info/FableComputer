# -*- coding: utf-8 -*-
"""Closing checks: both packages against the lists of hashes from before the round, the first sitting's files of this folder, no __pycache__.  Reads only; writes logs\\check_end.md"""
import hashlib, os, re, time
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.environ.get("WORK_FOLDER", "."); C = os.path.join(W, "part7", "model", "common"); P = []


def sha(f):
    h = hashlib.sha256()
    with open(f, "rb") as q:
        for b in iter(lambda: q.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def listed(f):
    d = {}
    for l in open(f, encoding="utf-8-sig"):
        m = re.match(r"([0-9A-Fa-f]{64})\s+(\d+)\s+(.+?)\s*$", l)
        if m:
            d[m.group(3).replace("/", "\\")] = (m.group(1).lower(), int(m.group(2)))
    return d


def compare(label, root, ref, whole=True):
    now = {os.path.relpath(os.path.join(a, f), root) for a, _, fs in os.walk(root) for f in fs} if whole else set(ref)
    gone = [k for k in ref if not os.path.exists(os.path.join(root, k))]; new = sorted(now - set(ref)); other = [k for k in ref if k not in gone and (os.path.getsize(os.path.join(root, k)) != ref[k][1] or sha(os.path.join(root, k)) != ref[k][0])]
    P.append("- %s: %d files in the list, changed %d, missing %d, new %d%s" % (label, len(ref), len(other), len(gone), len(new), "".join("; %s: %s" % (t, ", ".join(v[:6])) for t, v in (("changed", other), ("missing", gone), ("new", new)) if v))); return other, gone, new


compare("Part VI's package against part6_package_before.sha256", os.path.join(W, "part6", "package", "fable-model-driftgate"), listed(os.path.join(C, "part6_package_before.sha256")))
compare("Part V's package against part5_package_before.sha256", os.path.join(W, "part5", "package", "fable-model-dualgate"), listed(os.path.join(C, "part5_package_before.sha256")))
compare("The first sitting's files of this folder against first_sitting.sha256 (notes.md is continued, so it must differ)", HERE, listed(os.path.join(HERE, "first_sitting.sha256")), whole=False)
pc = [os.path.join(a, d) for r in (os.path.join(W, "part6", "package", "fable-model-driftgate"), os.path.join(W, "part5", "package", "fable-model-dualgate"), os.path.join(W, "part7", "contact"), HERE) for a, ds, _ in os.walk(r) for d in ds if d == "__pycache__"]
P.append("- Folders named __pycache__ in both packages, in part7\\contact and in this folder: %d%s" % (len(pc), "" if not pc else " " + ", ".join(pc))); P.append("- Time of these checks: %s JST" % time.strftime("%H:%M:%S"))
t = "\n".join(P); print(t); open(os.path.join(HERE, "logs", "check_end.md"), "w", encoding="utf-8").write(t + "\n")
