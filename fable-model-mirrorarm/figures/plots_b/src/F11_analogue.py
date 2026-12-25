# F11 - Part II's analogue unit on the arm: levels between the bits as inputs, widths as weights, thresholds as comparators.
# (a) output of one held arm against the level of its S gates, both friction times, both codes, and the straight line of an ideal arm;
# (b) one arm as a comparator: share of reads above two thresholds against the input, thermal noise;
# (c) the 2-bit ladder at the weight 0.7: 25 points, the two thresholds, wrong symbols of 40 reads per point, both codes, 0.85 ps;
# (d) counts of this study (both codes) beside those of the author's earlier study (unpublished).
# Data: fc7_data.json, F11.  The arm is A85 (final arm); the smooth curves of (b) are the normal distribution with the measured width and shift.
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc7_common as C
from fc7_common import COL, FS, LW, text, line, ptext, rect

D = C.load_data()['F11']
Wd, Hd = 2400, 3040
C.new_scene(Wd, Hd)
SM = FS['small']
INK, MID, G1, C2 = COL['ink'], COL['mid'], COL['one'], COL['code2']

# =================================================================== (a) the table of the standard arm
C.panel_letter('a', 60, 36, 'What one arm gives for a level')
ca = C.Chart(250, 190, 830, 560, (0, 1), (-1.08, 1.08))
ca.frame([0, 0.25, 0.5, 0.75, 1], [-1, -0.5, 0, 0.5, 1], 'level \u03bb of the S gates', 'output u', yfmt='%.1f', ylabel_dx=150)
C.dashed_path([ca.P(0, -1), ca.P(1, 1)], LW['line'], MID, dash=7, gap=12, z=1.4)
for tau, sh in (('0.85', 'circle'), ('0.40', 'triangle')):
    q = D['a'][tau]
    ca.series(q['first']['lam'], q['first']['u'], INK, LW['line'], z=2.2)
    for i in range(4, 40, 4):
        C.mark(ca.X(q['second']['lam'][i]), ca.Y(q['second']['u'][i]), sh, 2, r=13)
ptext('friction time 0.85 ps', ca.X(0.985), ca.Y(-0.68), SM, INK, True, 'RIGHT', 'CENTER')
ptext('friction time 0.40 ps', ca.X(0.03), ca.Y(0.66), SM, INK, True, 'LEFT', 'CENTER')
C.bit_chip(ca.X(0), ca.y0 + ca.h + 118, 0, w=62, h=54)
C.bit_chip(ca.X(1), ca.y0 + ca.h + 118, 1, w=62, h=54)
C.circle(ca.X(0), ca.Y(-1), 13, INK, z=3.6); C.circle(ca.X(1), ca.Y(1), 13, INK, z=3.6)
yl = ca.y0 + ca.h + 190
line([(60, yl), (130, yl)], LW['line'], INK); text('first code', 146, yl, SM, INK, False, 'LEFT', 'CENTER')
C.mark(430, yl, 'circle', 2, r=13); C.mark(466, yl, 'triangle', 2, r=13); text('second code', 494, yl, SM, INK, False, 'LEFT', 'CENTER')
C.dashed_path([(830, yl), (904, yl)], LW['line'], MID, dash=7, gap=12); text('ideal arm', 922, yl, SM, INK, False, 'LEFT', 'CENTER')

# =================================================================== (b) comparator
C.panel_letter('b', 1270, 36, 'One arm as a comparator')
cb = C.Chart(1500, 190, 830, 560, (-0.25, 0.65), (-0.06, 1.06))
cb.frame([-0.2, 0, 0.2, 0.4, 0.6], [0, 0.5, 1], 'input x', 'share above threshold', yfmt='%g', ylabel_dx=130)
phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
B = D['b']
for r, name in ((0.0, '0.000'), (1 / 3, '0.333')):
    for tau, w, dash in (('0.85', LW['line'], False), ('0.40', LW['thin'], True)):
        q = B[tau]['first']
        xs = [-0.25 + 0.9 * i / 360 for i in range(361)]
        cb.series(xs, [phi((x + q['shift'] - r) / q['width']) for x in xs], INK if not dash else MID, w, dash=dash, z=2.1, pattern=(14, 9))
    for code, key, o in ((1, 'first', -9), (2, 'second', 9)):
        q = B['0.85'][key]
        for x, s in zip(q['x'], q['share'][name]):
            if -0.21 < x < 0.61:
                C.mark(cb.X(x) + o, cb.Y(s), 'circle', code, r=12)
