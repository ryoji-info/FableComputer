# F5 - Two cells, two ports: the stored noise-free drain phasors of the final design and the frozen read axes.
# (a) the arm phasors for bit 0 and bit 1 (both codes) and the unshifted cell (first code); (b) the difference port Z_A - Z_B
# for the four input pairs with the SUM axis and its two thresholds; (c) the sum port Z_A + Z_B with the CARRY and OR axis
# (one axis, two thresholds).
# Sources (all through fc6_data.json, written by extract_data.py): first code gain/r2/runs/grid/gridC.json rows G09_A_nf,
# G09_B_nf at read end 42.864 with the axes of gain/r3/design3.json (D1; th_S in degrees); second code
# phase/r3/runs/arm_A.json group G09 kind nf with phase/r3/runs/axes_r3.json (D1); unshifted cell: gain/r3/post_r6.json R7.
# Phases are against the clock: y = Im(Z exp(i w0 t)), t absolute (gain/code/ha/g_lib.py ph). Exact diagram: every point and
# line is drawn at its stored value; one unit of density = the same length on both axes of a panel.
import sys, os, math, cmath
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc6_common as C
from fc6_common import COL, FS, LW, text, rtext, line, arrow, rect

D = C.load_data()
Wd, Hd = 2400, 2800
C.new_scene(Wd, Hd)
bA, bB = D['bitsA'], D['bitsB']
PAIRS = [(0, 0), (0, 1), (1, 0), (1, 1)]


def means(code):
    ZA = [complex(*z) for z in D[code]['ZA']]; ZB = [complex(*z) for z in D[code]['ZB']]
    out = {}
    for p in PAIRS:
        ks = [k for k in range(1, 17) if (bA[k], bB[k]) == p]
        out[p] = (sum(ZA[k] for k in ks) / len(ks), sum(ZB[k] for k in ks) / len(ks))
    return out


M1, M2 = means('first'), means('second')
ax1, ax2 = D['first']['axes'], D['second']['axes']
GRID = '#E6E6E6'


def axes_cross(ch, xt, yt, xlabel='real part', ylabel='imaginary part'):
    for v in xt:
        line([ch.P(v, ch.yr[0]), ch.P(v, ch.yr[1])], LW['thin'], GRID, z=0.1)
    for v in yt:
        line([ch.P(ch.xr[0], v), ch.P(ch.xr[1], v)], LW['thin'], GRID, z=0.1)
    line([ch.P(ch.xr[0], 0), ch.P(ch.xr[1], 0)], LW['thin'], COL['mid'], z=0.3)
    line([ch.P(0, ch.yr[0]), ch.P(0, ch.yr[1])], LW['thin'], COL['mid'], z=0.3)
    line(C.rect_pts(ch.x0, ch.y0, ch.w, ch.h), LW['thin'], COL['ink'], z=2.0, closed=True)
    for v in xt:
        text('%g' % v, ch.X(v), ch.y0 + ch.h + 18, FS['small'], COL['ink'], False, 'CENTER', 'TOP')
    for v in yt:
        text('%g' % v, ch.x0 - 18, ch.Y(v), FS['small'], COL['ink'], False, 'RIGHT', 'CENTER')
    text(xlabel, ch.x0 + ch.w / 2, ch.y0 + ch.h + 90, FS['small'], COL['ink'], False, 'CENTER', 'TOP')
    text(ylabel, ch.x0 - 140, ch.y0 + ch.h / 2, FS['small'], COL['ink'], False, 'CENTER', 'CENTER', rot=90)


def vec(ch, z, color, dash=False, width=LW['thick']):
    p0 = ch.P(0, 0); p1 = ch.P(z.real, z.imag)
    if dash:
        d = (p1[0] - p0[0], p1[1] - p0[1]); L = math.hypot(*d); u = (d[0] / L, d[1] / L)
        C.dashed_path([p0, (p1[0] - u[0] * 26, p1[1] - u[1] * 26)], width - 2, color, dash=20, gap=12, z=2.4)
        C.arrow((p1[0] - u[0] * 30, p1[1] - u[1] * 30), p1, 2, color, head=26, z=2.4)
    else:
        arrow(p0, p1, width, color, head=30, z=2.6)


