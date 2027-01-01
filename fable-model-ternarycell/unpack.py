# -*- coding: utf-8 -*-
"""unpack.py -- make a working copy of this package with the stored files as plain .json, byte for byte.

    python unpack.py <folder>   write a working copy of the package into <folder> (a new or empty folder outside the
                                repository): every *.json.gz is unpacked to *.json, every other file is copied, and
                                each unpacked file is checked against STORED.sha256
    python unpack.py --check    check only: every file as stored against MANIFEST.sha256, and every *.json.gz, unpacked
                                in memory, against STORED.sha256; nothing is written. In a working copy (which has no
                                MANIFEST.sha256) it checks the plain .json files against STORED.sha256 instead

In the repository every .json file of the package (job files, settings, results, records, tables) is stored
gzip-compressed (README.md, "How the results are stored"). The codes, the check scripts and the recount read plain .json
files, so they are run in a working copy. The unpacked files are byte for byte the files of the plain package;
STORED.sha256 lists the SHA-256 of each. Files of other kinds (programs, documents, logs, the .npz files of stored rows, networks,
waves and texts) are copied as they are.

Standard library only (Python 3.8 or later).
"""
import gzip
import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read_list(name):
    rows = []
    with open(os.path.join(HERE, name), encoding="ascii") as h:
        for line in h:
            line = line.rstrip("\r\n")
            if line and not line.startswith("#"):
                rows.append((line[:64], line[66:]))
    return rows


def check_working_copy(stored):
    """A working copy made by this script: plain .json files, no MANIFEST.sha256."""
    bad = 0
    size = 0
    for want, rel in stored:
        p = os.path.join(HERE, rel.replace("/", os.sep))
        if not os.path.isfile(p):
            print("MISSING:", rel)
            bad += 1
            continue
        b = open(p, "rb").read()
        size += len(b)
        if sha(b) != want:
            print("DIFFERS from STORED.sha256:", rel)
            bad += 1
    print("This folder is a working copy (it has no MANIFEST.sha256): %d plain .json files (%.1f MB) checked against "
          "STORED.sha256" % (len(stored), size / 1048576.0))
    print("not equal or missing: %d" % bad)
    print("The files as stored in the repository are checked by running this command in the package itself.")
    return 1 if bad else 0


def check():
    bad = 0
    stored = read_list("STORED.sha256")
    if not os.path.isfile(os.path.join(HERE, "MANIFEST.sha256")):
        return check_working_copy(stored)
    manifest = read_list("MANIFEST.sha256")
    listed = set(rel for _, rel in manifest)
    for want, rel in manifest:
        p = os.path.join(HERE, rel.replace("/", os.sep))
        if not os.path.isfile(p):
            print("MISSING:", rel)
            bad += 1
        elif sha(open(p, "rb").read()) != want:
            print("DIFFERS from MANIFEST.sha256:", rel)
            bad += 1
    extra = 0
    for d, dirs, files in os.walk(HERE):
        dirs[:] = [x for x in dirs if x != "__pycache__"]
        for f in files:
            rel = os.path.relpath(os.path.join(d, f), HERE).replace("\\", "/")
            if rel not in listed and rel != "MANIFEST.sha256" and not f.endswith(".pyc"):
                print("NOT LISTED in MANIFEST.sha256:", rel)
                extra += 1
    size = 0
    for want, rel in stored:
        p = os.path.join(HERE, (rel + ".gz").replace("/", os.sep))
        if not os.path.isfile(p):
            print("MISSING:", rel + ".gz")
            bad += 1
            continue
        b = gzip.decompress(open(p, "rb").read())
        size += len(b)
        if sha(b) != want:
            print("DIFFERS from STORED.sha256:", rel)
            bad += 1
    print("%d files as stored checked against MANIFEST.sha256; %d gzipped files unpacked in memory (%.1f MB) and checked "
          "against STORED.sha256" % (len(manifest), len(stored), size / 1048576.0))
    print("not equal or missing: %d; files not listed: %d" % (bad, extra))
    return 1 if bad or extra else 0


def unpack(dst):
    dst = os.path.abspath(dst)
    here = os.path.normcase(HERE)
    if not os.path.isfile(os.path.join(HERE, "MANIFEST.sha256")):
        print("This folder is already a working copy (it has no MANIFEST.sha256); there is nothing to unpack.")
        return 2
    if os.path.normcase(dst) == here or os.path.normcase(dst).startswith(here + os.sep):
        print("Choose a folder outside this package (and outside the repository): the working copy holds the plain")
        print(".json files, which do not belong in the repository.")
        return 2
    if os.path.exists(dst) and os.listdir(dst):
        print("The folder is not empty:", dst)
        return 2
    want = dict((rel, s) for s, rel in read_list("STORED.sha256"))
    n_copy = n_gz = bad = 0
    size = 0
    for d, dirs, files in os.walk(HERE):
        dirs[:] = sorted(x for x in dirs if x != "__pycache__")
        for f in sorted(files):
            src = os.path.join(d, f)
            rel = os.path.relpath(src, HERE).replace("\\", "/")
            if f.endswith(".pyc") or rel == "MANIFEST.sha256":
                continue
            if rel.endswith(".json.gz"):
                plain = rel[:-3]
                b = gzip.decompress(open(src, "rb").read())
                if want.get(plain) != sha(b):
                    print("DIFFERS from STORED.sha256:", plain)
                    bad += 1
                out = os.path.join(dst, plain.replace("/", os.sep))
                os.makedirs(os.path.dirname(out), exist_ok=True)
                with open(out, "wb") as o:
                    o.write(b)
                n_gz += 1
                size += len(b)
            else:
                out = os.path.join(dst, rel.replace("/", os.sep))
                os.makedirs(os.path.dirname(out), exist_ok=True)
                shutil.copyfile(src, out)
                n_copy += 1
    missing = [p for p in want if not os.path.isfile(os.path.join(dst, p.replace("/", os.sep)))]
    for p in missing:
        print("MISSING in the package:", p + ".gz")
    print("working copy: %s" % dst)
    print("unpacked %d files (%.1f MB), each checked against STORED.sha256: %d differ, %d missing; copied %d other files"
          % (n_gz, size / 1048576.0, bad, len(missing), n_copy))
    return 1 if bad or missing else 0


def main():
    a = sys.argv[1:]
    if len(a) != 1 or a[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    if a[0] == "--check":
        return check()
    if a[0].startswith("--"):
        print(__doc__)
        return 2
    return unpack(a[0])


if __name__ == "__main__":
    sys.exit(main())
