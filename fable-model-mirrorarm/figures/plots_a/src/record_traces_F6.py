# record_traces_F6.py - the one run of a model behind the figures F5 (a) and F6: it repeats four stored arm rows of the first code (round 3,
# set HS-85: the half adder with the strip read at 0.85 ps, clock 0.260, test group 17: arms a and b with thermal noise, and the same two arms
# without noise) and records what the stored rows do not hold: the clock, the levels of the S gates, the density at the two ends in time, and
# the density and the fluid speed along the arm during the read periods (the two rows without noise).
# It drives the first code's modules as they are (cell4.py, sim4.py, arms4.py of model3\first); nothing in them is changed.
# Before anything is written, the outputs of all 17 slots at the three read ends are compared with the stored rows; the script stops if they
# differ by more than 1e-9.
#   python -B record_traces_F6.py <folder with cell4.py, sim4.py, arms4.py> <rows\random1_HS-85.json> <output .npz>
# On the processor: about two minutes with two threads.
import json, os, sys, time
sys.dont_write_bytecode = True
CODE, ROWS, OUT = sys.argv[1:4]
sys.path.insert(0, CODE)
import numpy as np
import cell4 as M
import sim4
from arms4 import ARM

GROUP, SLOTS = 17, (4, 5, 6, 7)                  # the group, and the four slots that are kept
CHUNK, DEC = 20, 8                               # steps between two profiles; every DEC-th record of the ends is kept (a record every 2 steps)

d = json.load(open(ROWS, encoding='utf-8'))
pick = [k for k, r in enumerate(d['rows']) if r['group'] == GROUP]
pick.sort(key=lambda k: (d['rows'][k]['noise_scale'], d['rows'][k]['arm']))
R0 = [d['rows'][k] for k in pick]
names = ['%s_%s' % (r['arm'], 'noise' if r['noise_scale'] else 'nf') for r in R0]
assert names == ['a_nf', 'b_nf', 'a_noise', 'b_noise'] and R0[0]['bits_of_slot'] == R0[2]['bits_of_slot'] and R0[1]['bits_of_slot'] == R0[3]['bits_of_slot']
h = d['job']
cell = M.Cell('mirror', h['lengths_nm'], h['stack_nm'], N=h['cells'], edge=h['k_edge_nm'], strip=h['strip_nm'], slit=h['slit_nm'])
same = ARM['A85S'].cell()
assert (same.x == cell.x).all() and (same.W['TR'] == cell.W['TR']).all()
rows = [dict({k: r[k] for k in ('form', 'fast', 'lv0', 'lv1', 'gc', 'lc', 'kappa', 'tau', 'W', 'seed')}, lam=r['levels'], noise=r['noise_scale']) for r in R0]
job = M.Job(cell, rows, 'G', nslots=h['slots'])
s = sim4.Sim(job)
read = M.Reader(job.reads, shape=(job.B, job.NY))
prof = []                                        # (step, h, u) during the read periods of the kept slots


def keep_profile(n, reader):
    t = n * job.dt - job.Tset
    k = int(np.floor(t / M.SLOT))
    if k in SLOTS and 38.5 <= t - k * M.SLOT <= 43.2:
        prof.append((n, s.h.copy(), sim4.speed_g(s.w, s.h)[0]))
    return False


t0 = time.time()
s.go(None, (read,), keep=True, chunk=CHUNK, after=keep_profile)
res = M.finish(job, read)
print('run: %d steps in %.0f s; rows lost: %d' % (s.n, time.time() - t0, int((~np.isnan(s.dead_t)).sum())))
worst = 0.0
for i, k in enumerate(pick):
    y = np.array(d['y_re'][k]) + 1j * np.array(d['y_im'][k])
    w = np.array(d['wall_re'][k]) + 1j * np.array(d['wall_im'][k])
    e1, e2 = np.abs(res['S'][i, :3] - y).max(), np.abs(res['Z'][i, :3] - w).max()
    worst = max(worst, e1, e2)
    print('%-28s largest difference of the 51 outputs from the stored row: strip read %.1e, wall read %.1e; largest speed %.12f (stored %.12f), lowest density %.12f (stored %.12f)'
          % (R0[i]['tag'], e1, e2, s.umax[i], d['umax'][k], s.hmin[i], d['hmin'][k]))
if not worst < 1e-9:
    sys.exit('the stored rows are not repeated: largest difference %g' % worst)

t = np.concatenate([a for a, _ in s.rec]); rec = np.concatenate([b for _, b in s.rec])
ts = t - job.Tset
m = (ts >= (SLOTS[0] - 0.05) * M.SLOT) & (ts <= (SLOTS[-1] + 1.05) * M.SLOT)
i = np.nonzero(m)[0][::DEC]
T = ts[i]
lev = np.stack([job.levels(int(round((x + job.Tset) / job.dt))) for x in T])          # [time][row][Si, SoL, SoR, T]
clock = job.envelope(T + job.Tset) * np.sin(M.W0 * (T + job.Tset))                    # times -A on TL, +A on TR
A = rows[0]['fast']['TR']
n = np.array([p[0] for p in prof]); tp = n * job.dt - job.Tset
hs = np.stack([1.0 + job.LV[r, k] @ job.WL for r in range(2) for k in SLOTS]).reshape(2, len(SLOTS), -1)      # rest density of arm a, b in each kept slot
swing = job.RV[:2, 0][:, None, :] / (np.sqrt(hs) * cell.K(hs))      # h_ref - h_s of the read (plan of round 2, 1.5): what the density follows of the clock voltage at once, as the factor of the clock's sine
np.savez_compressed(
    OUT, rows=np.array([r['tag'] for r in R0]), names=np.array(names), slots=np.array(SLOTS), slot_units=M.SLOT, unit_ps=M.PS, read_end=42.864, period_units=M.TC, clock_amplitude=A,
    t=T, clock_TR=(A * clock), clock_TL=(-A * clock), levels_a=lev[:, 0, :3], levels_b=lev[:, 1, :3], bits_a=np.array(R0[0]['bits_of_slot']), bits_b=np.array(R0[1]['bits_of_slot']),
    strip_right=rec[i][:, :, 5], strip_left=rec[i][:, :, 6], wall_right=rec[i][:, :, 2], wall_left=rec[i][:, :, 3],
    y_strip=res['S'][:, 1], y_wall=res['Z'][:, 1],
    x_nm=cell.x * M.LU, t_profiles=tp, h=np.stack([p[1][:2] for p in prof]).astype(np.float32), u=np.stack([p[2][:2] for p in prof]).astype(np.float32), rest_density=hs, clock_swing=swing, largest_difference=worst)
print('largest difference of all outputs %.1e; written %s, %d kB: %d times, %d profiles' % (worst, os.path.basename(OUT), os.path.getsize(OUT) // 1024, len(T), len(tp)))
