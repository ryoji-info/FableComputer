# F11 - The control without the drift current: (a) the drain phasors of the two bit states of the final design (bias 0.5 of the
# threshold, clock 0.060) and (b) of the same half adder without the drift current, at the clock that each code chose;
# (c) the smaller figure of merit of SUM and CARRY and (d) the largest fluid speed against the clock, on the tuning rows
# without drift, with the final design's values at its own clock.
# Sources (through fc6_data.json 'f11', written by extract_data.py): control/choice.json (tuning tables and choice of both codes,
#   made by control/run_control.py), control/first/tune.json and control/second/tune.json (phasors of the noise-free rows);
#   the final design: gain/r2/grid_tune.json point G09, phase/r3/r3.json item R1 design G09 (F, umax), and the phasors of F5.
# Phases are against the clock (as in F5). One unit of density = the same length on both axes, and the same in (a) and (b).
# Rule: the clock with the largest smaller F among those whose fluid speed stays at or under 0.386 (the paper's Appendix C, rule 9).
import sys, os, math, cmath
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc6_common as C
from fc6_common import COL, FS, LW, text, line, arrow, rect

D = C.load_data()['f11']
Wd, Hd = 2400, 2000
C.new_scene(Wd, Hd)
GRID = '#E6E6E6'
CEIL, ADM = 0.429, 0.386
cz = lambda z: complex(*z)


def vec(ch, z, color, dash=False, width=LW['thick']):
    p0 = ch.P(0, 0); p1 = ch.P(z.real, z.imag)
    d = (p1[0] - p0[0], p1[1] - p0[1]); L = math.hypot(*d); u = (d[0] / L, d[1] / L)
    if dash:
        C.dashed_path([p0, (p1[0] - u[0] * 26, p1[1] - u[1] * 26)], width - 2, color, dash=20, gap=12, z=2.4)
        arrow((p1[0] - u[0] * 30, p1[1] - u[1] * 30), p1, 2, color, head=26, z=2.4)
    else:
        arrow(p0, p1, width, color, head=30, z=2.6)


def phasors(x0, y0, first, second):
    """chart with the two bit phasors of both codes; first, second = dict(Z0, Z1)"""
    ch = C.Chart(x0, y0, 800, 640, (-0.50, 0.50), (-0.68, 0.12))
    for v in (-0.4, -0.2, 0, 0.2, 0.4):
        line([ch.P(v, ch.yr[0]), ch.P(v, ch.yr[1])], LW['thin'], GRID, z=0.1)
        text('%g' % v, ch.X(v), ch.y0 + ch.h + 18, FS['small'], COL['ink'], False, 'CENTER', 'TOP')
    for v in (-0.6, -0.4, -0.2, 0):
        line([ch.P(ch.xr[0], v), ch.P(ch.xr[1], v)], LW['thin'], GRID, z=0.1)
        text('%g' % v, ch.x0 - 18, ch.Y(v), FS['small'], COL['ink'], False, 'RIGHT', 'CENTER')
    line([ch.P(ch.xr[0], 0), ch.P(ch.xr[1], 0)], LW['thin'], COL['mid'], z=0.3)
    line([ch.P(0, ch.yr[0]), ch.P(0, ch.yr[1])], LW['thin'], COL['mid'], z=0.3)
    line(C.rect_pts(ch.x0, ch.y0, ch.w, ch.h), LW['thin'], COL['ink'], z=2.0, closed=True)
    arrow(ch.P(0, 0), ch.P(0.40, 0), LW['line'], COL['clock'], head=26, z=2.2)
    text('clock', ch.X(0.28), ch.Y(0) - 34, FS['small'], COL['clock'], True, 'CENTER', 'CENTER')
    vec(ch, second[0], COL['bit0'], True); vec(ch, second[1], COL['bit1'], True)
    vec(ch, first[0], COL['bit0']); vec(ch, first[1], COL['bit1'])
    # the wave of unequal bits: the distance between the two tips (first code)
    p, q = ch.P(first[0].real, first[0].imag), ch.P(first[1].real, first[1].imag)
    d = (q[0] - p[0], q[1] - p[1]); L = math.hypot(*d); u = (d[0] / L, d[1] / L)
    arrow((p[0] + u[0] * 12, p[1] + u[1] * 12), (q[0] - u[0] * 12, q[1] - u[1] * 12), LW['line'], COL['ink'], head=22, both=True, z=2.9)
    return ch, p, q


def lines_of(first, second):
    a = lambda z0, z1: math.degrees(cmath.phase(z1 / z0))
    return ['first code: sizes %.2f and %.2f, %.1f\u00b0 apart' % (abs(first[0]), abs(first[1]), a(*first)),
            'second code: sizes %.2f and %.2f, %.1f\u00b0 apart' % (abs(second[0]), abs(second[1]), a(*second))]


