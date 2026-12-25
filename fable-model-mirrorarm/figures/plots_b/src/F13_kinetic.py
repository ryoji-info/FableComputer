# F13 - As modelled and as to be built: the kinetic check of the final arm (one program, not the two codes).
# (a) the wave for unequal bits against the factor by which every length along the arm is multiplied, with the electrons' own heat;
# (b) the three descriptions side by side at the nominal clocks (the kinetic one at zero temperature, at 353 K and hot), and what the heat takes;
# (c) the temperature of the electrons along the arm as to be built, for the two bits.
# Data: fc7_data.json, F13 (round 2's and round 3's physics check).
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc7_common as C
from fc7_common import COL, FS, LW, text, line, ptext, rect

D = C.load_data()['F13']
T0 = 84                                     # height of the line above all panels
Wd, Hd = 2400, 2990 + T0
C.new_scene(Wd, Hd)
SM = FS['small']
INK, MID, G1 = COL['ink'], COL['mid'], COL['one']
SHAPE = {'0.85': 'circle', '0.40': 'triangle'}

# =================================================================== (a)
text('Kinetic check of the final arm: one program, not the two codes', 60, 34, FS['title'], INK, True, 'LEFT', 'TOP')
C.panel_letter('a', 60, T0 + 50, 'The arm has to be built shorter than it was modelled')
text('Electrons with their own heat, cooling time 2.5 ps; clock 0.185 (0.85 ps) and 0.255 (0.40 ps).', 170, T0 + 130, SM, MID, False, 'LEFT', 'TOP')
X0, XW = 330, 1290
ch = C.Chart(X0, T0 + 262, XW, 550, (0.655, 1.03), (0.15, 0.68))
ch.frame([0.7, 0.76, 0.8, 0.9, 1.0], [0.2, 0.3, 0.4, 0.5, 0.6], 'factor on every length along the arm', 'wave for unequal bits', xfmt='%g', yfmt='%.1f', ylabel_dx=150)
ch.vline(0.76, INK, LW['line'], y0=ch.y0 - 6)
ch.vline(1.0, INK, LW['line'], y0=ch.y0 - 6)
text('as to be built', ch.X(0.76), ch.y0 - 36, SM, INK, True, 'CENTER', 'CENTER')
text('as modelled', ch.X(1.0), ch.y0 - 36, SM, INK, True, 'CENTER', 'CENTER')
for tau in ('0.85', '0.40'):
    fl = D['b'][tau]['graphene_law']
    C.dashed_path([(ch.X(0.655), ch.Y(fl)), (ch.X(1.0), ch.Y(fl))], LW['thin'], MID, dash=6, gap=12, z=1.2)
    C.mark(ch.X(1.0), ch.Y(fl), 'square', 1, r=17)
    for law, code in (('measured', 1), ('held', 2)):
        c = D['a_scan']['curves'][tau + ' ' + law]
        ch.series([q[0] for q in c], [q[1] for q in c], INK if code == 1 else G1, LW['line'], dash=(code == 2), z=2.4)
        for q in c:
            C.mark(ch.X(q[0]), ch.Y(q[1]), SHAPE[tau], code, r=15, color=INK if code == 1 else G1)
ptext('friction time 0.85 ps', ch.X(0.875), ch.Y(0.515), SM, INK, True, 'LEFT', 'CENTER')
ptext('friction time 0.40 ps', ch.X(0.775), ch.Y(0.247), SM, INK, True, 'LEFT', 'CENTER')
lx, ly = 1700, T0 + 274
C.mark(lx + 18, ly, 'square', 1, r=17)
for i, s in enumerate(('the model with graphene\u2019s', 'own law, as modelled:', '%.3f and %.3f' % (D['b']['0.85']['graphene_law'], D['b']['0.40']['graphene_law']))):
    text(s, lx + 56, ly + 56 * i, SM, INK, False, 'LEFT', 'CENTER')
ly += 200
text('Kinetic, hot electrons:', lx, ly, SM, INK, True, 'LEFT', 'CENTER')
line([(lx - 6, ly + 62), (lx + 84, ly + 62)], LW['line'], INK); C.mark(lx + 18, ly + 62, 'circle', 1, r=15); C.mark(lx + 60, ly + 62, 'triangle', 1, r=15)
for i, s in enumerate(('collisions as measured', '(0.083 ps \u00d7 353 K / T)')):
    text(s, lx + 104, ly + 62 + 56 * i, SM, INK, False, 'LEFT', 'CENTER')
