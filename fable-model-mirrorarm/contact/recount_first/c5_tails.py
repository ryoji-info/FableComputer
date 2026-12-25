# Why eight expected counts of the driver's REPORT.md (section 6, all below 1e-15) differ from mine.
# Hypothesis: the driver forms 1 - phi(x) with double precision numbers.  For x above about 8.3 this is 0, so one of the two tails
# of a SUM that must be 0 and every tail of a slot that must be 1 is lost.  Test: the same sum written once with the
# subtraction and once without it, both with my own spreads, thresholds and noise-free levels.
import json, math, os
import reader as R
from m1_recount import load_rows, group, key_of, as_pairs, HERE

mine = json.load(open(os.path.join(HERE, 'recount_first.json'), encoding='utf-8'))
deta = json.load(open(os.path.join(HERE, 'recount_first_details.json'), encoding='utf-8'))
rows, tr = load_rows()
G = group(rows)
phi = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))
log = []


def say(s):
    log.append(s)
    print(s)


def sums(s, d, scale, blow=1.0):
    k = key_of(s['design'], s['R'], s['law'], s['noise_rule'])
    c = round(s['chosen_clock'], 6)
    nf = as_pairs(G[(k, c, 'tune', 0.0)])[0]
    pr = as_pairs(G[(k, c, 'test' if scale >= 1 else 'quarter', float(scale))])
    dc = [x for x in d['clocks'] if x['clock'] == s['chosen_clock']][0]
    t = dc['chosen_end']
    fr = dc['ends'][t]['frozen']
    lv = R.read_level(pr, nf, fr, t)
    v = R.project(nf[0][t], nf[1][t], fr)['SUM']
    un = R.truth(nf[2], nf[3])[2]
    sp = lv['spread']['SUM'] * blow
    thr = fr['SUM']['c']
    a = b = 0.0
    for x, one in zip(v, un):
        up = 1 - phi((thr - x) / sp) + phi((-thr - x) / sp)          # with the subtraction
        a += (1 - up) if one else up
        b += (phi((thr - x) / sp) - phi((-thr - x) / sp)) if one else (phi((x - thr) / sp) + phi((-thr - x) / sp))
    return a * len(pr), b * len(pr)


printed = {('N', 0, 0, 1): '9e-37', ('D', 0, 0, 1): '7e-31', ('N', 100, 0, 0.25): '9e-26', ('N', 150, 0, 0.25): '9e-17',
           ('N', 150, 0.26, 0.25): '1e-17', ('D', 57.2, 0, 0.25): '6e-46'}
ok = 0
for s, d in zip(mine['sets'], deta['sets']):
    for sc in (1, 0.25):
        p = printed.get((s['design'], s['R'], s['law'], sc))
        if p and s['noise_rule'] == 'B':
            a, b = sums(s, d, sc)
            ok += ('%.0e' % a) == p
            say('%s R=%g law=%g x%g, expected wrong SUM: printed %s; with the subtraction 1 - phi %.1e; without it %.1e' % (s['design'], s['R'], s['law'], sc, p, a, b))
say('the printed number follows with the subtraction in %d of %d cases' % (ok, len(printed)))
open(os.path.join(HERE, 'c5_tails.log'), 'w', encoding='utf-8', newline='\n').write('\n'.join(log) + '\n')
