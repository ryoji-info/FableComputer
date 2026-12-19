# check_data.py - compares every number of fc5_data.py that all_tables.json contains with that file.
# usage: python check_data.py <path of all_tables.json>
# Margins are compared after rounding the table's value to the one decimal shown; counts, slots and depths exactly.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc5_data as D

T = json.load(open(sys.argv[1], encoding='utf-8'))
ha = T['ha1']; acc = T['acc']
n_cmp = 0; diffs = []


def row(job, noise):
    r = [x for x in ha if x['job'] == job and x['noise'].startswith(noise)]
    assert len(r) == 1, (job, noise, len(r))
    return r[0]


def cmp(what, mine, theirs, exact=True):
    global n_cmp
    n_cmp += 1
    ok = (mine == theirs) if exact else (abs(mine - round(theirs, 1)) < 1e-9)
    if not ok:
        diffs.append('%s: fc5_data %r, table %r' % (what, mine, theirs))


# F9: depth scan
for (xo, p, m0, mth, g, f1, f2, cg, cf2, n) in D.SCAN:
    job = 'r11_scan_x%.3f_f0' % xo
    r0 = row(job, 'none'); rt = row(job, 'thermal')
    cmp(job + ' p', p, rt['p']); cmp(job + ' xo', xo, rt['xo'])
    cmp(job + ' margin none', m0, r0['margin'], False)
    cmp(job + ' margin thermal', mth, rt['margin'], False)
    cmp(job + ' sum_gate', g, rt['sum_gate']); cmp(job + ' sum_f1', f1, rt['sum_f1']); cmp(job + ' sum_f2', f2, rt['sum_f2'])
    cmp(job + ' carry_gate', cg, rt['carry_gate']); cmp(job + ' carry_f2', cf2, rt['carry_f2'])
    cmp(job + ' n', n, rt['n'])
    for k in ('sum_gate', 'sum_f1', 'sum_f2', 'carry_gate', 'carry_f1', 'carry_f2'):
        cmp(job + ' no noise ' + k, D.SCAN_NONOISE_WRONG, r0[k])
# F11: dual and single layer
for (xo, m, f2, n, job) in D.DUAL + D.SINGLE:
    rt = row(job, 'thermal')
    cmp(job + ' xo', xo, rt['xo'])
    cmp(job + ' margin thermal', m, rt['margin'], False)
    cmp(job + ' sum_f2', f2, rt['sum_f2']); cmp(job + ' n', n, rt['n'])
for (xo, m, f2, n, job) in D.SINGLE:
    rt = row(job, 'thermal')
    cmp(job + ' cell', 'sinf_2_2', rt['cell'])
    cmp(job + ' single onset = depth / xo (4 decimals)', D.ONSET_SINGLE, round(rt['p'] / xo, 4))
# F10 (b): accumulator
for (noise, pat, wi, n, wt, nt) in D.ACC_COUNTS:
    r = [x for x in acc if x['noise'] == noise and x['pat'] == pat]
    assert len(r) == 1
    r = r[0]
    w = 'acc %s %s' % (noise, pat)
    cmp(w + ' wi', wi, r['wi']); cmp(w + ' n', n, r['n']); cmp(w + ' wt', wt, r['wt']); cmp(w + ' nt', nt, r['nt'])
r = [x for x in acc if x['noise'] == 'none'][0]
cmp('acc pL', 0.155505, r['pL']); cmp('acc lossW', D.ACC_LOSS_W, r['lossW'])
cmp('acc noise-free ideal reads', D.ACC_READS, r['ideal'][0]); cmp('acc noise-free reads', D.ACC_READS, r['reads'][0])
print('check_data: %d numbers compared, %d differ' % (n_cmp, len(diffs)))
for d in diffs:
    print('  DIFF', d)
