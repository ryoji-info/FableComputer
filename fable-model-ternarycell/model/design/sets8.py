# -*- coding: utf-8 -*-
"""sets8.py (lane design, Part VIII round 1): the sets of PLAN8 Section 2 for the design program: trits, inputs, level sets and clock factors of every arm row.  No run here.

Random numbers: numpy PCG64 seeded with the list [20261227, set number, kind number (0 tuning, 1 test), group].
Order of the draws in a group: trits (16, or 16 x 16 for swapped weights), then inputs (16 cells x 16 slots), then (set U) eps (16 cells x 2 arms).
Slot 0: g = +1, levels of slot 1, not counted.
Zero cells: resident: alternate in the order in which they occur, first zero-high; swapped: zero-high if (cell number + slot number) is even.  Cells are numbered 1 to 16, slots 1 to 16."""
import numpy as np

SETS = {"R-SG-85": 1, "R-SG-40": 2, "R-OO-85": 3, "R-OO-40": 4, "U-85": 5, "U-40": 6, "S-SG-85": 7, "S-SG-40": 8, "B2-SG-85": 9, "B2-SG-40": 10, "A8-85": 11, "A8-40": 12, "B2-OO-85": 13, "B2-OO-40": 14}
EPS, PEPS = np.array([-0.02, -0.01, 0.0, 0.01, 0.02]), np.array([1, 4, 6, 4, 1]) / 16.0
NS = 17


def fr(name):
    return 0.85 if name.endswith("85") else 0.40


def draw(name, test, group, tab=None):
    """dict: t [16, 17] trits, q [16, 17] value of the input, g [16, 17] clock factor, hi [16, 2, 17] 1 where the arm (P, N) is at H, eps [16, 2].  tab: dict(g1, g2, G) for the sets B2 and A8"""
    rng = np.random.Generator(np.random.PCG64([20261227, SETS[name], int(test), group]))
    typ = name[:-3]
    sw = typ == "S-SG"
    t = np.empty((16, NS), int)
    t[:, 1:] = rng.integers(-1, 2, (16, 16)) if sw else rng.integers(-1, 2, 16)[:, None]
    if typ in ("R-SG", "U", "S-SG"):
        q = 2 * rng.integers(0, 2, (16, 16)) - 1
        g = q.astype(float)
    elif typ == "R-OO":
        q = rng.integers(0, 2, (16, 16))
        g = q.astype(float)
    elif typ == "B2-SG":
        q = np.array([-3, -1, 1, 3])[rng.integers(0, 4, (16, 16))]
        g = np.sign(q) * np.where(abs(q) == 1, tab["g1"], 1.0)
    elif typ == "B2-OO":
        q = rng.integers(0, 4, (16, 16))
        g = np.array([0.0, tab["g1"], tab["g2"], 1.0])[q]
    elif typ == "A8":
        q = (2.0 * rng.integers(0, 256, (16, 16)) - 255) / 255
        g = np.sign(q) * tab["G"](np.abs(q))
    eps = rng.choice(EPS, (16, 2), p=PEPS) if typ == "U" else np.zeros((16, 2))
    t[:, 0] = t[:, 1]
    q = np.concatenate([np.ones((16, 1), q.dtype), q], 1)
    g = np.concatenate([np.ones((16, 1)), g], 1)
    cell, slot = np.arange(1, 17)[:, None], np.r_[1, np.arange(1, NS)][None]
    if sw:
        zh = (cell + slot) % 2 == 0
    else:
        z = t[:, 1] == 0
        zh = np.repeat(((np.cumsum(z) - 1) % 2 == 0)[:, None], NS, 1)
    hi = np.stack([np.where(t == 1, 1, np.where(t == -1, 0, zh)), np.where(t == 1, 0, np.where(t == -1, 1, zh))], 1)
    return dict(t=t, q=q, g=g, hi=hi, eps=eps)


if __name__ == "__main__":
    d = draw("R-SG-85", 1, 0)
    print("trits", d["t"][:, 1], "\nhi P", d["hi"][:, 0, 1], "\nhi N", d["hi"][:, 1, 1], "\ng of cell 1", d["g"][0])
    n = np.array([np.bincount(draw("U-85", 1, k)["t"][:, 1] + 1, minlength=3) for k in range(500)]).sum(0)
    e = np.concatenate([draw("U-85", 1, k)["eps"].ravel() for k in range(500)])
    print("shares of trits", n / n.sum(), " eps: mean %.5f, standard deviation %.5f" % (e.mean(), e.std()))
