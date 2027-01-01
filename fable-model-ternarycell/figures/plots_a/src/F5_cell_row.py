# F5 - How a cell multiplies and a row adds.  (a) The outputs of the four arm states in the plane of the phasor and the three values of a cell
# on the read axis, both codes, both friction times.  (b) The read of a row of 16 cells: every counted test read of the first code at thermal
# noise, in the plane turned so that the read axis runs to the right, with the thresholds of the two decodings; the second code as rings.
# (c) The error of a read for 1, 16 and 64 cells as histograms.
# Data: fc8_data.json, block F5 (held arms of test T0; stored arm rows of the sets R-SG).  Nothing is drawn by hand but the words.
import sys, os, math, cmath
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc8_common as C
from fc8_common import COL, FS, LW, text, line, arrow, rect, minus

D = C.block('F5')
Wd, Hd = 2400, 2830
C.new_scene(Wd, Hd)
SM = FS['small']
FRS = ('0.85', '0.40')
GROUND = '#F4F4F2'
AMB = COL['amb']


def pair(fmt, a, b):
    """two numbers: first code ; second code"""
    return minus((fmt % a) + ' ; ' + (fmt % b))


# ================================================================== (a) arms and cell in the plane of the phasor
C.panel_letter('a', 60, 40, 'The outputs of the arms, and the three values of a cell')
SC, YC = 430.0, 480
for fr, xc in zip(FRS, (640, 1770)):
    d1, d2 = D['arms'][fr]['first'], D['arms'][fr]['second']
    P = lambda z: (xc + SC * z.real, YC - SC * z.imag)
    a1 = {k: complex(*v) for k, v in d1['a'].items()}
    a2 = {k: complex(*v) for k, v in d2['a'].items()}
    S1, S2 = d1['step'] * cmath.exp(1j * math.radians(d1['theta_deg'])), d2['step'] * cmath.exp(1j * math.radians(d2['theta_deg']))
    text('friction time %s ps' % fr, xc - 580, 190, SM, COL['ink'], True, 'LEFT', 'CENTER')
    # the read axis
    u = S1 / abs(S1)
    arrow(P(-0.80 * u), P(0.80 * u), LW['thin'], COL['mid'], head=20, z=0.6)
    q = P(0.80 * u)
    text('read axis', q[0] + 14, q[1] + 12, SM, COL['mid'], False, 'LEFT', 'CENTER')
    # the sums: weight +1 = P high + N low, weight -1 = P low + N high (dashed: the second arrow moved to the tip of the first)
    for tip, end in ((a1['PH'], S1), (a1['NL'], S1), (a1['PL'], -S1), (a1['NH'], -S1)):
        C.dashed(P(tip), P(end), LW['thin'], COL['light'], dash=14, gap=9, z=0.8)
    # the four arrows (first code) and the rings (second code)
    for k, col in (('PH', COL['plus']), ('PL', COL['minus']), ('NH', COL['plus']), ('NL', COL['minus'])):
        z = a1[k]; tip = P(z); o = P(0)
        if k[0] == 'P':
            arrow(o, tip, LW['thick'], col, head=28, z=3.0)
        else:                                                    # arm N: a dashed shaft
            L = math.hypot(tip[0] - o[0], tip[1] - o[1]); e = ((tip[0] - o[0]) / L, (tip[1] - o[1]) / L)
            C.dashed(o, (tip[0] - 26 * e[0], tip[1] - 26 * e[1]), LW['thick'], col, dash=24, gap=12, z=3.0)
            C.poly([tip, (tip[0] - 28 * e[0] - 11.2 * e[1], tip[1] - 28 * e[1] + 11.2 * e[0]), (tip[0] - 28 * e[0] + 11.2 * e[1], tip[1] - 28 * e[1] - 11.2 * e[0])], col, 3.1)
        r2 = P(a2[k])
        C.ring(r2[0], r2[1], 19, 4.0, COL['code2'], z=3.6, n=40)
        C.note_mark('arms %s first' % fr, k, d1['a'][k], *tip, axis='xy', chart=dict(xc=xc, yc=YC, sc=SC))
        C.note_mark('arms %s second' % fr, k, d2['a'][k], *r2, axis='xy', chart=dict(xc=xc, yc=YC, sc=SC))
    for k, word, dx, dy, ax in (('PH', 'P high', -30, 6, 'RIGHT'), ('PL', 'P low', -30, 8, 'RIGHT'), ('NH', 'N high', 30, -6, 'LEFT'), ('NL', 'N low', 30, -8, 'LEFT')):
        q = P(a1[k])
        text(word, q[0] + dx, q[1] + dy, SM, AMB if k[1] == 'H' else COL['minus'], True, ax, 'CENTER')
    # the cell: -1, 0, +1 step on the axis
    for v, sgn in ((1, 1), (-1, -1), (0, 0)):
        q, q2 = P(v * S1), P(v * S2)
        C.circle(q[0], q[1], 13, COL['ink'], z=4.0)
        if v:
            C.ring(q2[0], q2[1], 21, 4.0, COL['code2'], z=4.2, n=40)
            C.note_mark('cell %s first' % fr, '%+d step' % v, v * d1['step'], *q, axis='r', chart=dict(xc=xc, yc=YC, sc=SC))
            C.note_mark('cell %s second' % fr, '%+d step' % v, v * d2['step'], *q2, axis='r', chart=dict(xc=xc, yc=YC, sc=SC))
    q = P(S1); C.trit_chip(q[0] + 86, q[1] - 14, 1, w=92, h=58)
    q = P(-S1); C.trit_chip(q[0] - 86, q[1] + 14, -1, w=92, h=58)
    C.trit_chip(xc - 78, YC - 6, 0, w=66, h=58)
    # the clock's direction
    arrow((xc + 16, YC), (xc + 112, YC), LW['line'], COL['clock'], head=20, z=3.0)
    C.ptext('clock', xc + 126, YC, SM, COL['clock'], True, 'LEFT', 'CENTER', pad=6, gz=0.9)
    # one step, along the axis
    nrm = u * 1j * -34 / SC                                      # 34 px below the axis
    A_, B_ = P(nrm), P(S1 + nrm)
    arrow(A_, B_, 3.0, COL['ink'], head=16, headw=12, z=2.0, both=True)
    m = P(S1 * 0.60 + nrm * 1.95)
    text('1 step', m[0], m[1], SM, COL['ink'], False, 'CENTER', 'CENTER', rot=d1['theta_deg'])
    C.cover(m[0] - 90, m[1] - 90, m[0] + 90, m[1] + 90)
    text('one step: %s' % pair('%.3f', d1['step'], d2['step']), xc - 580, YC + 330, SM, COL['ink'], False, 'LEFT', 'CENTER')
    text('its angle: %s\u00b0' % pair('%.1f', d1['theta_deg'], d2['theta_deg']), xc - 20, YC + 330, SM, COL['ink'], False, 'LEFT', 'CENTER')
