# -*- coding: utf-8 -*-
"""compare_json.py -- sets two .json files beside each other, number by number (standard library only).

usage:   python recount/compare_json.py <stored.json[.gz][:place]> <new.json[.gz][:place]>
A file may be plain or gzip-compressed, as the package keeps it in the repository.  A place names a part of the file, for
example results.0 (the first entry of the list "results").  Keys that hold times, run times, command lines or lists of files
are left out.  Prints how many numbers were compared, how many differ and the largest difference; exit code 1 if a number
differs by more than one part in a million, if a text differs or if the files are laid out differently.
"""
import gzip
import json
import re
import sys

SKIP = {"time", "seconds", "argv", "written", "made", "finished", "files", "files_read", "row_files", "files_used"}


def part(name):
    m = re.match(r"^(.*?\.json(?:\.gz)?)(?::(.*))?$", name)
    if not m:
        sys.exit("not a .json file: " + name)
    path, place = m.group(1), m.group(2)
    with (gzip.open if path.endswith(".gz") else open)(path, "rb") as f:
        x = json.loads(f.read().decode("utf-8"))
    for k in place.split(".") if place else []:
        x = x[int(k)] if isinstance(x, list) else x[k]
    return x


def walk(a, b, r, where=""):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted((set(a) | set(b)) - SKIP):
            if k in a and k in b:
                walk(a[k], b[k], r, where + "." + str(k))
            else:
                r["layout"].append(where + "." + str(k))
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, r, "%s[%d]" % (where, i))
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) and not isinstance(b, bool):
        d = abs(a - b)
        r["numbers"] += 1
        r["different"] += d > 0
        r["far"] += d > 1e-6 * max(abs(a), 1e-6)
        if d > r["largest"]:
            r["largest"], r["at"] = d, where
    elif a != b:
        r["layout"].append(where)


if len(sys.argv) != 3:
    sys.exit(__doc__)
res = dict(numbers=0, different=0, far=0, largest=0.0, at="", layout=[])
walk(part(sys.argv[1]), part(sys.argv[2]), res)
print("%d numbers compared, %d not equal to the last bit, largest difference %.1e%s; places with another text or layout: %d %s" % (
    res["numbers"], res["different"], res["largest"], " at " + res["at"] if res["at"] else "", len(res["layout"]), ", ".join(res["layout"][:8])))
sys.exit(1 if res["far"] or res["layout"] or not res["numbers"] else 0)
