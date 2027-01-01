# F8 - Unequal arms, the trim, and the weight on one gate.  (a) The fixed error of a row of 16 cells against the scatter of the arms' length:
# the design program without and with a trim, both codes at 1 % without a trim, the thermal noise of the row.  (b) Wrong reads of the rows
# with unequal arms, both codes.  (c) The shift of the inner S gate that brings a zero cell back to zero, and the part across the read axis
# that is left, both codes.  (d) The share of the step that is kept with the weight on the inner S gate alone, both codes.  (e) All errors
# of a budget drawn at once (the design program).
# Data: fc8_data.json, block F8.
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc8_common as C
from fc8_common import COL, FS, LW, text, line, rect, minus

D = C.block('F8')
Wd, Hd = 2400, 2830
C.new_scene(Wd, Hd)
SM = FS['small']
FRS = ('0.85', '0.40')
XCOL = (270, 1440)
CW = 890
ONE = COL['one']


def where(ch, **k):
    return dict(name=ch.name, y0=ch.y0, h=ch.h, yr=list(ch.yr), ylog=ch.ylog, **k)


# ================================================================== (a) the fixed error against the scatter of the length
C.panel_letter('a', 60, 40, 'Arms of unequal length put a fixed error on a row of 16 cells')
yl = 154
STY = {'none': ('square', None), 'one': ('triangle', (22, 14)), 'two': ('diamond', (8, 9))}
x = 60
text('design program:', x, yl, SM, COL['mid'], True, 'LEFT', 'CENTER')
for key, x, words in (('none', 520, 'no trim'), ('one', 900, 'longer arm trimmed, one shift'), ('two', 1720, 'a shift for each level set')):
    if STY[key][1]:
        C.dashed_path([(x - 40, yl), (x + 40, yl)], LW['line'], ONE, dash=STY[key][1][0], gap=STY[key][1][1], z=2)
    else:
        line([(x - 40, yl), (x + 40, yl)], LW['line'], ONE, z=2)
    C.marker(x, yl, STY[key][0], ONE, r=13, z=3)
    text(words, x + 58, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
yl += 64
text('two codes, no trim:', 60, yl, SM, COL['ink'], True, 'LEFT', 'CENTER')
C.nested(594, yl, yl, 'circle')
text('without noise', 630, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
C.nested(1014, yl, yl, 'triangle')
text('with thermal noise', 1050, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
text('filled: first code, outline: second code', 1532, yl, SM, COL['mid'], False, 'LEFT', 'CENTER')
PH, Y1 = 362, yl + 110
for j, fr in enumerate(FRS):
    d = D['scatter'][fr]
    ch = C.Chart(XCOL[j], Y1, CW, PH, (0.42, 2.4), (0.0036, 1.0), xlog=True, ylog=True, name='scatter ' + fr)
    text('friction time %s ps' % fr, XCOL[j] + CW / 2, Y1 - 42, SM, COL['ink'], True, 'CENTER', 'CENTER')
    ch.frame((0.5, 1, 2), (0.01, 0.03, 0.1, 0.3, 1), 'scatter of the length (standard deviation, %)', 'error of a read, steps' if j == 0 else None, ylabel_dx=170)
    th = [D['codes16'][fr][c]['equal_arms'] for c in ('first', 'second')]
    yt = ch.Y(sum(th) / 2)
    rect(ch.x0 + 2, yt, ch.w - 2, ch.y0 + ch.h - yt, '#EDEDEB', z=0.1)
    line([(ch.x0, yt), (ch.x0 + ch.w, yt)], LW['thin'], COL['mid'], z=1.0)
    text('below the thermal noise of the row: %s' % (minus('%.3f ; %.3f' % tuple(th))), ch.x0 + ch.w - 14, ch.Y(0.0053), SM, COL['mid'], False, 'RIGHT', 'CENTER')
    yh = ch.Y(0.5)
    C.dashed((ch.x0, yh), (ch.x0 + ch.w, yh), 3.0, COL['mid'], dash=8, gap=6, z=1.0)
    text('threshold of the nearest count', ch.x0 + 14, yh - 22, SM, COL['mid'], False, 'LEFT', 'CENTER')
    for key in ('none', 'one', 'two'):
        shape, dash = STY[key]
        ch.series(d['sd'], d[key], ONE, LW['line'], dash=dash is not None, pattern=dash or (1, 1), z=1.6)
        for x, v in zip(d['sd'], d[key]):
            p = ch.P(x, v)
            C.marker(p[0], p[1], shape, ONE, r=13, z=2.2)
            C.note_mark('scatter %s %s' % (fr, key), '%g %%' % x, v, p[0], p[1], chart=where(ch, x=x))
    c1, c2 = D['codes16'][fr]['first'], D['codes16'][fr]['second']
    for key, shape, dx in (('fixed', 'circle', -34), ('with_noise', 'triangle', 34)):
        C.nested(ch.X(1) + dx, ch.Y(c1[key]), ch.Y(c2[key]), shape)
        C.note_mark('codes16 %s %s first' % (fr, key), '1 %', c1[key], ch.X(1) + dx, ch.Y(c1[key]), chart=where(ch, x=1))
        C.note_mark('codes16 %s %s second' % (fr, key), '1 %', c2[key], ch.X(1) + dx, ch.Y(c2[key]), chart=where(ch, x=1))

# ================================================================== (b) the counts
YB = Y1 + PH + 178
C.panel_letter('b', 60, YB, 'Wrong reads with a scatter of 1 % and no trim: first ; second code')
KS = (1, 2, 4, 8, 16, 32)
XC = [830 + 262 * i for i in range(6)]
RH = 57
y = YB + 122
text('cells on one read', 60, y, SM, COL['ink'], True, 'LEFT', 'CENTER')
for x, K in zip(XC, KS):
    text('%d' % K, x, y, SM, COL['ink'], True, 'CENTER', 'CENTER')
line([(60, y + 34), (XC[-1] + 120, y + 34)], LW['thin'], COL['ink'], z=1)
y += 8 + RH
rect(60, y - 27, XC[-1] + 120 - 60, 54, COL['pale'], z=0.05)
text('reads in each code', 70, y, SM, COL['mid'], False, 'LEFT', 'CENTER')
for x, K in zip(XC, KS):
    n = {D['counts'][fr][c][str(K)]['reads'] for fr in FRS for c in ('first', 'second')}
    assert len(n) == 1
    text(format(n.pop(), ','), x, y, SM, COL['mid'], False, 'CENTER', 'CENTER')
for fr in FRS:
    y += RH
    text('nearest count, %s ps' % fr, 70, y, SM, COL['ink'], False, 'LEFT', 'CENTER')
    for x, K in zip(XC, KS):
        a, b = (D['counts'][fr][c][str(K)]['plain'] for c in ('first', 'second'))
        if a + b:
            rect(x - 100, y - 26, 200, 52, '#F3E3DE', z=0.1)
        text('%d ; %d' % (a, b), x, y, SM, COL['bad'] if a + b else COL['ink'], a + b > 0, 'CENTER', 'CENTER')
y += RH + 6
line([(60, y - 34), (XC[-1] + 120, y - 34)], LW['thin'], COL['mid'], z=1)
assert {D['counts'][fr][c][str(K)]['parity'] for fr in FRS for c in ('first', 'second') for K in KS} == {0}
text('parity rule, both friction times', 70, y, SM, COL['ink'], True, 'LEFT', 'CENTER')
for x in XC:
    text('0 ; 0', x, y, SM, COL['ink'], True, 'CENTER', 'CENTER')

# ================================================================== (c) the trim
YC = y + 72
C.panel_letter('c', 60, YC, 'The trim: a shift of the inner S gate of arm P brings a zero cell back to zero')
yl = YC + 112
C.nested(80, yl, yl, 'circle')
text('zero cell with both arms high', 116, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
C.nested(860, yl, yl, 'diamond')
text('zero cell with both arms low', 896, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
C.cross(1642, yl, 14, COL['bad'], 6)
text('no zero within the range of 0.25', 1676, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
H1, H2 = 270, 150
for j, fr in enumerate(FRS):
    y0 = yl + 100
    text('friction time %s ps' % fr, XCOL[j] + CW / 2, y0 - 40, SM, COL['ink'], True, 'CENTER', 'CENTER')
    c1 = C.Chart(XCOL[j], y0, CW, H1, (-2.4, 2.4), (-0.27, 0.27), name='trim ' + fr)
    c1.frame((-2, -1, 0, 1, 2), (-0.2, 0, 0.2), None, None, yfmt=lambda v: '0' if v == 0 else '%+.1f' % v, xtext=False)
    c2 = C.Chart(XCOL[j], y0 + H1 + 34, CW, H2, (-2.4, 2.4), (-0.14, 0.14), name='left across ' + fr)
    c2.frame((-2, -1, 0, 1, 2), (-0.1, 0, 0.1), 'length error of arm P (%)', None, xfmt=lambda v: '0' if v == 0 else '%+d' % v, yfmt=lambda v: '0' if v == 0 else '%+.1f' % v)
    C.ptext('shift of the level', c1.x0 + 24, c1.y0 + 36, SM, COL['ink'], False, 'LEFT', 'CENTER')
    C.ptext('left across the axis (steps)', c2.x0 + c2.w - 14, c2.y0 + 28, SM, COL['ink'], False, 'RIGHT', 'CENTER')
    for zero, shape in (('zero-high', 'circle'), ('zero-low', 'diamond')):
        T = {c: {t['eps']: t for t in D['trim'][fr][c] if t['zero'] == zero} for c in ('first', 'second')}
        for ch, key in ((c1, 'd'), (c2, 'w')):
            pts = [(e, T['first'][e][key]) for e in (-2, -1) if T['first'][e][key] is not None] + [(0, 0.0)] + [(e, T['first'][e][key]) for e in (1, 2)]
            ch.series([p[0] for p in pts], [p[1] for p in pts], COL['light'], LW['thin'] + 1, dash=zero == 'zero-low', pattern=(14, 9), z=1.2)
            for e in (-2, -1, 1, 2):
                v1, v2 = T['first'][e][key], T['second'][e][key]
                assert (v1 is None) == (v2 is None)
                if v1 is None:
                    if key == 'd':
                        C.cross(ch.X(e), ch.Y(-0.25), 14, COL['bad'], 6)
                    continue
                C.nested(ch.X(e), ch.Y(v1), ch.Y(v2), shape)
                for c, v in (('first', v1), ('second', v2)):
                    C.note_mark('trim %s %s %s %s' % (fr, zero, key, c), '%+d %%' % e, v, ch.X(e), ch.Y(v), chart=where(ch, x=e))

# ================================================================== (d) the weight on the inner gate alone
YD = yl + 100 + H1 + 34 + H2 + 178
C.panel_letter('d', 60, YD, 'Weight on one gate')
H3 = 290
y0 = YD + 180
ch = C.Chart(230, y0, 480, H3, (0.0, 1.2), (0.90, 1.0), name='inner gate alone')
ch.frame((0.2, 0.6, 1.0), (0.90, 0.95, 1.00), 'level of the outer gates', 'share of the step', xfmt='+%.1f', yfmt='%.2f', ylabel_dx=160)
for fr, shape, dx, wy in (('0.85', 'circle', 0, 0.990), ('0.40', 'triangle', 0, 0.938)):
    a, b = D['inner'][fr]['first'], D['inner'][fr]['second']
    ch.series([p[0] for p in a], [p[1] for p in a], COL['light'], LW['thin'] + 1, z=1.2)
    for p, q in zip(a, b):
        C.nested(ch.X(p[0]), ch.Y(p[1]), ch.Y(q[1]), shape)
        for c, v in (('first', p[1]), ('second', q[1])):
            C.note_mark('inner %s %s' % (fr, c), 'outer %+.1f' % p[0], v, ch.X(p[0]), ch.Y(v), chart=where(ch, x=p[0]))
    text('%s ps' % fr, ch.x0 + ch.w - 6 if fr == '0.85' else ch.x0 + 24, ch.Y(wy), SM, COL['ink'], True, 'RIGHT' if fr == '0.85' else 'LEFT', 'CENTER')

# ================================================================== (e) all errors at once
XE = 830
C.panel_letter('e', XE, YD, 'All errors at once, 4,096 reads each (design program, one program)')
yl = YD + 108
C.marker(XE + 20, yl, 'square', ONE, r=14, z=3); text('no trim', XE + 50, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
C.marker(XE + 330, yl, 'diamond', ONE, r=14, z=3); text('longer arm trimmed', XE + 360, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
line([(XE + 920, yl), (XE + 1000, yl)], LW['line'], COL['ink'], z=3); text('budget, by arithmetic', XE + 1018, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
W5 = 620
rows = (('wrong, nearest count', 'plain'), ('wrong, parity rule', 'parity'))
for j, fr in enumerate(FRS):
    ch = C.Chart(1100 + j * (W5 + 40), y0, W5, H3, (-0.55, 5.55), (0, 16), name='all errors ' + fr)
    if j == 0:
        ch.frame((), (0, 5, 10, 15), None, 'F, parity rule', ylabel_dx=120)
    else:
        for v in (0, 5, 10, 15):
            line([(ch.x0, ch.Y(v)), (ch.x0 + ch.w, ch.Y(v))], LW['thin'], COL['grid'], z=0.2)
        C.axis_frame(ch.x0, ch.y0, ch.x0 + ch.w, ch.y0 + ch.h)
    C.ptext('%s ps' % fr, ch.x0 + ch.w - 10, ch.y0 + 26, SM, COL['ink'], True, 'RIGHT', 'CENTER')
    q = D['all'][fr]
    assert [(u['tolerances'], u['trim']) for u in q] == [(a, b) for a in ('tight', 'middle', 'loose') for b in ('no trim', 'longer arm trimmed')] and {u['reads'] for u in q} == {4096}
    for i, u in enumerate(q):
        x = ch.X(i)
        line([(x - 40, ch.Y(u['budget_F'])), (x + 40, ch.Y(u['budget_F']))], LW['line'], COL['ink'], z=3.5)
        C.marker(x, ch.Y(u['F']), 'square' if i % 2 == 0 else 'diamond', ONE, r=15, z=3)
        C.note_mark('all errors %s run' % fr, '%s, %s' % (u['tolerances'], u['trim']), u['F'], x, ch.Y(u['F']), chart=where(ch, x=i))
        C.note_mark('all errors %s budget' % fr, '%s, %s' % (u['tolerances'], u['trim']), u['budget_F'], x, ch.Y(u['budget_F']), chart=where(ch, x=i))
        for r, (_, key) in enumerate(rows):
            n = u[key]
            text('%d' % n, x, ch.y0 + ch.h + 94 + 58 * r, SM, COL['bad'] if n else COL['ink'], n > 0, 'CENTER', 'CENTER')
    for i, w in enumerate(('tight', 'middle', 'loose')):
        text(w, ch.X(2 * i + 0.5), ch.y0 + ch.h + 36, SM, COL['ink'], False, 'CENTER', 'CENTER')
for r, (w, _) in enumerate(rows):
    text(w, 1068, y0 + H3 + 94 + 58 * r, SM, COL['ink'], False, 'RIGHT', 'CENTER')
print('FC8 F8: (b) at %d, (c) at %d, (d) at %d, bottom %d of %d' % (YB, YC, YD, y0 + H3 + 94 + 58 + 30, Hd))
C.finish('F8')
