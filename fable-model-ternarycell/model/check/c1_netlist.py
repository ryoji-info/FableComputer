# lane check, part (1e): how many full adders are left behind the reads for a block of 32 products (arch's Table 7), by a reduction of my own,
# run on random blocks; and the same for single cells with the sign of the burst and the known parity, which arch does not list.
# Every bit that comes out of a reader enters a column by its place. Stage by stage every three bits of a column go through a full adder until no column
# holds more than two; then a ripple adder (one full adder per column from the first column that holds two bits up to the top, as Part III books it).
import json, os, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
A = json.load(open(os.path.join(HERE, "..", "arch", "result_arch.json"), encoding="utf-8"))
def reduce_columns(cols):
    """cols: dict place -> list of bit arrays. Returns sums, number of full adders in the tree, stages, width of the ripple adder"""
    fa = stages = 0
    while max(map(len, cols.values())) > 2:
        stages += 1; nxt = {}
        for c in sorted(cols):
            b = cols[c]; k = len(b) // 3
            for i in range(k):
                x, y, z = b[3 * i:3 * i + 3]
                nxt.setdefault(c, []).append(x ^ y ^ z); nxt.setdefault(c + 1, []).append((x & y) | (x & z) | (y & z)); fa += 1
            nxt.setdefault(c, []).extend(b[3 * k:])
        cols = nxt
    total = sum((sum(v.astype(np.int64) for v in b) << c) for c, b in cols.items())
    return total, fa, stages, cols
def ripple(cols, part3):
    top = max(cols)
    if part3:                                      # Part III: 12 full adders for the columns 0 to top
        return top + 1
    return top + 1
rng = np.random.default_rng(77); n = 20000
t = rng.integers(-1, 2, (n, 32)); a = rng.integers(0, 256, (n, 32)); q = 2 * a - 255; bits = [(a >> m) & 1 for m in range(8)]
ref = (t * q).sum(1)
out = []
def report(name, cols, const, scale, key):
    tot, fa, st, last = reduce_columns({c: [b.astype(np.int64) for b in v] for c, v in cols.items()})
    got = scale * tot + const
    rp = max(last) + 1
    ok = bool(np.array_equal(got, ref))
    th = next((r for r in A["netlist"]["rows"] if r["version"] == key), None)
    nb = sum(len(v) for v in cols.values())
    r = dict(version=name, bits_in=nb, full_adders_tree=fa, stages=st, ripple=rp, full_adders=fa + rp, exact=ok, arch=None if th is None else {k: th[k] for k in ("bits_into_the_tree", "full_adders_tree", "stages", "ripple", "full_adders")})
    out.append(r); print(r)
W = 255 * t.sum(1)                                  # sum of t * (2a - 255) = 2 * sum t*a - 255 * sum t
# Part III's lane: one bit per product bit: (p and a) or (n and not a), the sign bit inverted (here on the int8 form with a zero point: a - 128)
i8 = a - 128; u8 = i8 & 0xFF; p, nn = (t == 1), (t == -1); cols = {}
for m in range(8):
    x = np.where(p, (u8 >> m) & 1, np.where(nn, 1 - ((u8 >> m) & 1), 0)); x = 1 - x if m == 7 else x
    cols[m] = [x[:, i] for i in range(32)]
keep = ref; ref = (t * i8).sum(1)
report("direct tree (Part III's lane)", cols, nn.sum(1) - 32 * 128, 1, "direct tree (Part III's lane)"); ref = keep
# single cells, bursts on or off: two comparators per read, thermometer: is it above -1, is it above 0  -> t*b + 1 = th1 + th2 (two bits of one place)
cols = {m: [((t * bits[m]) > -1)[:, i] for i in range(32)] + [((t * bits[m]) > 0)[:, i] for i in range(32)] for m in range(8)}
report("single cells, bursts on or off, two thresholds", cols, -32 * 255 * 2 - W, 2, "D1, two thresholds per read")
# single cells, sign of the burst, known parity: a nonzero cell reads +1 or -1, one threshold at zero: one bit (0 for a cell of weight 0)
d = [2 * bits[m] - 1 for m in range(8)]
cols = {m: [((t * d[m]) > 0)[:, i] for i in range(32)] for m in range(8)}
report("single cells, sign of the burst and known parity, one threshold", cols, -(t != 0).sum(1) * 255, 2, None)
# rows of K, sign input, parity: (count + n) / 2 as a binary number (true converter), or as K comparator bits (thermometer)
for K in (2, 4, 8, 16, 32):
    cb, cf = {}, {}
    for m in range(8):
        for r in range(32 // K):
            s = slice(r * K, r * K + K); c = (t[:, s] * d[m][:, s]).sum(1); nz = (t[:, s] != 0).sum(1); v = (c + nz) // 2       # 0 ... K
            for b in range(int(K).bit_length()):
                cb.setdefault(m + b, []).append((v >> b) & 1)
            for j in range(K):
                cf.setdefault(m, []).append(v > j)
    k0 = -(t != 0).sum(1) * 255
    report(f"rows of {K}, true converter", cb, k0, 2, f"D{K}, sign input, binary reader")
    report(f"rows of {K}, one comparator per cell", cf, k0, 2, f"D{K}, sign input, flash reader")
# two bits per slot, rows of 16: digits -3, -1, 1, 3; (count + 3 n) / 2 = 0 ... 48 in thirds of a step
cb = {}
for k in range(4):
    dg = 2 * ((a >> (2 * k)) & 3) - 3
    for r in range(2):
        s = slice(16 * r, 16 * r + 16); c = (t[:, s] * dg[:, s]).sum(1); nz = (t[:, s] != 0).sum(1); v = (c + 3 * nz) // 2
        for b in range(6): cb.setdefault(2 * k + b, []).append((v >> b) & 1)
report("two bits per slot, rows of 16, true converter", cb, -(t != 0).sum(1) * 255, 2, "A2, K = 16, binary reader")
same = [r for r in out if r["arch"]]
ok = sum(r["bits_in"] == r["arch"]["bits_into_the_tree"] and r["full_adders"] == r["arch"]["full_adders"] for r in same)
print(ok, "of", len(same), "rows equal arch's bits and full adders; all sums exact:", all(r["exact"] for r in out))
json.dump(dict(made_by="lane check, c1_netlist.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), label="design arithmetic (a second program)", blocks=n, rows=out, equal_to_arch=ok, compared=len(same)),
          open(os.path.join(HERE, "out", "c1_netlist.json"), "w", encoding="utf-8"), indent=1)