y = YC + 402
for x, t, s in ((60, 1, 'P high + N low'), (640, -1, 'P low + N high'), (1220, 0, 'both high, or both low')):
    C.trit_chip(x + 46, y, t, w=92, h=58)
    text(s, x + 110, y, SM, COL['ink'], False, 'LEFT', 'CENTER')
text('input ' + minus('-1') + ': all opposite', 1880, y, SM, COL['clock'], False, 'LEFT', 'CENTER')

# ================================================================== (b) a row of 16 cells
YB = y + 78
C.panel_letter('b', 60, YB, 'The read of a row of 16 cells: 1,024 reads at thermal noise')
text('An even number of weights that are not zero gives an even count, an odd number an odd count.', 170, YB + 108, SM, COL['mid'], False, 'LEFT', 'CENTER')
STEP, X0, SH, CMAX = 90.0, 1322.0, 100, 11             # px per step; px of the count 0; height of a strip; largest count drawn
yy = YB + 150
XA, XB = X0 - (CMAX + 0.55) * STEP, X0 + (CMAX + 0.55) * STEP
for par, word in ((0, 'even'), (1, 'odd')):
    text('count, ' + word, 60, yy + 26, SM, COL['ink'], True, 'LEFT', 'CENTER')
    valid = [c for c in range(-CMAX, CMAX + 1) if c % 2 == par]
    for c in valid:
        text(minus('%d' % c), X0 + c * STEP, yy + 26, SM, COL['ink'], True, 'CENTER', 'CENTER')
    yy += 58
    for fr in FRS:
        f, s = D['reads16'][fr]['first'], D['reads16'][fr]['second']
        ym = yy + SH / 2
        rect(XA, yy, XB - XA, SH, GROUND, z=0.05)
        arrow((XA, ym), (XB + 14, ym), LW['thin'], COL['light'], head=18, z=0.6)
        text('%s ps' % fr, 60, ym, SM, COL['ink'], False, 'LEFT', 'CENTER')
        for k in range(-CMAX, CMAX + 1):                       # thresholds: the nearest count at every half step, the parity rule at the counts of the other parity
            if k > -CMAX - 1:
                C.dashed((X0 + (k - 0.5) * STEP, ym - 26), (X0 + (k - 0.5) * STEP, ym + 26), 3.0, COL['mid'], dash=8, gap=6, z=1.0)
            if k % 2 != par:
                line([(X0 + k * STEP, yy + 4), (X0 + k * STEP, yy + SH - 4)], LW['line'], COL['ink'], z=1.2)
        C.dashed((X0 + (CMAX + 0.5) * STEP, ym - 26), (X0 + (CMAX + 0.5) * STEP, ym + 26), 3.0, COL['mid'], dash=8, gap=6, z=1.0)
        pts = [(X0 + v * STEP, ym - w * STEP) for v, w, n in zip(f['v'], f['w'], f['n']) if n % 2 == par]
        C.dots(pts, 3.0, COL['cloud'], z=2.0)
        assert len(pts) == f['n_even' if par == 0 else 'n_odd']
        have = s['counts_even' if par == 0 else 'counts_odd']
        for c in have:                                         # second code: three times its spread around every count that occurred
            n = 40
            C.line([(X0 + c * STEP + 3 * s['spread'] * STEP * math.cos(2 * math.pi * k / n), ym + 3 * s['spread_across'] * STEP * math.sin(2 * math.pi * k / n)) for k in range(n)], 3.0, COL['code2'], z=2.8, closed=True)
        C.note_mark('reads16 %s first %s' % (fr, word), 'first three reads', [[f['v'][i], f['w'][i], f['n'][i]] for i in range(3)], X0, ym, axis='strip', chart=dict(step=STEP))
        yy += SH + 10
    yy += 8
