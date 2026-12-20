# free growth/decay rate for every row of a job file (rows with J, visc, sig); no drive. usage: g_growmap.py job.json out.json [T]
import os, sys, json, time
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np, g_lib as L
job = json.load(open(sys.argv[1])); out = sys.argv[2]; T = float(sys.argv[3]) if len(sys.argv) > 3 else 80.0
rows = [dict(J=r['J'], visc=r.get('visc', True), sig=r.get('sig', [0.0, 0.0])) for r in job['rows']]
t0 = time.time()
r = L.growth(job['cell'], job['N'], job['npp'], rows, T=T)
json.dump(L.jsonable(dict(cell=job['cell'], N=job['N'], npp=job['npp'], T=T, rows=rows, rate=r['rate'], fr=r['fr'], umax=r['umax'],
                          seconds=time.time() - t0)), open(out, 'w'))
print('seconds', time.time() - t0)
