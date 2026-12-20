# Round 2: generic job writer. usage: g2_mkjob.py out.job.json point f gates s0 s1 A n_th seed_th n_2th seed_2th nf(0/1) [key=value ...]
# extra keys: sd0, sd1 (drain-side levels for 'src'), fs, tr (comma list), cellB, offB, traces (rows comma list: slots a-b)
import sys, json, os
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import g2_mk as M
a = sys.argv
out, p, f, ga, s0, s1, A = a[1], a[2], float(a[3]), a[4], float(a[5]), float(a[6]), float(a[7])
nth, sth, n2, s2, nf = int(a[8]), int(a[9]), int(a[10]), int(a[11]), a[12] == '1'
kw = dict(x.split('=', 1) for x in a[13:])
sd = (float(kw.get('sd0', 0.0)), float(kw.get('sd1', 0.0)))
cellB = kw.get('cellB'); offB = float(kw.get('offB', 0.0))
rows = M.rows_for(p, f, ga, s0, s1, A, nth, sth, noise=0.0038, nf=nf, sd=sd, cellB=cellB, offB=offB)
if n2:
    rows += M.rows_for(p, f, ga, s0, s1, A, n2, s2, noise=0.0076, nf=False, sd=sd, cellB=cellB, offB=offB)
job = dict(cell='G1', N=99, npp=400, Tset=150.0, nslots=17, feed=kw.get('feed', 'top'), fs=float(kw.get('fs', 1.0)), rows=rows)
if 'tr' in kw:
    job['tr'] = [float(x) for x in kw['tr'].split(',')]
if 'traces' in kw:
    r_, sl = kw['traces'].split(':'); job['traces'] = dict(rows=[int(x) for x in r_.split(',')], slots=[int(x) for x in sl.split('-')], every=8)
if os.path.exists(out):
    raise SystemExit('exists: ' + out)
json.dump(job, open(out, 'w'))
print(out, len(rows))
