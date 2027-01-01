# -*- coding: utf-8 -*-
# Copy of part8\model\arch\unit8.py (lane arch, first sitting, 27 December 2026), made for the second sitting; nothing below this line was changed.
"""unit8.py: bit-exact arithmetic of the ternary unit of Part VIII, with errors put into its reads.

Lane arch, round 1 (PLAN8.md, Section 6, point 2). Own program; numpy only. Label: design arithmetic (one program).
Nothing here is copied from the cloud record's u1_unit.py; its results are compared in check8.py.

What the unit computes.  A matrix row is a dot product of ternary weights t (-1, 0, +1) with activations x that the
host has turned into 8-bit values in blocks of 32 with one scale each.  One read of the unit covers K cells:
    count  c[k] = sum over K cells of  t_j * digit_j[k]
where digit_j[k] is what clock line j carries in slot k.  The electronics outside the arms add up:
    block sum  U = offset * W + sum over slots k of place[k] * (sum over the 32/K rows of c[k]),   W = sum of t over the block,
    y = sum over blocks of  s(group of 128) * d(block of 32) * U.

Two forms of the 8-bit activation (both 8 bits, blocks of 32, one scale):
    q80 : llama.cpp's Q8_0 as Part III assumed it: q = -127 ... 127, scale d = max|x| / 127
    odd : q' = 2a - 255 with a = 0 ... 255 (the odd numbers -255 ... 255), scale d' = max|x| / 255.
          Its digits need no correction by W: sum of 2^m * (+-1) over 8 slots gives every odd number once, and so does the
          sum of 4^k * (+-1 or +-3) over 4 slots.  (design; a proposal of this lane)

Input codes (what a clock line carries in a slot):
    OO1  bursts on or off, 8 slots, two's complement of q80           digits 0, 1
    SG1  a burst in every slot, its sign is the bit, 8 slots, odd      digits -1, +1
    SG1q the same on q80 (needs the correction by W)                   digits -1, +1
    SG2  two bits per slot, signed sizes, 4 slots, odd                 digits -3, -1, +1, +3   (count in thirds of a step)
    OO2  two bits per slot, sizes from zero, 4 slots, q80 + 128        digits 0, 1, 2, 3       (count in thirds of a step)
    AN8  one slot per activation, a signed size, odd                   x = q'/255              (not rounded)
"""
import os
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "2")
import math
import numpy as np

BLK, GRP = 32, 128

# name: (activation form, places P[k], offset, unit = steps per digit unit, spacing of valid counts under parity)
CODES = {
    "OO1": dict(form="q80", place=[1, 2, 4, 8, 16, 32, 64, -128], offset=0.0, unit=1.0, sign=False),
    "SG1": dict(form="odd", place=[1, 2, 4, 8, 16, 32, 64, 128], offset=0.0, unit=1.0, sign=True),
    "SG1q": dict(form="q80", place=[0.5, 1, 2, 4, 8, 16, 32, -64], offset=-0.5, unit=1.0, sign=True),
    "SG2": dict(form="odd", place=[1, 4, 16, 64], offset=0.0, unit=1.0 / 3.0, sign=True),
    "OO2": dict(form="q80", place=[1, 4, 16, 64], offset=-128.0, unit=1.0 / 3.0, sign=False),
    "AN8": dict(form="odd", place=[255.0], offset=0.0, unit=1.0, sign=True),
}


# ------------------------------------------------------------------------------------------------ activations
def quantise(x, form):
    """x[..., n] -> integers q[..., n], block scales d[..., n/32] (kept as FP16, as Part III does)."""
    xb = x.reshape(x.shape[:-1] + (-1, BLK))
    top = {"q80": 127.0, "odd": 255.0}[form]
    d = (np.abs(xb).max(-1) / top).astype(np.float16).astype(np.float64)
    d = np.where(d == 0, 1.0, d)
    if form == "q80":
        q = np.clip(np.rint(xb / d[..., None]), -127, 127)
    else:
        q = np.clip(2 * np.rint((xb / d[..., None] + 255) / 2) - 255, -255, 255)
    return q.astype(np.int32).reshape(x.shape), d


def digits(q, code):
    """q[..., n] -> digits[..., n, slots] as a clock line carries them (integers; for AN8 the value q'/255)."""
    if code == "OO1":
        u = (q & 0xFF)
        return ((u[..., None] >> np.arange(8)) & 1).astype(np.int8)
    if code == "SG1q":
        u = (q & 0xFF)
        return (2 * ((u[..., None] >> np.arange(8)) & 1) - 1).astype(np.int8)
    if code == "SG1":
        a = (q + 255) // 2
        return (2 * ((a[..., None] >> np.arange(8)) & 1) - 1).astype(np.int8)
    if code == "SG2":
        a = (q + 255) // 2
        return (2 * ((a[..., None] >> (2 * np.arange(4))) & 3) - 3).astype(np.int8)
    if code == "OO2":
        a = q + 128
        return ((a[..., None] >> (2 * np.arange(4))) & 3).astype(np.int8)
    if code == "AN8":
        return (q[..., None] / 255.0)
    raise ValueError(code)