text('threshold 0', cb.X(0) + 0, cb.y0 - 34, SM, INK, True, 'CENTER', 'CENTER')
text('threshold 1/3', cb.X(1 / 3) + 40, cb.y0 - 34, SM, INK, True, 'CENTER', 'CENTER')
f, s_ = B['0.85'], B['0.40']
C.mark(1307, yl, 'circle', 1, r=12); C.mark(1343, yl, 'circle', 2, r=12)
text('counted, first; second code, 0.85 ps', 1376, yl, SM, INK, False, 'LEFT', 'CENTER')
line([(1290, yl + 60), (1360, yl + 60)], LW['line'], INK)
text('0.85 ps, width %.4f; %.4f' % (f['first']['width'], f['second']['width']), 1376, yl + 60, SM, INK, False, 'LEFT', 'CENTER')
C.dashed_path([(1290, yl + 120), (1360, yl + 120)], LW['thin'], MID, dash=14, gap=9)
text('0.40 ps, width %.4f; %.4f' % (s_['first']['width'], s_['second']['width']), 1376, yl + 120, SM, INK, False, 'LEFT', 'CENTER')
text('Thermal noise. Lines: normal distribution of this width.', 1290, yl + 180, SM, MID, False, 'LEFT', 'CENTER')
text('Held levels, without noise; standard width.', 60, yl + 60, SM, MID, False, 'LEFT', 'CENTER')
text('Bit 0 is level 0, bit 1 is level 1.', 60, yl + 120, SM, MID, False, 'LEFT', 'CENTER')

# =================================================================== (c) the 2-bit ladder
yc = 1196
C.panel_letter('c', 60, yc, 'Part II\u2019s 2-bit ladder at the weight 0.7: wrong symbols of 40 reads at each input')
T = D['c']['T']
a_, b_ = math.sqrt(0.7), math.sqrt(0.3)
xr, yr = (-1.35, 1.35), (-1.3, 1.3)
WC, HC = 900, 620
OFF = {(-1.0, 0.5): (-20, 44), (0.5, 0.0): (-42, 44), (-0.5, 0.0): (42, -44), (1.0, -1.0): (0, 40), (0.0, -1.0): (-14, 40), (0.0, 1.0): (14, -40), (1.0, -0.5): (20, -44)}
for i, (var, tt) in enumerate((('corrected', 'corrected: level from each arm\u2019s table'), ('uncorrected', 'uncorrected: level in proportion to the input'))):
    cc = C.Chart(250 + i * 1150, yc + 170, WC, HC, xr, yr)
    # the two outer symbols on a grey ground, the middle one white
    lineat = lambda y, xb: (y - b_ * xb) / a_
    for s in (1, -1):
        p1 = (lineat(s * T, s * yr[1]), s * yr[1])
        xe = s * xr[1]
        p2 = (xe, (s * T - a_ * xe) / b_)
        C.poly([cc.P(*p1), cc.P(xe, s * yr[1]), cc.P(*p2)], '#ECECEC', z=0.15)
        line([cc.P(*p1), cc.P(*p2)], 4, INK, z=1.2)
    cc.frame([-1, -0.5, 0, 0.5, 1], [-1, -0.5, 0, 0.5, 1], 'input A (weight 0.7)', 'input B (weight 0.3)' if i == 0 else None, xfmt='%g', yfmt='%g', grid=False, ylabel_dx=150)
    text(tt, cc.x0, cc.y0 - 36, SM, INK, True, 'LEFT', 'CENTER')
    for (x, y), s in (((0.75, 0.75), 'symbol 2'), ((-0.49, 0.75), 'symbol 1'), ((-0.75, -0.75), 'symbol 0')):
        text(s, cc.X(x), cc.Y(y), SM, MID, False, 'CENTER', 'CENTER')
    m = {c: {(q[0], q[1]): q[2] for q in D['c']['0.85'][var][c]['1']['misses']} for c in ('first', 'second')}
    for xa in (-1.0, -0.5, 0.0, 0.5, 1.0):
        for xb in (-1.0, -0.5, 0.0, 0.5, 1.0):
            n1, n2 = m['first'].get((xa, xb), 0), m['second'].get((xa, xb), 0)
            if n1 + n2 == 0:
                C.ring(cc.X(xa), cc.Y(xb), 7, 3, INK, z=2.0)
            else:
                C.circle(cc.X(xa), cc.Y(xb), 9, INK, z=2.2)
                dx, dy = OFF[(xa, xb)]
                text('%d; %d' % (n1, n2), cc.X(xa) + dx, cc.Y(xb) + dy, SM, INK, True, 'CENTER', 'CENTER')