# ------------------------------------------------------------------ (a) arm phasors
C.panel_letter('a', 60, 40, 'One arm: the drain phasor')
cha = C.Chart(260, 170, 800, 720, (-0.5, 0.5), (-0.6, 0.3))
axes_cross(cha, [-0.4, -0.2, 0, 0.2, 0.4], [-0.6, -0.4, -0.2, 0, 0.2])
arrow(cha.P(0, 0), cha.P(0.42, 0), LW['line'], COL['clock'], head=26, z=2.2)
text('clock', cha.X(0.30), cha.Y(0) - 34, FS['small'], COL['clock'], True, 'CENTER', 'CENTER')
z0_1 = M1[(0, 0)][0]; z1_1 = M1[(1, 1)][0]
z0_2 = M2[(0, 0)][0]; z1_2 = M2[(1, 1)][0]
zu = cmath.rect(D['r6_first']['R7']['R6s+0.00']['absZ'], math.radians(D['r6_first']['R7']['R6s+0.00']['phase_deg']))
arrow(cha.P(0, 0), cha.P(zu.real, zu.imag), LW['line'], COL['light'], head=24, z=2.0)
vec(cha, z0_2, COL['bit0'], dash=True); vec(cha, z1_2, COL['bit1'], dash=True)
vec(cha, z0_1, COL['bit0']); vec(cha, z1_1, COL['bit1'])
p = cha.P(z0_1.real, z0_1.imag); text('bit 0', p[0] - 20, p[1] + 34, FS['label'], COL['bit0'], True, 'RIGHT', 'CENTER')
p = cha.P(z1_1.real, z1_1.imag); text('bit 1', p[0] + 26, p[1] + 26, FS['label'], COL['bit1'], True, 'LEFT', 'CENTER')
p = cha.P(zu.real, zu.imag); text('no shift', p[0] - 4, p[1] + 40, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')
# arc between bit 0 and bit 1 (first code)
a0, a1 = cmath.phase(z0_1), cmath.phase(z1_1)
r = 0.26
arc = [cha.P(r * math.cos(a0 + (a1 - a0) * k / 40), r * math.sin(a0 + (a1 - a0) * k / 40)) for k in range(41)]
line(arc, LW['thin'], COL['ink'], z=2.8)
# round B: the label sits below the arc, between the unshifted phasor (grey) and the bit-1 arrows, clear of every line
al = math.radians(-93.0)
text('%.1f\u00b0' % math.degrees(a1 - a0), cha.X(0.335 * math.cos(al)), cha.Y(0.335 * math.sin(al)), FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
# legend for (a)
lx, ly = 1110, 200
C.multiline(['Final design, read end 10.60 ps,',
             'no noise. Phase against the clock.'], lx, ly, FS['small'], COL['ink'])
items = [('first code: bit 0 %.3f at %.1f\u00b0' % (abs(z0_1), math.degrees(a0)), COL['bit0'], False),
         ('first code: bit 1 %.3f at %.1f\u00b0' % (abs(z1_1), math.degrees(a1)), COL['bit1'], False),
         ('second code: bit 0 %.3f at %.1f\u00b0' % (abs(z0_2), math.degrees(cmath.phase(z0_2))), COL['bit0'], True),
         ('second code: bit 1 %.3f at %.1f\u00b0' % (abs(z1_2), math.degrees(cmath.phase(z1_2))), COL['bit1'], True),
         ('no shift (first code): %.3f at %.1f\u00b0' % (abs(zu), math.degrees(cmath.phase(zu))), COL['light'], None)]
for i, (s, c, ds) in enumerate(items):
    y = ly + 190 + i * 74
    if ds is None:
        line([(lx, y), (lx + 90, y)], LW['line'], c, z=2)
    elif ds:
        C.dashed_path([(lx, y), (lx + 90, y)], LW['thick'] - 2, c, dash=20, gap=12)
    else:
        line([(lx, y), (lx + 90, y)], LW['thick'], c, z=2)
    text(s, lx + 115, y, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('Density in units of the rest density.', lx, ly + 190 + 5 * 74 + 10, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
text('Solid: first code. Dashed: second code.', lx, ly + 190 + 6 * 74, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')

# ------------------------------------------------------------------ (b) difference port
yb = 1060
C.panel_letter('b', 60, yb, 'Difference port: reads SUM')
chb = C.Chart(260, yb + 130, 800, 400, (-0.5, 0.5), (-0.25, 0.25))
axes_cross(chb, [-0.4, -0.2, 0, 0.2, 0.4], [-0.2, 0, 0.2])
th = math.radians(ax1['th_S'])
u = complex(math.cos(th), math.sin(th)); n = 1j * u
line([chb.P((-0.5 * u).real, (-0.5 * u).imag), chb.P((0.5 * u).real, (0.5 * u).imag)], LW['line'], COL['ink'], z=1.5)
for sgn in (-1, 1):
    c0 = sgn * ax1['c_S'] * u
    C.dashed_path([chb.P((c0 - 0.24 * n).real, (c0 - 0.24 * n).imag), chb.P((c0 + 0.24 * n).real, (c0 + 0.24 * n).imag)],
                  LW['line'], COL['ink'], dash=18, gap=12, z=1.6)
for code, Mx, op in (('first', M1, False), ('second', M2, True)):
    for pr in PAIRS:
        zd = Mx[pr][0] - Mx[pr][1]
        P = chb.P(zd.real, zd.imag)
        col = COL['bit1'] if pr[0] != pr[1] else COL['bit0']
        C.marker(P[0], P[1], 'circle' if not op else 'square', col, r=20 if not op else 17, z=3.0 + (0.5 if op else 0), open_=op)
P = chb.P(M1[(1, 0)][0].real - M1[(1, 0)][1].real, 0); text('(1,0)', P[0], chb.Y(0) - 60, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
P = chb.P(M1[(0, 1)][0].real - M1[(0, 1)][1].real, 0); text('(0,1)', P[0], chb.Y(0) - 60, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
rect(chb.X(0) - 115, chb.Y(0) + 62 - 30, 230, 60, COL['white'], z=4.0)   # round B: the axis line no longer runs through the label
text('(0,0), (1,1)', chb.X(0), chb.Y(0) + 62, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
lx, ly = 1110, yb + 130
C.multiline(['Solid line: the SUM axis (%.1f\u00b0).' % ax1['th_S'],
             'Dashed: the thresholds, |projection| = %.3f' % ax1['c_S'],
             '(first code; second code %.3f at %.1f\u00b0).' % (ax2['c_S'], ax2['th_S']),
             'SUM = 1 outside the two dashed lines.',
             'Amber: SUM = 1; teal: SUM = 0.',
             'Equal bits: the waves cancel (< 0.001).',
             'Margin = half the gap: %.3f (first code),' % ax1['m_S'],
             '%.3f (second code).' % ax2['m_S']], lx, ly, FS['small'], COL['ink'], lead=1.32)

# ------------------------------------------------------------------ (c) sum port
# the scan stores this axis counted from 0 to 360 degrees; the legend gives it as the SUM axis is given, from -180 to 180
signed = lambda a: a - 360.0 if a > 180.0 else a
yc = 1770
C.panel_letter('c', 60, yc, 'Sum port: reads CARRY and OR on one axis')
chc = C.Chart(260, yc + 130, 800, 720, (-0.7, 0.3), (-0.85, 0.05))   # equal scale: 900 px per unit on both axes
axes_cross(chc, [-0.6, -0.4, -0.2, 0, 0.2], [-0.8, -0.6, -0.4, -0.2, 0])
th = math.radians(ax1['th_C'])
u = complex(math.cos(th), math.sin(th)); n = 1j * u
line([chc.P((-0.7 * u).real, (-0.7 * u).imag), chc.P((0.3 * u).real, (0.3 * u).imag)], LW['line'], COL['ink'], z=1.5)
for cval, lab in ((ax1['c_C'], 'CARRY'), (ax1['c_O'], 'OR')):
    c0 = cval * u
    C.dashed_path([chc.P((c0 + 0.04 * n).real, (c0 + 0.04 * n).imag), chc.P((c0 - 0.84 * n).real, (c0 - 0.84 * n).imag)],
                  LW['line'], COL['ink'], dash=18, gap=12, z=1.6)
    text(lab, chc.X(c0.real) + 16, chc.Y(-0.13), FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
names = {(0, 0): 'none', (0, 1): 'one', (1, 0): 'one', (1, 1): 'two'}
for code, Mx, op in (('first', M1, False), ('second', M2, True)):
    for pr in PAIRS:
        zp = Mx[pr][0] + Mx[pr][1]
        P = chc.P(zp.real, zp.imag)
        col = COL['bit0'] if pr == (0, 0) else (COL['bit1'] if pr == (1, 1) else COL['mid'])
        C.marker(P[0], P[1], 'circle' if not op else 'square', col, r=20 if not op else 17, z=3.0 + (0.5 if op else 0), open_=op)
        if not op and pr != (1, 0):
            v = (zp * u.conjugate()).real
            C.dashed_path([P, chc.P((v * u).real, (v * u).imag)], LW['thin'], COL['mid'], dash=8, gap=8, z=1.2)
            text({(0, 0): 'none', (0, 1): 'one', (1, 1): 'two'}[pr], P[0] - (20 if pr == (1, 1) else 0), P[1] + 66,
                 FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
lx, ly = 1130, yc + 130
C.multiline(['Solid line: the axis of CARRY and OR',
             '(%.1f\u00b0; second code %.1f\u00b0).' % (signed(ax1['th_C']), signed(ax2['th_C'])),
             'Dotted: projections, one per count of ones.',
             'Dashed: CARRY threshold %+.3f' % ax1['c_C'],
             '(between one and two ones), OR',
             'threshold %+.3f (between none and one).' % ax1['c_O'],
             'Margins %.3f / %.3f (first code),' % (ax1['m_C'], ax1['m_O']),
             '%.3f / %.3f (second code).' % (ax2['m_C'], ax2['m_O']),
             'Filled circles: first code; open squares:',
             'second code. Ports are ideal; no wiring.'], lx, ly, FS['small'], COL['ink'], lead=1.32)
C.finish('F5')
