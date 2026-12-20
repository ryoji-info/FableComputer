# Package HA: driver for R11 (Windows or Linux, NVIDIA GPU). Runs the listed jobs of study/ha/r11_jobs with ha_run.py on CUDA, one after the
# other, each until complete (ha_run.py checkpoints every 2 minutes and resumes; a finished job is skipped). Outputs in study/ha/r11_out.
# usage:  python study/ha/ha_r11.py check            (step 1: GPU against the stored cloud CPU results)
#         python study/ha/ha_r11.py all              (every job in R11_JOBS.txt order)
#         python study/ha/ha_r11.py <job> [<job> ...]
import os, sys, subprocess, time
D = os.path.dirname(os.path.abspath(__file__))
ORDER = ['r11_ha1_x0.95_f0_s64', 'r11_ha1_x0.85_f0_s64', 'r11_ha1_x1.05_f0_s64', 'r11_ha1_x0.95_f3b_s64', 'r11_ha1_x0.95_f0_MC159_s16', 'r11_pg_x0.95_s32'] + \
        [f'r11_scan_x{0.80 + 0.025 * k:.3f}_f0' for k in range(13)] + \
        [j[:-5] for j in sorted(os.listdir(os.path.join(D, 'r11_jobs'))) if j.startswith('r11_acc') or j.startswith('r11_dual')] + \
        ['r11_ha1long_x0.95_f0']
env = dict(os.environ, HA_DEVICE=os.environ.get('HA_DEVICE', 'cuda'), HA_JOBS=os.path.join(D, 'r11_jobs'), HA_OUT=os.path.join(D, 'r11_out'),
           T2_CASE='1thz', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')


def run(job):
    log = open(os.path.join(D, 'r11_out', job + '.log'), 'a')
    for piece in range(200):
        t0 = time.time()
        rc = subprocess.call([sys.executable, os.path.join(D, 'ha_run.py'), job, '100000'], env=env, stdout=log, stderr=subprocess.STDOUT)
        print(f'{job}: piece {piece} rc {rc} {time.time() - t0:.0f} s', flush=True)
        if rc != 3:
            return rc
    return 3


if __name__ == '__main__':
    os.makedirs(os.path.join(D, 'r11_out'), exist_ok=True)
    args = sys.argv[1:]
    if args == ['check']:
        ok = True
        for job, ref in (('reg', 'res/reg.json'), ('ha1_x0.95_f0', 'res/ha1_x0.95_f0.json')):
            if run(job) != 0:
                print('FAILED to run', job); sys.exit(1)
            rc = subprocess.call([sys.executable, os.path.join(D, 'ha_check.py'), os.path.join(D, 'r11_out', job + '.json'), os.path.join(D, ref), '1e-6'])
            ok = ok and rc == 0
        print('CHECK', 'PASSED' if ok else 'FAILED: do not run the large jobs; push r11_out and say so'); sys.exit(0 if ok else 1)
    jobs = ORDER if args == ['all'] else args
    for j in jobs:
        if run(j) != 0:
            print('job did not finish:', j)
