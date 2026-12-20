import sys, math
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'ref'))
import sbg_ref as R
SU = 2.3312e6
n0 = 1e16
def K_of(C, h=1.0):
    return (R.speed_eq1(h*n0, C)/SU)**2 / h
def g0(C):
    return 2.0*R.e**2*R.k_F(n0)/(math.pi*R.hbar*R.vF*C)
c = R.cap
for name, Cs, Cg in [('G0 2/2/2', c(2e-9)+c(2e-9), c(2e-9)+c(4e-9)), ('G1 5/5/5', c(5e-9)+c(5e-9), c(5e-9)+c(10e-9))]:
    print(name, 'K_S', K_of(Cs), 'K_gap', K_of(Cg), 'g0_S', g0(Cs), 'g0_gap', g0(Cg))
    print('  K_S(0.9)', K_of(Cs,0.9), 'K_S(1.1)', K_of(Cs,1.1), ' s_S/vF', R.speed_eq1(n0,Cs)/1e6, 's_gap/vF', R.speed_eq1(n0,Cg)/1e6)
# GI single gate 10nm
print('GI K', K_of(c(10e-9)), 'g0', g0(c(10e-9)))
# quarter-wave check G1: one-way time / carrier period
f0 = 1e12
for name,Ks,Kg,ls,lg in [('G0',0.240009,0.265803,109.967,68.936),('G1',0.361032,0.430922,136.056,85.290)]:
    t = 2*ls*1e-9/(math.sqrt(Ks)*SU) + lg*1e-9/(math.sqrt(Kg)*SU)
    print(name, 'one-way time x f0 =', t*f0)
# volts per unit sigma
for d in (2e-9,5e-9):
    print('V per sigma', d, R.e*n0/c(d))