yn = yc + 170 + HC + 172
C.ring(76, yn, 8, 3, INK, z=2.0); text('no wrong symbol in either code', 104, yn, SM, INK, False, 'LEFT', 'CENTER')
C.circle(890, yn, 9, INK, z=2.0); text('wrong symbols, first; second code. Thermal noise, 0.85 ps.', 916, yn, SM, INK, False, 'LEFT', 'CENTER')

# =================================================================== (d) counts
yd = yn + 100
C.panel_letter('d', 60, yd, 'Wrong symbols of the ladder at the weight 0.7: this study and an earlier one')
XT = (60, 900, 1210, 1850)
for x, s in zip(XT[1:], ('no noise', 'thermal noise', 'twice the noise')):
    text(s, x, yd + 118, SM, INK, True, 'LEFT', 'CENTER')
fmt = lambda n: '{:,}'.format(n)
E = D['earlier']


def cell(a, b, n, share):
    """counts of the two codes (b None: one code only) of n reads each, and the share of both together (without a share, a may be the words '3 or 4')"""
    s = ('%s; %d of %s' % (a, b, fmt(n))) if b is not None else '%s of %s' % (a, fmt(n))
    if not share:
        return s
    k, m = a + (b or 0), n * (1 if b is None else 2)
    pm = (2000 * k + m) // (2 * m)                    # tenths of a percent, ties rounded up (whole numbers, no binary fractions)
    return s + '  (%d.%d %%)' % (pm // 10, pm % 10)


y = yd + 112
for var, head in (('corrected', 'corrected inputs (this study: level from each arm\u2019s table)'), ('uncorrected', 'uncorrected inputs (this study: level in proportion to the input)')):
    y += 80
    line([(60, y - 40), (2340, y - 40)], LW['thin'], COL['light'], z=0.5)
    text(head, 60, y, SM, INK, True, 'LEFT', 'CENTER')
    for tau in ('0.85', '0.40'):
        y += 60
        q = D['c'][tau][var]
        text('this study, %s ps' % tau, 100, y, SM, INK, False, 'LEFT', 'CENTER')
        for x, ns in zip(XT[1:], ('0', '1', '2')):
            u, v = q['first'][ns], q['second'][ns]
            assert u['reads'] == v['reads']
            text(cell(u['wrong'], v['wrong'], u['reads'], ns != '0'), x, y, SM, INK, False, 'LEFT', 'CENTER')
    y += 60
    e = E[var]
    text('the author\u2019s earlier study' + (' (one code only)' if e['second'] is None else ''), 100, y, SM, G1, False, 'LEFT', 'CENTER')
    for k, x in enumerate(XT[1:]):
        text(cell(e['first'][k][0], e['second'][k][0] if e['second'] else None, e['first'][k][1], k > 0), x, y, SM, G1, False, 'LEFT', 'CENTER')
y += 42
line([(60, y), (2340, y)], LW['thin'], COL['light'], z=0.5)
text('First; second code; in brackets the share of both together. The two set-ups differ: see the text.', 60, y + 44, SM, MID, False, 'LEFT', 'CENTER')
C.finish('F11')
