# -*- coding: utf-8 -*-
"""d5_circuits.py (lane C, round 3): counts arms, reads, stages and slots of circuits that are built from half adders of two arms with an ideal stage after every read, checks their logic for all inputs, and works out the energy of the clock and of the S-gate steps per operation.
A gate here is one pair of arms on one read: 'HA' (outputs SUM and CARRY), 'OR' (level at least 1), 'AND' (level 2), 'XOR' (level 1): the same two arms, only the output differs.  A gate that starts in slot k gives its output for slot k + 1.
Arithmetic, no run.  Also counts the bits that a stage has to keep for later slots ('waiting bits')."""
import json
import os
import sys

import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
OC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model2", "physics", "outer_components.json")


class Sig:
    def __init__(self, v, t):
        self.v, self.t = np.asarray(v, int), t


class Net:
    def __init__(self):
        self.gates, self.waits = [], 0

    def gate(self, kind, a, b):
        t = max(a.t, b.t) + 1
        self.gates.append((kind, a.v, b.v, t))
        self.waits += (t - 1 - a.t) + (t - 1 - b.t)
        s, c = a.v ^ b.v, a.v & b.v
        return dict(HA=(Sig(s, t), Sig(c, t)), OR=Sig(a.v | b.v, t), AND=Sig(c, t), XOR=Sig(s, t))[kind]

    def ha(self, a, b):
        return self.gate("HA", a, b)

    def fa(self, a, b, c):
        """full adder of two half adders and an OR; c is the input that comes last"""
        s1, c1 = self.ha(a, b)
        s, c2 = self.ha(s1, c)
        return s, self.gate("OR", c1, c2)

    def count(self):
        return dict(arms=2 * len(self.gates), reads=len(self.gates), stages=len(self.gates), waiting_bits=int(self.waits))


def all_inputs(n):
    return [((np.arange(2 ** n) >> i) & 1) for i in range(n)]


def energy(net, E):
    """fJ per operation when a new independent operation enters every slot; every input combination equally likely"""
    ck = sg = 0.0
    for _, a, b, _t in net.gates:
        for v in (a, b):
            p = v.mean()
            ck += E["clock"][0] * (1 - p) + E["clock"][1] * p
            sg += E["step"] * 2 * p * (1 - p)
    return dict(clock_fJ=round(ck, 3), S_gate_steps_fJ=round(sg, 3), sum_fJ=round(ck + sg, 3))


def energy_one_read(n, E, p=0.5):
    ck = n * (E["clock"][0] * (1 - p) + E["clock"][1] * p)
    sg = n * E["step"] * 2 * p * (1 - p)
    return dict(clock_fJ=round(ck, 3), S_gate_steps_fJ=round(sg, 3), sum_fJ=round(ck + sg, 3))


def energies():
    d = json.load(open(OC, encoding="utf-8"))
    step = d["S_gates"]["inner"]["as_to_be_built"]["energy_per_edge_fJ"] + 2 * d["S_gates"]["outer_each"]["as_to_be_built"]["energy_per_edge_fJ"]
    out = {}
    for ps in ("0.85", "0.40"):
        q = d["clock_and_wave"]["friction_%s_ps" % ps]["collision_rate_in_proportion_to_the_electron_temperature"]["cooling_2.5_ps"]
        out[ps] = dict(clock=[q["bit_0"]["clock_energy_per_slot_fJ"], q["bit_1"]["clock_energy_per_slot_fJ"]], step=round(step, 4), power_uW=[q["bit_0"]["power_uW"], q["bit_1"]["power_uW"]])
    return out


