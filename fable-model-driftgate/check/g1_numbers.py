import sys, math
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import tm_check as T, tm_stack as S
for st in ((2,2,2),(5,5,5)):
    c = S.cell_stack(st)
    print(st, "lengths nm:", [round(x[0]*T.LU_NM, 3) for x in c], "total", round(sum(x[0] for x in c)*T.LU_NM, 3), "K:", [round(x[1], 6) for x in c], "speeds/vF:", [round(math.sqrt(x[1])/T.VF, 4) for x in c])
c = T.cell_g0()
print("Part V G0 one-way time", sum(L/math.sqrt(K) for L, K, h in c), "quarter", 1/(4*T.F0))
# the K rule at shifted densities for the two stacks (S stretch)
for d, nm in ((T.par(2,2), "2/2 S"), (T.par(5,5), "5/5 S")):
    for hs in (0.8, 0.9, 1.0, 1.1, 1.2):
        print(nm, "hs", hs, "speed/vF", round(T.speed_eq1(d, hs)/T.VF, 5), "K", round(T.stiffness(d, hs), 6))
