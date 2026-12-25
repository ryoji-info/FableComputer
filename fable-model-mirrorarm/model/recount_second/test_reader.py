# -*- coding: utf-8 -*-
"""Tests of reader.py on made-up phasors with known answers, and against the plain slot-by-slot version."""
import math
import numpy as np
import reader as R

n = f = 0
def ok(c, what):
    global n, f
    n += 1; f += not c; print(("ok      " if c else "FAILED  ") + what)

# 1. truth tables from the text
ok([int(x) for x in R.A] == [0,0,0,0,1,0,1,0,0,1,0,1,1,1,1,1,0] and [int(x) for x in R.B] == [0,0,1,0,0,0,1,1,1,0,1,1,0,0,1,1,0], "bits of the arms as ROWS.md gives them")
ok(len({(R.PAIRS[k - 1], R.PAIRS[k]) for k in range(1, 17)}) == 16, "the 16 counted slots pass through all 16 changes of the input pair once each")
ok(R.TRUTH["SUM"].sum() == 8 and R.TRUTH["CARRY"].sum() == 4 and R.TRUTH["OR"].sum() == 12, "8 unequal, 4 (1,1), 12 with at least one 1")
# 2. ideal arms: Z0 and Z1 without memory; the axis of SUM is arg(Z1 - Z0), margin |Z1 - Z0|/2, threshold the same
z0, z1 = 0.42 * np.exp(-0.3j), 0.35 * np.exp(0.7j); ZA, ZB = np.where(R.A == 1, z1, z0), np.where(R.B == 1, z1, z0); ax = R.axes(ZA, ZB); d = z1 - z0
ok(abs(ax["SUM"][0] - math.degrees(np.angle(d))) < 1e-10 and abs(ax["SUM"][1] - abs(d) / 2) < 1e-14 and abs(ax["SUM"][2] - abs(d) / 2) < 1e-14, "SUM axis, threshold and margin of ideal arms")
c = math.cos(math.radians(ax["CARRY"][0]) - np.angle(d)); ok(abs(ax["CARRY"][2] - abs(d) / 2 * c) < 1e-14 and c > math.cos(math.radians(0.25001)), "CARRY margin of ideal arms, axis within 0.25 degrees of the best")
ok(abs(ax["OR"][2] - ax["CARRY"][2]) < 1e-14 and abs((ax["CARRY"][1] - ax["OR"][1]) - abs(d) * c) < 1e-13, "OR margin equal, its threshold one step below that of CARRY")
v, w, pos = R.noise_free(ZA, ZB, ax); ok(pos and w == dict(SUM=0, CARRY=0, OR=0), "no wrong output without noise")
# 3. known noise: one slot pushed over the threshold, one slot pushed to a known distance
NA, NB = np.tile(ZA, (3, 1)).astype(complex), np.tile(ZB, (3, 1)).astype(complex); e = np.exp(1j * np.angle(d))
NA[1, 4] -= 0.6 * abs(d) * e                                                # slot 4 is (1,0): |v_S| falls from |d| to 0.4 |d| < 0.5 |d|: SUM wrong; sum port falls by 0.6 |d|: OR wrong, CARRY right
r = R.batch(NA, NB, ax, v); ok((r["SUM"]["wrong"], r["CARRY"]["wrong"], r["OR"]["wrong"]) == (1, 0, 1) and r["SUM"]["where"] == [(1, 4)] and r["OR"]["where"] == [(1, 4)], "one pushed slot is found at its place")
ok(abs(r["SUM"]["spread"] - 0.6 * abs(d) / math.sqrt(48)) < 1e-14, "spread: root mean square over all counted slots")
NA[1, 4] = ZA[4] - 0.3 * abs(d) * e; r = R.batch(NA, NB, ax, v); ok(r["SUM"]["wrong"] == 0 and abs(r["SUM"]["lowest_right"] - 0.4) < 1e-12, "lowest right level 0.4 of the margin")
NA[2, 9:] = np.nan; r = R.batch(NA, NB, ax, v); ok(r["decided"] == 40 and r["undecided"] == 8 and r["slots"] == 48, "a phasor that does not exist makes its slot undecided")
# 4. SUM with the sign turned round is still a right SUM (|v| counts)
NA2, NB2 = ZA[None].copy(), ZB[None].copy(); NA2[0, 4], NB2[0, 4] = ZB[4], ZA[4]; r = R.batch(NA2, NB2, ax, v); ok(r["SUM"]["wrong"] == 0 and r["SUM"]["spread"] > 0.4 * abs(d), "the sign of v_S does not matter for the decision, but it does for the spread")
# 5. a margin of zero or less
ZA3 = ZA.copy(); ZA3[4] = z0; ax3 = R.axes(ZA3, ZB); _, w3, pos3 = R.noise_free(ZA3, ZB, ax3); ok(not pos3 and w3["SUM"] > 0, "a noise-free pair with a missing wave has a margin <= 0 and wrong outputs")
# 6. random: the vectorised and the plain version agree
g = np.random.default_rng(20261223); worst = 0.0; tot = 0; same = True
for i in range(80):
    cz = lambda s, *sh: s * (g.normal(size=sh) + 1j * g.normal(size=sh)); z0, z1 = cz(0.3, 2); s = 10 ** g.uniform(-2.5, -0.5)
    FA, FB = np.where(R.A == 1, z1, z0) + cz(0.01, 17), np.where(R.B == 1, z1, z0) + cz(0.01, 17); NA, NB = FA + cz(s, 8, 17), FB + cz(s, 8, 17)
    if i % 4 == 0:
        NA[3, 7:] = np.nan
    ax = R.axes(FA, FB); v, _, _ = R.noise_free(FA, FB, ax); r = R.batch(NA, NB, ax, v); px, pc = R.plain(list(FA), list(FB), [list(x) for x in NA], [list(x) for x in NB])
    for o in R.OUT:
        worst = max([worst] + [abs(x - y) for x, y in zip(ax[o], px[o])] + [abs(r[o]["spread"] - pc[o]["spread"]), abs(r[o]["F"] / pc[o]["F"] - 1), abs(r[o]["lowest_right"] / pc[o]["low"] - 1) if pc[o]["low"] else 0.0])
        same &= r[o]["wrong"] == pc[o]["wrong"]; tot += r[o]["wrong"]
ok(same and worst < 1e-9, "80 random readings: counts equal (%d wrong decisions), other numbers within %.1e" % (tot, worst))
# 7. the read end with the largest smaller F of SUM and CARRY
FA = np.stack([np.where(R.A == 1, z1, z0) * k for k in (0.5, 1.0, 0.9, 0.2, 0.1)], 1); FB = np.stack([np.where(R.B == 1, z1, z0) * k for k in (0.5, 1.0, 0.9, 0.2, 0.1)], 1); q, p = (0.01 * (g.normal(size=(8, 17, 1)) + 1j * g.normal(size=(8, 17, 1))) for _ in range(2))
# (first form of this test, 20:13: the noise of arm B was minus that of arm A, so the sum port had none and no F; that was a mistake of the test, not of reader.py)
ends, j = R.tune(FA, FB, FA + q, FB + p); ok(j == 1, "read end: the one with the largest smaller F of SUM and CARRY")
print("%d tests, %d failed" % (n, f))
