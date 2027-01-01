# -*- coding: utf-8 -*-
"""data8.py: the text of the small network: the published Parts of the series as bytes; the last tenth of each is held out.
The texts themselves are not copied into this folder: only the file names, their SHA-256 and the cut are written down."""
import os
import hashlib
import numpy as np

_P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "part6", "sources", "parts")
FILES = [("Introduction", os.path.join(_P, "Fable-Computer-Introduction.txt")), ("Part I", os.path.join(_P, "Fable-Computer-Part-I.txt")),
         ("Part II", os.path.join(_P, "Fable-Computer-Part-II.txt")), ("Part III", os.path.join(_P, "Fable-Computer-Part-III.txt")),
         ("Part IV", os.path.join(_P, "Fable-Computer-Part-IV.txt")), ("Part V", os.path.join(_P, "Fable-Computer-Part-V.md")),
         ("Part VI", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "part6", "manuscript", "part6.md")), ("Part VII", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "part7", "manuscript", "part7.md"))]


def load():
    """-> list of dict(name, path, sha256, bytes, cut, train, held): held = the last tenth (from byte cut on)"""
    out = []
    for name, path in FILES:
        b = open(path, "rb").read()
        cut = len(b) - len(b) // 10
        a = np.frombuffer(b, dtype=np.uint8)
        out.append(dict(name=name, path=path, sha256=hashlib.sha256(b).hexdigest(), bytes=len(b), cut=cut, train=a[:cut], held=a[cut:]))
    return out


def windows(parts, T, per_part, which="held"):
    """evenly spaced windows of T + 1 bytes of the held-out tenths: list of (part index, first byte in the file)"""
    pos = []
    for i, p in enumerate(parts):
        a, n = (p["cut"], p["bytes"] - p["cut"]) if which == "held" else (0, p["cut"])
        room = n - (T + 1)
        if room < 0:
            continue
        k = min(per_part, room // (T + 1) + 1)
        for j in range(k):
            pos.append((i, a + (room * j // max(k - 1, 1) if k > 1 else room // 2)))
    return pos


def fetch(parts, pos, T):
    full = [np.concatenate((p["train"], p["held"])) for p in parts]
    return np.stack([full[i][s:s + T + 1] for i, s in pos]).astype(np.int64)


if __name__ == "__main__":
    ps = load()
    for p in ps:
        print("%-13s %7d bytes, trained on %7d, held out %6d, sha256 %s" % (p["name"], p["bytes"], p["cut"], p["bytes"] - p["cut"], p["sha256"][:16]))
    print("trained on", sum(p["cut"] for p in ps), "held out", sum(p["bytes"] - p["cut"] for p in ps))
    print(len(windows(ps, 256, 100)), "windows of 256 + 1 without overlap")