def circuits():
    c = {}
    # half adder
    a, b = [Sig(v, 0) for v in all_inputs(2)]
    n = Net()
    s, k = n.ha(a, b)
    ok = (s.v == a.v ^ b.v).all() and (k.v == a.v & b.v).all()
    c["half adder"] = (n, max(s.t, k.t), bool(ok), "one half adder of two arms")
    # full adder
    a, b, d = [Sig(v, 0) for v in all_inputs(3)]
    n = Net()
    s, k = n.fa(a, b, d)
    ok = (s.v + 2 * k.v == a.v + b.v + d.v).all()
    c["full adder"] = (n, max(s.t, k.t), bool(ok), "two half adders and an OR: HA(a, b), HA(first sum, c), OR(the two carries); the OR is a pair of arms read at level 1 or more. SUM after %d slots, CARRY after %d" % (s.t, k.t))
    # count of 7
    x = [Sig(v, 0) for v in all_inputs(7)]
    n = Net()
    s1, c1 = n.fa(x[0], x[1], x[2])
    s2, c2 = n.fa(x[3], x[4], x[5])
    b0, c3 = n.fa(s1, s2, x[6])
    b1, b2 = n.fa(c1, c2, c3)
    ok = (b0.v + 2 * b1.v + 4 * b2.v == sum(q.v for q in x)).all()
    c["count of 7"] = (n, max(b0.t, b1.t, b2.t), bool(ok), "four full adders, each of two half adders and an OR: FA(x1 x2 x3), FA(x4 x5 x6), FA(the two sums, x7), FA(the three carries). Bits after %d, %d and %d slots" % (b0.t, b1.t, b2.t))
    # Part II's ladder on five levels per input, w = 0.7, by whole numbers: N = 3 kA + 2 kB, kA, kB = 0..4 in 3 bits; N <= 6: lower symbol, N >= 14: upper symbol
    u = np.array([(i, j) for i in range(5) for j in range(5)])
    A, B = [[Sig((u[:, q] >> k) & 1, 0) for k in range(3)] for q in (0, 1)]
    n = Net()
    t0, k0 = n.ha(A[0], B[0])                       # T = kA + kB, 0..8
    t1, k1 = n.fa(A[1], B[1], k0)
    t2, t3 = n.fa(A[2], B[2], k1)
    N0 = A[0]                                       # N = kA + 2 T
    N1, q1 = n.ha(A[1], t0)
    N2, q2 = n.fa(A[2], t1, q1)
    N3, q3 = n.ha(t2, q2)
    N4 = n.gate("OR", t3, q3)                       # N at most 20: the two are never both 1
    val = N0.v + 2 * N1.v + 4 * N2.v + 8 * N3.v + 16 * N4.v
    ok = (val == 3 * u[:, 0] + 2 * u[:, 1]).all()
    w = n.gate("AND", N1, N2)
    up = n.gate("OR", N4, n.gate("AND", w, N3))     # N >= 14
    nd = n.gate("OR", N4, N3)                       # N >= 8
    ge7 = n.gate("OR", nd, n.gate("AND", w, N0))    # N >= 7 ; lower symbol = not that (a threshold of the stage read the other way round)
    sym = up.v - (1 - ge7.v)
    xa, xb = (u[:, 0] - 2) / 2, (u[:, 1] - 2) / 2
    y, T = np.sqrt(0.7) * xa + np.sqrt(0.3) * xb, (np.sqrt(0.7) + np.sqrt(0.3)) / 3
    want = (y > T).astype(int) - (y < -T).astype(int)
    ok = ok and (sym == want).all()
    c["Part II's ladder, 25 points, w = 0.7"] = (n, max(up.t, ge7.t), bool(ok), "the two inputs as whole numbers kA, kB = 0 to 4 in 3 bits each, the weights as 3 : 2 (the ratio of w = 0.7 is 1.53): N = 3 kA + 2 kB = kA + 2 (kA + kB) from half adders, full adders and ORs, then N >= 14 and N <= 6 from AND and OR; gives the ideal symbol at all 25 points (checked)")
    return c


if __name__ == "__main__":
    E = energies()
    print(json.dumps(E))
    for k, (n, t, ok, txt) in circuits().items():
        print("%-40s logic right for all inputs: %s; %s; slots %d; energy per operation 0.85 ps %s, 0.40 ps %s" % (k, ok, json.dumps(n.count()), t, json.dumps(energy(n, E["0.85"])), json.dumps(energy(n, E["0.40"]))))
        print("     " + txt)
    for n in (1, 2, 3, 7):
        print("one read of %d arms: %s %s" % (n, json.dumps(energy_one_read(n, E["0.85"])), json.dumps(energy_one_read(n, E["0.40"]))))
