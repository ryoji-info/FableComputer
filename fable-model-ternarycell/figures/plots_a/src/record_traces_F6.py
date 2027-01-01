# record_traces_F6.py - the one run of a model behind figure F6: it repeats sixteen stored arm rows of the first code (set R-SG-85: held weights,
# the sign of the burst as input, friction time 0.85 ps, clock 0.260; tuning group 4, cells 1 to 4, arms P and N, without noise and with thermal
# noise) and records what the stored rows do not hold: the clock on the two halves of the top gate and what the two read strips see in time.
# It drives copies of the first code's modules as they are (cell8.py, sim8.py, fast8.py, arms8.py); nothing in them is changed.  sim8.py is that
# code's reference engine; its random numbers are taken from fast8.Noise, as the code's own test rows_again.py does, because the stored rows
# were drawn that way.
# Before anything is written, the outputs of all 17 slots at the three read ends are compared with the stored rows; the script stops if they
# differ by more than 1e-9.
#   python -B record_traces_F6.py <folder with the four modules> <folder rows\R-SG-85> <output .npz>
# The modules look for "..\common\plan8_values.json" and for Part VII's "model3\common\plan3_values.json", as in the study's folders.
# On the processor, two threads: a few minutes.
import json, os, sys, time
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(k, '2')
CODE, ROWS, OUT = sys.argv[1:4]
sys.path.insert(0, CODE)
import numpy as np
import cell8 as M
import sim8
import fast8
import arms8 as A

GROUP, CELLS, SLOTS = 4, (1, 2, 3, 4), (5, 6, 7, 8, 9)           # the group, its cells, and the five slots that are kept
DEC = 8                                                          # every DEC-th record is kept (a record every 2 steps, 400 a period)

stored = []
for what in ('tune_nf', 'tune_n1'):
    rows = json.load(open(os.path.join(ROWS, '%s_g%02d.json' % (what, GROUP)), encoding='utf-8'))['rows']
    for c in CELLS:
        for kind in 'PN':
            r = [q for q in rows if q['cell'] == c and q['kind'] == kind]
            assert len(r) == 1
            stored.append(r[0])
names = ['%s%d_%s' % (r['kind'], r['cell'], 'noise' if r['noise_scale'] else 'nf') for r in stored]
assert all(r['eps'] == 0 and r['friction_ps'] == 0.85 and r['clock'] == 0.26 for r in stored)
job = A.job([A.row(r['kind'], r['levels'], r['g'], '0.85', noise=r['noise_scale'], seed=r['seed'] or 0, clock=r['clock']) for r in stored])
numbers = fast8.Noise(job, 'numpy', 10)


class Sim(sim8.Sim):
    """the reference engine with the random numbers of the stored rows (from the code's own test, rows_again.py)"""
    k = None

    def noise(self, p):
        i = self.n // self.job.hold
        if self.k is None or i // 10 != self.k:
            self.k = i // 10; self.piece = numbers.next().copy()
        s = [self.piece[i % 10, f].T for f in range(3)]; j = self.job; r2 = self.h / p['m']; F = s[0] * j.aF * np.sqrt((self.itau + self.kf / p['m']) * r2)
        return s[2] * j.aI, F / r2, s[1] * j.aP * np.sqrt(r2), np.zeros(j.B)


t0 = time.time()
s = Sim(job)
read = M.Reader(job.reads, shape=(job.B, job.NY))
s.go(None, (read,), keep=True)
res = M.finish(job, read)
print('run: %d steps of %d arm rows in %.0f s; rows lost: %d' % (s.n, job.B, time.time() - t0, int((~np.isnan(s.dead_t)).sum())), flush=True)
worst = 0.0
for i, r in enumerate(stored):
    y = np.array(r['y_re']) + 1j * np.array(r['y_im'])
    e = np.abs(res['S'][i, :3] - y).max()
    worst = max(worst, e)
    print('%-9s largest difference of the 51 outputs from the stored row %.1e; largest speed %.12f (stored %.12f), lowest density %.12f (stored %.12f)' % (names[i], e, s.umax[i], r['umax'], s.hmin[i], r['hmin']))
if not worst < 1e-9:
    sys.exit('the stored rows are not repeated: largest difference %g' % worst)

t = np.concatenate([a for a, _ in s.rec]); rec = np.concatenate([b for _, b in s.rec])
ts = t - job.Tset
m = (ts >= (SLOTS[0] - 0.05) * M.SLOT) & (ts <= (SLOTS[-1] + 1.05) * M.SLOT)
i = np.nonzero(m)[0][::DEC]
T = ts[i]
slot = np.clip(np.floor(T / M.SLOT), 0, job.nslots - 1).astype(int)
wave = job.envelope(T + job.Tset) * np.sin(M.W0 * (T + job.Tset))            # times the clock voltage a g[slot] on TL and TR
n = len(CELLS)
amp = {e: np.array([job.rows[2 * c]['fast'][e] for c in range(n)]) for e in ('TL', 'TR')}      # arm P of every cell (arm N: the opposite)
g = np.array([stored[2 * c]['g'] for c in range(n)], float)
clock = {e: wave[:, None] * amp[e][None] * g[:, slot].T for e in amp}         # [time][cell]
np.savez_compressed(
    OUT, names=np.array(names), group=GROUP, cells=np.array(CELLS), slots=np.array(SLOTS), slot_units=M.SLOT, unit_ps=M.PS, read_end=42.864, period_units=M.TC, clock_amplitude=0.26,
    t=T, clock_TR=clock['TR'].astype(np.float32), clock_TL=clock['TL'].astype(np.float32), strip_right=rec[i][:, :, 5].astype(np.float32), strip_left=rec[i][:, :, 6].astype(np.float32),
    y=res['S'][:, 1], trit=np.array([stored[2 * c]['trit'][1] for c in range(n)]), zero=np.array([stored[2 * c]['zero'] or '' for c in range(n)]), g=g,
    levels=np.array([stored[k]['levels'][1] for k in range(2 * n)]), largest_difference=worst)
print('largest difference of all outputs %.1e; written %s, %d kB: %d times' % (worst, os.path.basename(OUT), os.path.getsize(OUT) // 1024, len(T)))
