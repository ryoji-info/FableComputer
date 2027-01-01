# second part: F and noise multiples of the joined designs (arithmetic on the counts and ratios; see working notes)
from statistics import NormalDist as ND
N = ND()
pb = lambda w, n: -N.inv_cdf(max(w, 0.5) / n)
Farm = {0.85: 34.4, 0.40: 22.1}                      # the arm's own F (hot, one arm; first part)
allow = {0.85: (5, 9), 0.40: (3.5, 7)}
print("one unit (pair m times smaller on the arm's own strips; bits = S levels)")
cnt = {0.85: {1: (14, 4, 3000)}, 0.40: {1: (162, 59, 3000), 2: (20, 6, 3000)}}
ratio = {0.85: {1: (1.00, 1.00), 2: (0.99, 1.00), 4: (0.96, 0.98), 8: (0.90, 0.91)}, 0.40: {2: (1.00, 1.01), 4: (0.97, 0.99)}}
for tau in (0.85, 0.40):
    F1 = [0.5 * (pb(a, n) + pb(b, n)) for a, b, n in [cnt[tau][1]]][0]
    print(" friction %.2f ps: pair alone, m 1: %d + %d wrong of %d each -> F %.2f" % ((tau,) + cnt[tau][1] + (F1,)))
    for m_, c in cnt[tau].items():
        if m_ > 1:
            Fm = 0.5 * (pb(c[0], c[2]) + pb(c[1], c[2]))
            print("   pair alone, m %d: %d + %d wrong of %d each -> F %.2f (sqrt(m) law would give %.2f)" % (m_, c[0], c[1], c[2], Fm, F1 * m_ ** 0.5))
    for m_, (r0, r1) in ratio[tau].items():
        lo, hi = F1 * m_ ** 0.5 * r0, F1 * m_ ** 0.5 * r1
        print("   m %d joined: F %.2f to %.2f ; noise %.1f to %.1f x the arm's own (allowed %s to %s) ; wrong per read %.1e to %.1e ; seven reads %.1e to %.1e" % (m_, lo, hi, Farm[tau] / hi, Farm[tau] / lo, allow[tau][0], allow[tau][1], N.cdf(-hi), N.cdf(-lo), 7 * N.cdf(-hi), 7 * N.cdf(-lo)))
print("pair on the next gate (bit = phase; S level 0)")
import sys
B = {0.85: dict(cnt=[(0.4, 27, 39, 3000), (0.3, 156, 119, 3000)], ratio={1: (0.99, 0.99), 2: (0.96, 0.98)}, cur={1: 88.5, 2: 81.5})}
if len(sys.argv) > 1:
    import json
    B.update(json.loads(sys.argv[1].replace("'", '"')))
for tau, q in B.items():
    tau = float(tau)
    Fs = []
    for ds, a, b, n in q["cnt"]:
        F = 0.5 * (pb(a, n) + pb(b, n))
        Fs.append(F / ds)
        print(" friction %.2f ps: next pair alone, strips' current x %.1f: %d + %d wrong of %d each -> F %.2f -> %.2f at full current" % (tau, ds, a, b, n, F, F / ds))
    for m_, (r0, r1) in q["ratio"].items():
        m_ = int(m_)
        sc = m_ ** 0.5 * q["cur"][m_] / q["cur"][1] if m_ in q["cur"] else m_ ** 0.5
        lo, hi = min(Fs) * sc * r0, max(Fs) * sc * r1
        print("   m %d joined: F %.2f to %.2f ; noise %.1f to %.1f x the arm's own (allowed %s to %s) ; wrong per read %.1e to %.1e" % (m_, lo, hi, Farm[tau] / hi, Farm[tau] / lo, allow[tau][0], allow[tau][1], N.cdf(-hi), N.cdf(-lo)))