yy = ly + 62 + 132
C.dashed_path([(lx - 6, yy), (lx + 84, yy)], LW['line'], G1, dash=16, gap=10); C.mark(lx + 18, yy, 'circle', 2, r=15, color=G1); C.mark(lx + 60, yy, 'triangle', 2, r=15, color=G1)
for i, s in enumerate(('collision time held at', '0.083 ps')):
    text(s, lx + 104, yy + 56 * i, SM, INK, False, 'LEFT', 'CENTER')

# =================================================================== (b)
yb = T0 + 1030
C.panel_letter('b', 60, yb, 'Three descriptions of the final arm, and what the heat takes')
cb = C.Chart(X0, yb + 150, 1950, 470, (0, 2), (0, 0.75))
cb.frame([], [0, 0.2, 0.4, 0.6], None, 'wave for unequal bits', yfmt='%.1f', ylabel_dx=150)
BW = 128
NAMES = (('model\u2019s', 'drift law'), ('graphene\u2019s', 'own law'), ('kinetic,', '0 K'), ('kinetic,', '353 K'), ('kinetic,', 'hot'))
for i, tau in enumerate(('0.85', '0.40')):
    q = D['b'][tau]
    hot = q['hot']
    vals = (q['model_law'], q['graphene_law'], q['zero_temperature'], q['cold']['D'], hot['2.5']['D'])
    for k, v in enumerate(vals):
        xc = cb.X(i + 0.5 + (k - 2) * 0.19)
        x = xc - BW / 2
        if k < 2:
            rect(x, cb.Y(v), BW, cb.Y(0) - cb.Y(v), COL['light'], z=1.5)
        else:
            rect(x, cb.Y(v), BW, cb.Y(0) - cb.Y(v), INK if k == 4 else G1, z=1.5)
        top = v
        if k == 4:
            lo, hi = min(hot[s]['D'] for s in hot), max(hot[s]['D'] for s in hot)
            line([(xc, cb.Y(lo)), (xc, cb.Y(v) + 2)], LW['thick'], COL['white'], z=1.9)
            line([(xc, cb.Y(v)), (xc, cb.Y(hi))], LW['thick'], INK, z=1.9)
            line([(xc - 22, cb.Y(lo)), (xc + 22, cb.Y(lo))], LW['thick'], COL['white'], z=1.9)
            line([(xc - 22, cb.Y(hi)), (xc + 22, cb.Y(hi))], LW['thick'], INK, z=1.9)
            top = hi
        ptext('%.3f' % v, xc, cb.Y(top) - 34, SM, INK, k == 4, 'CENTER', 'CENTER')
        for j, s in enumerate(NAMES[k]):
            text(s, xc, cb.y0 + cb.h + 18 + 54 * j, SM, INK, False, 'CENTER', 'TOP')
    cost = [1 - hot[s]['D'] / q['cold']['D'] for s in ('2.5', '1.0', '5.0')]
    text('friction time %s ps' % tau, cb.X(i + 0.5) - 20, cb.y0 - 20, SM, INK, True, 'RIGHT', 'CENTER')
    text('heat takes %.0f %% (%.0f to %.0f %%)' % (100 * cost[0], 100 * min(cost), 100 * max(cost)), cb.X(i + 0.5) + 10, cb.y0 - 20, SM, INK, False, 'LEFT', 'CENTER')
line([(cb.X(1), cb.y0 - 40), (cb.X(1), cb.y0 + cb.h + 130)], LW['thin'], COL['light'], z=0.4)
text('The two laws: lengths as modelled. Kinetic: arm cut for its own wave, \u00d7 0.914 at 0 K, \u00d7 0.86 (0.85 ps) and \u00d7 0.82 (0.40 ps) at 353 K,',
     60, cb.y0 + cb.h + 166, SM, MID, False, 'LEFT', 'CENTER')