X1, X2, Y1 = 220, 1430, 170
des1, des2 = [cz(z) for z in D['design']['first']['Z']], [cz(z) for z in D['design']['second']['Z']]
con1, con2 = [cz(z) for z in D['first']['Z']], [cz(z) for z in D['second']['Z']]
c1, c2 = D['first']['clock'], D['second']['clock']
C.panel_letter('a', 60, 40, 'With the drift current (final design)')
ch, p, q = phasors(X1, Y1, des1, des2)
text('bit 0', p[0] - 24, p[1] + 6, FS['label'], COL['bit0'], True, 'RIGHT', 'CENTER')
text('bit 1', q[0] + 24, q[1] + 6, FS['label'], COL['bit1'], True, 'LEFT', 'CENTER')
text('%.3f' % abs(des1[1] - des1[0]), (p[0] + q[0]) / 2 + 12, max(p[1], q[1]) + 44, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
yl = ch.y0 + ch.h + 100
C.multiline(['bias 0.5 of the threshold, clock 0.060'] + lines_of(des1, des2), X1 - 120, yl, FS['small'], COL['ink'])
C.panel_letter('b', X2 - 160, 40, 'Without the drift current')
ch, p, q = phasors(X2, Y1, con1, con2)
text('bit 0', p[0] - 24, p[1] + 6, FS['label'], COL['bit0'], True, 'RIGHT', 'CENTER')
text('bit 1', q[0] + 48, q[1] + 6, FS['label'], COL['bit1'], True, 'LEFT', 'CENTER')
text('%.3f' % abs(con1[1] - con1[0]), (p[0] + q[0]) / 2 + 6, max(p[1], q[1]) + 44, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
s = 'no drift, clock %.3f in both codes' % c1 if abs(c1 - c2) < 1e-9 else 'no drift, clock %.3f (first), %.3f (second code)' % (c1, c2)
C.multiline([s] + lines_of(con1, con2), X2 - 120, yl, FS['small'], COL['ink'])

# ------------------------------------------------------------------ (c) F and (d) fluid speed against the clock
Y2 = 1330
CODES = ((D['first'], D['design']['first'], COL['code1'], False), (D['second'], D['design']['second'], COL['code2'], True))


def curve(ch, key):
    for d, des, col, op in CODES:
        xs = [r['clock'] for r in d['tuning']]; ys = [r[key] for r in d['tuning']]
        ch.series(xs, ys, col, LW['line'], dash=op)
        for x, y in zip(xs, ys):
            C.marker(ch.X(x), ch.Y(y), 'circle', col, r=15, z=3.2 + (0.4 if op else 0), open_=op)
        C.marker(ch.X(0.060), ch.Y(des[key]), 'diamond', col, r=20, z=3.9 + (0.2 if op else 0), open_=op)


C.panel_letter('c', 60, Y2 - 130, 'Smaller F of SUM and CARRY')
chc = C.Chart(X1, Y2, 860, 400, (0.05, 0.15), (0, 18))
chc.frame([0.06, 0.08, 0.10, 0.12, 0.14], [0, 4, 8, 12, 16], 'clock / rest density', None, xfmt='%.2f')
curve(chc, 'F')
text('final design,', chc.X(0.0640), chc.Y(13.6), FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
text('with drift', chc.X(0.0640), chc.Y(13.6) + 56, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
C.panel_letter('d', X2 - 160, Y2 - 130, 'Largest fluid speed, thermal noise')
chd = C.Chart(X2, Y2, 860, 400, (0.05, 0.15), (0.18, 0.47))
chd.frame([0.06, 0.08, 0.10, 0.12, 0.14], [0.20, 0.25, 0.30, 0.35, 0.40], 'clock / rest density', None, xfmt='%.2f', yfmt='%.2f')
line([chd.P(0.05, CEIL), chd.P(0.15, CEIL)], LW['thick'], COL['ink'], z=1.1)
line([chd.P(0.05, ADM), chd.P(0.15, ADM)], LW['thin'], COL['ink'], z=1.1)
text('velocity ceiling 0.429', chd.X(0.0515), chd.Y(CEIL) - 34, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
text('limit of the rule 0.386', chd.X(0.0760), chd.Y(ADM) + 34, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
curve(chd, 'umax')
yy = Y2 + 400 + 190
line([(X1 - 120, yy), (X1 - 30, yy)], LW['line'], COL['code1']); C.marker(X1 - 75, yy, 'circle', COL['code1'], r=15, z=3.2)
text('first code (arrows: solid)', X1, yy, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
C.dashed_path([(X1 + 690, yy), (X1 + 780, yy)], LW['line'], COL['code2'], dash=16, gap=10)
C.marker(X1 + 735, yy, 'circle', COL['code2'], r=15, z=3.2, open_=True)
text('second code (arrows: dashed)', X1 + 810, yy, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
C.marker(X1 + 1580, yy, 'diamond', COL['code1'], r=20, z=3.2); C.marker(X1 + 1630, yy, 'diamond', COL['code2'], r=20, z=3.4, open_=True)
text('final design', X1 + 1670, yy, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
C.finish('F11')
