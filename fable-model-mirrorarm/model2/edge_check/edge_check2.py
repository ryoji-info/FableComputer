# Fact checker C, second sitting: the same question as edge_check.py at the nominal clocks (0.185 and 0.255), in time,
# with the design program itself (model2\design\core2.py, switch(): two slots, both changes of the bit, no noise, law G).
# Only the width of the soft steps is changed in memory. Nothing is written in the study's folders.
# usage: edge_check2.py <cells per half> <width in nm> [<width> ...]      (python -B, in the background)
import math, os, sys, io, time
sys.dont_write_bytecode = True
os.environ.setdefault('OMP_NUM_THREADS', '3')
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'design'))
import torch
import par
import core
import core2
torch.set_num_threads(3)

P = core2.arm(len_=(240.0, 60.0, 85.0), lc=160.0, gc=0.5279, Si=(-0.20, 1.0), So=(1.0, 0.20))
N = int(sys.argv[1])
for nm in [float(v) for v in sys.argv[2:]]:
    w = nm / par.LU / (2 * math.atanh(0.8))
    for m in (par, core, core2):
        if hasattr(m, 'WE'):
            m.WE = w
    t = time.time()
    q = core2.switch([dict(P, A=A, tau=par.TAU * ps / 0.85) for ps, A in ((0.85, 0.185), (0.40, 0.255))], N=N, start=0.0)
    for i, ps in enumerate((0.85, 0.40)):
        print('%d cells per half, steps %4.1f nm, friction %.2f ps: wave for unequal bits %.4f, largest speed %.4f, lowest density %.4f' % (
            N, nm, ps, float(q['D'][i, 1]), float(q['u'][i]), float(q['h'][i])))
    print('   %.0f s, %s' % (time.time() - t, time.strftime('%H:%M:%S')))