text('\u00d7 0.76 hot (as to be built). Hot: cooling time 2.5 ps, bar from 1 to 5 ps. The heat is counted from 353 K.',
     60, cb.y0 + cb.h + 224, SM, MID, False, 'LEFT', 'CENTER')

# =================================================================== (c)
yc = T0 + 1976
C.panel_letter('c', 60, yc, 'Temperature of the electrons in the arm as to be built')
YR = (300, 860)
W1, HC = 640, 500
Lx = {k: D['arm']['factor'] * D['arm']['lengths_nm'][n] for k, n in (('inner', 'inner_S'), ('gap', 'gap'), ('outer', 'outer_S'))}
for i, tau in enumerate(('0.85', '0.40')):
    q = D['c'][tau]
    ct = C.Chart(X0 + i * 1060, yc + 176, W1, HC, (-300, 300), YR)
    ct.frame([-200, 0, 200], [300, 400, 500, 600, 700, 800], None, 'temperature (K)' if i == 0 else None, ylabel_dx=170)
    text('friction time %s ps' % tau, ct.x0, ct.y0 - 40, SM, INK, True, 'LEFT', 'CENTER')
    x2 = ct.x0 + W1
    for v in (400, 500, 600, 700, 800):                                    # the same scale goes on to the two columns on the right
        line([(x2, ct.Y(v)), (x2 + 230, ct.Y(v))], LW['thin'], COL['grid'], z=0.2)
    C.dashed_path([(ct.x0, ct.Y(353)), (x2 + 230, ct.Y(353))], LW['line'], INK, dash=16, gap=12, z=1.1)
    ptext('lattice, 353 K', ct.x0 + 24, ct.Y(353) - 34, SM, INK, False, 'LEFT', 'CENTER')
    x = q['x_nm']
    for bit, col, dash, dy, xb in ((0, COL['bit0'], True, 52, 66), (1, COL['bit1'], False, -50, 164)):      # bit 0 dashed, bit 1 full, as in F5
        p = {s: q['profiles']['bit%d cooling %s' % (bit, s)] for s in ('1', '2.5', '5')}
        ct.series(x, p['2.5']['T'], col, 10, dash=dash, z=2.6, pattern=(44, 16))
        ptext('bit %d' % bit, ct.X(-150), ct.Y(p['2.5']['mean']) + dy, SM, INK, True, 'CENTER', 'CENTER')
        # on the right: mean over the arm for cooling times of 1, 2.5 and 5 ps, and the hottest place and moment
        xx = x2 + xb
        m = [p[s]['mean'] for s in ('1', '2.5', '5')]
        rect(xx - 17, ct.Y(max(m)), 34, ct.Y(min(m)) - ct.Y(max(m)), C.tint(col, 0.45), z=1.6)
        line([(xx - 30, ct.Y(m[1])), (xx + 30, ct.Y(m[1]))], 10, col, z=2.0)
        C.cross(xx, ct.Y(p['2.5']['hottest']), 14, INK, 6)
        text('bit %d' % bit, xx, ct.y0 + HC + 22, SM, INK, False, 'CENTER', 'TOP')
    # the gates under the arm, to scale along x
    ys = ct.y0 + HC + 104
    for a, b in ((-Lx['inner'], Lx['inner']), (-Lx['inner'] - Lx['gap'] - Lx['outer'], -Lx['inner'] - Lx['gap']), (Lx['inner'] + Lx['gap'], Lx['inner'] + Lx['gap'] + Lx['outer'])):
        rect(ct.X(a), ys, ct.X(b) - ct.X(a), 26, COL['s'], z=1.5)
    text('inner S gate', ct.X(0), ys + 40, SM, INK, False, 'CENTER', 'TOP')
    text('outer', ct.X(-260), ys + 40, SM, INK, False, 'CENTER', 'TOP')
    text('outer', ct.X(260), ys + 40, SM, INK, False, 'CENTER', 'TOP')
    text('place along the arm (nm)', ct.X(0), ys + 98, SM, INK, False, 'CENTER', 'TOP')
text('Lines and marks: cooling time 2.5 ps. Pale columns: mean over the arm for cooling times of 1 to 5 ps. Crosses: hottest place and moment.',
     60, yc + 176 + HC + 296, SM, MID, False, 'LEFT', 'CENTER')
C.finish('F13')
