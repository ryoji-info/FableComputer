# Fact checker C, second sitting: how much the wave for unequal bits of the final arm depends on the width of the soft
# steps (10 nm from 10 to 90 % in every run of the study). Weak clock, linear equations, the design program's own
# solver (model2\design\lin2.py) read as it is; only the width WE is changed in memory. Nothing is written there.
# usage: edge_check.py            (python -B)
import math, os, sys, io
sys.dont_write_bytecode = True
os.environ.setdefault('OMP_NUM_THREADS', '2')
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'design'))
import par
import core
import core2
import lin
import lin2

P = core2.arm(len_=(240.0, 60.0, 85.0), lc=160.0, gc=0.5279, Si=(-0.20, 1.0), So=(1.0, 0.20))
TAU = {0.85: par.TAU, 0.40: 0.40e-12 * par.F0 * 1e12 / 1.0}
# friction time in model units: 0.85 ps = 3.4359 units -> 0.40 ps = 1.6169 units (Table A1 of the paper)
TAU[0.40] = par.TAU * 0.40 / 0.85


def setw(nm):
    w = nm / par.LU / (2 * math.atanh(0.8))
    for m in (par, core, core2, lin, lin2):
        if hasattr(m, 'WE'):
            m.WE = w


def D(ps, N):
    y = [complex(lin2.Lin(dict(core2.held(P, b), A=1.0), N, tau=TAU[ps]).answer(1j * par.W0)[0]) for b in (0, 1)]
    return abs(y[1] - y[0]), y


for ps in (0.85, 0.40):
    ref = None
    for nm in (10.0, 20.0, 15.0, 7.5, 5.0, 3.0, 2.0):
        setw(nm)
        v = [D(ps, N)[0] for N in (400, 800, 1600)]
        if ref is None:
            ref = v[-1]
        print('friction %.2f ps  steps %4.1f nm wide:  wave for unequal bits per clock  %.4f %.4f %.4f (400, 800, 1600 cells per half)   against 10 nm %.3f' % (ps, nm, *v, v[-1] / ref))
setw(10.0)