for fr in FRS:
    f, s = D['reads16'][fr]['first'], D['reads16'][fr]['second']
    assert [f[k] for k in ('wrong_plain', 'wrong_parity')] + [s[k] for k in ('wrong_plain', 'wrong_parity')] == [0, 0, 0, 0] and f['reads'] == s['reads'] == 1024
    text('%s ps' % fr, 60, yy + 24, SM, COL['ink'], True, 'LEFT', 'CENTER')
    text('spread %s steps;  F %s nearest count, %s parity rule;  wrong with either rule: 0 ; 0' % (pair('%.3f', f['spread'], s['spread']), pair('%.1f', f['F_plain'], s['F_plain']), pair('%.1f', f['F_parity'], s['F_parity'])),
         250, yy + 24, SM, COL['ink'], False, 'LEFT', 'CENTER')
    yy += 60

# ================================================================== (c) the error of a read, for 1, 16 and 64 cells
YCC = yy + 44
C.panel_letter('c', 60, YCC, 'The error of a read (read minus count) for rows of 1, 16 and 64 cells')
text('Thermal noise. With the parity rule no read of these rows is wrong in either code.', 170, YCC + 108, SM, COL['mid'], False, 'LEFT', 'CENTER')
top = YCC + 190
RH, GAP, CW, XR = 118, 18, 590, 1.12
for j, fr in enumerate(FRS):
    x0 = 60 + j * 1180
    text('friction time %s ps' % fr, x0 + 205 + CW / 2, top, SM, COL['ink'], True, 'CENTER', 'CENTER')
    text('spread, steps', x0 + 205 + CW + 26, top - 14, SM, COL['ink'], False, 'LEFT', 'CENTER')
    text('wrong, nearest', x0 + 205 + CW + 26, top + 44, SM, COL['mid'], False, 'LEFT', 'CENTER')
    yr = top + 86
    for K in (1, 16, 64):
        ch = C.Chart(x0 + 205, yr, CW, RH, (-XR, XR), (0, 1.08), name='hist %s %d' % (fr, K))
        rect(ch.x0, ch.y0, ch.w, ch.h, GROUND, z=0.05)
        text('1 cell' if K == 1 else '%d cells' % K, x0, yr + RH / 2, SM, COL['ink'], True, 'LEFT', 'CENTER')
        h1, h2 = D['hist'][fr][str(K)]['first'], D['hist'][fr][str(K)]['second']
        top1 = float(max(h1['counts'] + h2['counts']))
        # first code: filled steps
        pts = [(ch.X(h1['first_edge']), ch.Y(0))]
        for i, n in enumerate(h1['counts']):
            a, b = h1['first_edge'] + i * h1['bin'], h1['first_edge'] + (i + 1) * h1['bin']
            pts += [(ch.X(a), ch.Y(n / top1)), (ch.X(b), ch.Y(n / top1))]
        pts.append((ch.X(h1['first_edge'] + len(h1['counts']) * h1['bin']), ch.Y(0)))
        q = [pts[0]]
        for p in pts[1:]:
            if math.hypot(p[0] - q[-1][0], p[1] - q[-1][1]) > 1e-6:
                q.append(p)
        for i, n in enumerate(h1['counts']):                    # one rectangle for each bin
            if n:
                a = h1['first_edge'] + i * h1['bin']
                rect(ch.X(a), ch.Y(n / top1), ch.w * h1['bin'] / (2 * XR), ch.y0 + ch.h - ch.Y(n / top1), COL['cloud'], z=1.5)
        # second code: an open outline
        out = [(ch.X(h2['first_edge']), ch.Y(0))]
        for i, n in enumerate(h2['counts']):
            a, b = h2['first_edge'] + i * h2['bin'], h2['first_edge'] + (i + 1) * h2['bin']
            for p in ((ch.X(a), ch.Y(n / top1)), (ch.X(b), ch.Y(n / top1))):
                if math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 1e-6:
                    out.append(p)
        line(out, 3.5, COL['code2'], z=2.6)
        for code, h in (('first', h1), ('second', h2)):
            i = max(range(len(h['counts'])), key=lambda k: h['counts'][k])
            C.note_mark('hist %s K=%d %s' % (fr, K, code), 'highest bin, centre %.3f' % (h['first_edge'] + (i + 0.5) * h['bin']), h['counts'][i], ch.X(h['first_edge'] + (i + 0.5) * h['bin']), ch.Y(h['counts'][i] / top1), chart=dict(name=ch.name, y0=ch.y0, h=ch.h, yr=[0, 1.08 * top1], ylog=False))
        line([(ch.x0, ch.y0 + ch.h), (ch.x0 + ch.w, ch.y0 + ch.h)], LW['thin'], COL['mid'], z=2.0)
        for v in (-0.5, 0.5):
            C.dashed((ch.X(v), ch.y0), (ch.X(v), ch.y0 + ch.h), 3.0, COL['mid'], dash=8, gap=6, z=2.2)
        for v in (-1, 1):
            line([(ch.X(v), ch.y0), (ch.X(v), ch.y0 + ch.h)], LW['line'], COL['ink'], z=2.2)
        xt = ch.x0 + ch.w + 26
        text(pair('%.3f', h1['spread'], h2['spread']), xt, yr + RH / 2 - 30, SM, COL['ink'], False, 'LEFT', 'CENTER')
        assert h1['reads'] == h2['reads'] and h1['wrong_parity'] == h2['wrong_parity'] == 0
        bad = h1['wrong_plain'] + h2['wrong_plain'] > 0
        text('%d ; %d of %s' % (h1['wrong_plain'], h2['wrong_plain'], format(h1['reads'], ',')), xt, yr + RH / 2 + 30, SM, COL['bad'] if bad else COL['mid'], bad, 'LEFT', 'CENTER')
        yr += RH + GAP
    yb = yr - GAP
    for v in (-1, -0.5, 0, 0.5, 1):
        line([(ch.X(v), yb), (ch.X(v), yb + 14)], LW['thin'], COL['ink'], z=2.0)
        text(minus('%g' % v), ch.X(v), yb + 22, SM, COL['ink'], False, 'CENTER', 'TOP')
    text('read minus count (steps)', ch.x0 + ch.w / 2, yb + 84, SM, COL['ink'], False, 'CENTER', 'TOP')