# ------------------------------------------------------------------------------------------------ the unit
def counts(t, dg, K):
    """true counts c[..., rows, slots] in digit units; t[..., n], dg[..., n, slots]."""
    n = t.shape[-1]
    p = t[..., None] * dg
    return p.reshape(p.shape[:-2] + (n // K, K, p.shape[-1])).sum(-2)


def decode(v, n_nonzero, mode, sign):
    """v in digit units -> decoded count.  plain: nearest integer, halves up; parity: nearest integer of the parity of n.
    For SG2 the parity of the count is also that of n (every digit is odd)."""
    if mode == "plain":
        return np.floor(v + 0.5)
    if mode == "parity":
        assert sign, "parity decoding needs a burst in every slot"
        n = n_nonzero[..., None]
        return n - 2 * np.rint((n - v) / 2)
    if mode == "none":
        return v
    raise ValueError(mode)


def unit_block_sums(t, q, code, K, mode=None, sigma_cell=0.0, offsets=None, p_wrong=0.0, rng=None, integer=False):
    """Block sums U[..., n/32] as the unit gives them, in units of the activation form, and the share of wrong reads.

    sigma_cell  thermal noise of one cell in steps (a read of K cells gets sigma_cell * sqrt(K))
    offsets     fixed error of every cell in steps, multiplied by what the clock carries (unequal arms: a wrong weight)
    p_wrong     instead of noise: every read is off by one valid spacing with this probability (sign at random,
                turned round where the count would leave its range)
    """
    C = CODES[code]
    dg = digits(q, code)
    c = counts(t.astype(np.int32) if code != "AN8" else t.astype(np.float64), dg.astype(np.int32) if code != "AN8" else dg, K)
    n = t.shape[-1]
    nz = (t != 0).reshape(t.shape[:-1] + (n // K, K)).sum(-1)
    wrong = 0.0
    r = c.astype(np.float64)
    if sigma_cell or offsets is not None:
        v = r.copy()
        if offsets is not None:
            v = v + counts(np.broadcast_to(offsets, t.shape), dg.astype(np.float64), K)      # same place as the weight
        if sigma_cell:
            v = v + rng.normal(0.0, sigma_cell * math.sqrt(K) / C["unit"], v.shape)
        m = mode or ("none" if code == "AN8" else ("parity" if C["sign"] else "plain"))
        r = decode(v, nz, m, C["sign"])
        wrong = float(np.mean(r != c)) if m != "none" else 0.0
    elif p_wrong:
        m = mode or ("parity" if C["sign"] else "plain")
        step = 2.0 if m == "parity" else 1.0
        hit = rng.random(c.shape) < p_wrong
        sg = np.where(rng.random(c.shape) < 0.5, 1.0, -1.0)
        top = nz[..., None] / C["unit"] if code in ("SG2", "OO2") else nz[..., None]
        top = np.rint(top)
        out = np.abs(r + step * sg) > top
        sg = np.where(out, -sg, sg)
        ok = np.abs(r + step * sg) <= top                                                    # n = 0: the reader knows the count
        r = r + step * sg * hit * ok
        wrong = float(np.mean(hit & ok))
    place = np.array(C["place"], dtype=np.float64)
    rows = r.reshape(r.shape[:-2] + (n // BLK, BLK // K, r.shape[-1])).sum(-2)
    W = t.reshape(t.shape[:-1] + (n // BLK, BLK)).sum(-1)
    U = (rows * place).sum(-1) + C["offset"] * W
    return U, wrong


def reference_block_sums(t, q):
    return (t.astype(np.int64) * q).reshape(t.shape[:-1] + (-1, BLK)).sum(-1)


# ------------------------------------------------------------------------------------------------ data
def make_data(trials, n, rng, dist="t4", zero_share=1 / 3):
    t = rng.choice(np.array([-1, 0, 1], dtype=np.int8), size=(trials, n), p=[(1 - zero_share) / 2, zero_share, (1 - zero_share) / 2])
    x = rng.standard_t(4, (trials, n)) if dist == "t4" else rng.normal(0, 1, (trials, n))
    return t, x


def dB(sig2, err2):
    return None if err2 == 0 else 10 * math.log10(sig2 / err2)


# ------------------------------------------------------------------------------------------------ closed forms
def place2(code):
    """sum over slots of (place * valid spacing)^2 for one wrong read per slot, in units of the q80 step d (d = 2 d')"""
    C = CODES[code]
    f = 0.5 if C["form"] == "odd" else 1.0
    return {m: sum((p * f * (2.0 if m == "parity" else 1.0)) ** 2 for p in C["place"]) for m in (("plain", "parity") if C["sign"] else ("plain",))}


def allowed_rate(code, K, mode, zero_share=1 / 3):
    """rate of wrong reads at which the error power equals that of the 8-bit blocks (Part III's pass line)."""
    return (1 - zero_share) / 12.0 * K / place2(code)[mode]


def allowed_sigma_AN8(zero_share=1 / 3):
    """noise of one cell, in steps, at which an unrounded read has the error power of the 8-bit blocks"""
    return math.sqrt((1 - zero_share) / 12.0) / 127.5


def inject_block_errors(shape, code, K, p, rng, mode="parity"):
    """Errors of block sums in units of the q80 step d, without computing the reads (for lane err).
    shape = shape of the array of block sums; every block has 32/K rows and one read per slot.  Rates are taken as equal
    for all reads; the turning round at the end of a row's range is left out."""
    C = CODES[code]
    f = (0.5 if C["form"] == "odd" else 1.0) * (2.0 if mode == "parity" else 1.0)
    w = np.abs(np.array(C["place"], dtype=np.float64)) * f
    e = np.zeros(shape)
    for pk in w:
        nw = rng.binomial(BLK // K, p, size=shape)
        pos = rng.binomial(nw, 0.5)
        e += pk * (2 * pos - nw)
    return e