# ================================================================== legend
yl = yb + 190
text('first code:', 60, yl, SM, COL['ink'], True, 'LEFT', 'CENTER')
arrow((345, yl), (425, yl), LW['thick'], COL['ink'], head=26, z=3.0)
C.circle(455, yl, 13, COL['ink'], z=3)
C.dots([(520 + 7.5 * math.cos(k * 2.4) * math.sqrt(k), yl + 7.5 * math.sin(k * 2.4) * math.sqrt(k)) for k in range(12)], 3.0, COL['cloud'], z=2.0)
rect(576, yl - 20, 60, 40, COL['cloud'], z=1.0)
text('second code:', 720, yl, SM, COL['ink'], True, 'LEFT', 'CENTER')
C.ring(1075, yl, 19, 4.0, COL['code2'], z=3.6, n=40)
line([(1122, yl + 20), (1122, yl - 20), (1182, yl - 20), (1182, yl + 20)], 3.5, COL['code2'], z=2.6)
text('two numbers: first ; second code', 1290, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
yl += 64
text('thresholds:', 60, yl, SM, COL['ink'], True, 'LEFT', 'CENTER')
line([(350, yl - 26), (350, yl + 26)], LW['line'], COL['ink'], z=2)
text('parity rule', 376, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
C.dashed((700, yl - 26), (700, yl + 26), 3.0, COL['mid'], dash=8, gap=6, z=2)
text('nearest count', 726, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
text('rings in (b): three times the spread', 1290, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
print('FC8 F5: (b) at %d, (c) at %d, legend ends at %d of %d' % (YB, YCC, yl + 30, Hd))
C.finish('F5')
