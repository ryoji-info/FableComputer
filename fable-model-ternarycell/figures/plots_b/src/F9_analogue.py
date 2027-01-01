# F9 - The analogue versions ("analogue 2 bit").  (a) The table of clock sizes: what a cell of weight +1 reads when the burst is smaller, in both
# codes and in the hot arm of the kinetic program.  (b) Two bits per input and slot: wrong reads as counts, and the spread.  (c) One slot per
# activation, read without rounding: the ratio in dB for rows of 1 to 64 cells (both codes) and for long reads (design program).  (d) The error of a
# dot product of the model's shape for each version (machine arithmetic).  Data: fc8_data.json, block F9.
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc8_common as C
from fc8_common import COL, FS, LW, text, line, rect

D = C.block('F9')
Wd, Hd = 2400, 3024
C.new_scene(Wd, Hd)
SM = FS['small']
FRS = (('0.85', '85'), ('0.40', '40'))
GREY, DARK = COL['one'], COL['mid']

# ================================================================== (a) the table of clock sizes
C.panel_letter('a', 60, 36, 'What a smaller burst reads: the table of clock sizes, a cell of weight +1')
yl = 148
C.nested(76, yl, None, 'circle'); C.nested(116, None, yl, 'circle')
text('first code (filled), second code (outline): cold arms, 353 K, without noise', 154, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
yl += 60
line([(64, yl), (134, yl)], LW['line'], GREY, z=2); C.mark(99, yl, 'diamond', 0, r=14)
text('the hot arm (kinetic check, one program)', 154, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
C.dashed((1230, yl), (1320, yl), LW['line'] - 1, COL['ink'], dash=16, gap=12, z=2)
text('an ideal cell: read = size of the burst', 1340, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
XA, WA, YA, HA = (250, 1420), 910, 300, 344
for j, (fr, tag) in enumerate(FRS):
    text('friction time %s ps' % fr, XA[j] + WA / 2, YA - 40, SM, COL['ink'], True, 'CENTER', 'CENTER')
    ch = C.Chart(XA[j], YA, WA, HA, (0, 1), (0, 1), name='sizes %s' % fr)
    ch.frame((0, 0.2, 0.4, 0.6, 0.8, 1), (0, 1 / 3, 2 / 3, 1), 'size of the burst, share of the full clock', 'read, steps' if j == 0 else None,
             yfmt=lambda v: {0: '0', 1: '1'}.get(v, '1/3' if v < 0.5 else '2/3'), ylabel_dx=150)
    C.dashed_path([ch.P(0, 0), ch.P(1, 1)], LW['line'] - 1, COL['ink'], dash=16, gap=12, z=1.1)
    h = D['hot'][fr]
    ch.series(h['g'], h['u'], GREY, LW['line'], z=1.6)
    for g, u in zip(h['g'][1:-1], h['u'][1:-1]):
        ch.mark('table %s hot' % fr, 'g=%.4f' % g, g, u, 'diamond', 0, r=15, z=2.6)
    t1, t2 = D['table'][fr]['first'], D['table'][fr]['second']
    ch.series(t1['g'], t1['u'], COL['code1'], LW['line'] - 1, z=2.2)
    ch.series(t2['g'], t2['u'], COL['code2'], LW['line'] - 1, dash=True, z=2.3)
    for k in range(2, 21, 2):
        x = ch.X(t1['g'][k])
        C.nested(x, ch.Y(t1['u'][k]), ch.Y(t2['u'][k]), 'circle', r1=9, r2=16, width=4)
        for c, t in (('first', t1), ('second', t2)):
            C.note_mark('table %s %s' % (fr, c), 'g=%.4f' % t['g'][k], t['u'][k], x, ch.Y(t['u'][k]), chart=dict(name=ch.name, y0=ch.y0, h=ch.h, yr=list(ch.yr), ylog=False, x=t['g'][k]))
    # the sizes that give one and two thirds of a step
    yy = ch.Y(0.345)
    C.ground(ch.X(0.455), yy - 40, ch.X(1) + 4, ch.Y(0.012), z=0.6)
    text('for 1/3 and 2/3 of a step:', ch.X(1) - 6, yy - 8, SM, COL['ink'], False, 'RIGHT', 'CENTER')
    a = ['%.2f' % t1[k] for k in ('g_1', 'g_2')]
    assert a == ['%.2f' % t2[k] for k in ('g_1', 'g_2')]
    text('codes %s and %s' % tuple(a), ch.X(1) - 6, yy + 46, SM, COL['ink'], True, 'RIGHT', 'CENTER')
    text('hot arm %.2f and %.2f' % (h['g_1'], h['g_2']), ch.X(1) - 6, yy + 100, SM, DARK, True, 'RIGHT', 'CENTER')

# ================================================================== (b) two bits per input and slot
YB = YA + HA + 168
C.panel_letter('b', 60, YB, 'Two bits per input and slot: wrong reads, first code ; second code')
XC = [820 + i * 148 for i in range(5)]
KS = (1, 2, 4, 8, 16)
RH = 54
y = YB + 114
text('cells on one read', 60, y, SM, COL['ink'], True, 'LEFT', 'CENTER')
for x, K in zip(XC, KS):
    text('%d' % K, x, y, SM, COL['ink'], True, 'CENTER', 'CENTER')
line([(60, y + 34), (XC[-1] + 78, y + 34)], LW['thin'], COL['ink'], z=1)
y += 8


def cell(x, y_, a, b, bold=False):
    """two counts; a pair with a wrong read stands on a pale ground, in bold"""
    s = '%d ; %d' % (a, b)
    if a + b:
        rect(x - 73, y_ - 25, 146, 50, '#F3E3DE', z=0.1)
        text(s, x, y_, SM, COL['bad'], True, 'CENTER', 'CENTER')
    else:
        text(s, x, y_, SM, COL['ink'], bold, 'CENTER', 'CENTER')


for head, base, rules in (('four signed sizes: reads in each code', 'B2-SG', ('plain', 'parity')), ('sizes from zero: reads in each code', 'B2-OO', ('plain',))):
    y += RH
    rect(60, y - 26, XC[-1] + 78 - 60, 52, COL['pale'], z=0.05)
    text(head, 70, y, SM, COL['mid'], False, 'LEFT', 'CENTER')
    for i, x in enumerate(XC):
        n = {D['two_bits']['%s-%s' % (base, t)][c][i]['reads'] for _, t in FRS for c in ('first', 'second')}
        assert len(n) == 1
        text(format(n.pop(), ','), x, y, SM, COL['mid'], False, 'CENTER', 'CENTER')
    for rule in rules:
        if rule == 'plain':
            for fr, tag in FRS:
                y += RH
                q = D['two_bits']['%s-%s' % (base, tag)]
                text('nearest count, %s ps' % fr, 70, y, SM, COL['ink'], False, 'LEFT', 'CENTER')
                for i, x in enumerate(XC):
                    assert q['first'][i]['K'] == q['second'][i]['K'] == KS[i]
                    cell(x, y, q['first'][i]['plain'], q['second'][i]['plain'])
        else:
            y += RH
            text('parity rule, 0.85 and 0.40 ps', 70, y, SM, COL['ink'], True, 'LEFT', 'CENTER')
            for i, x in enumerate(XC):
                assert all(D['two_bits']['%s-%s' % (base, t)][c][i]['parity'] == 0 for _, t in FRS for c in ('first', 'second'))
                cell(x, y, 0, 0, True)
line([(60, y + 34), (XC[-1] + 78, y + 34)], LW['thin'], COL['mid'], z=1)
YBE = y + 34
# the spread, four signed sizes
ch = C.Chart(1740, YB + 176, 440, YBE - 116 - (YB + 176), (0.72, 22), (0.036, 1.3), xlog=True, ylog=True, name='spread')
text('spread, four signed sizes', ch.x0 + 290, YB + 114, SM, COL['ink'], True, 'CENTER', 'CENTER')
ch.frame(KS, (0.1, 0.3, 1), 'cells on one read', 'thirds of a step', ylabel_dx=126)
for v, w in ((0.5, 'margin, nearest count'), (1.0, 'margin, parity rule')):
    ch.hline(v, COL['bad'], LW['line'] - 1, dash=True, z=1.2)
    C.ptext(w, ch.x0 + 14, (ch.Y(1.0) + ch.Y(0.5)) / 2 if v == 0.5 else ch.Y(1.0) - 28, SM, COL['bad'], False, 'LEFT', 'CENTER', pad=0, gz=0.3)
for fr, tag in FRS:
    q = D['two_bits']['B2-SG-' + tag]
    shape, dx = ('circle', -15) if fr == '0.85' else ('triangle', 15)
    for p1, p2 in zip(q['first'], q['second']):
        x = ch.X(p1['K']) + dx
        C.nested(x, ch.Y(p1['spread']), ch.Y(p2['spread']), shape, r1=9, r2=16, width=4)
        for c, p in (('first', p1), ('second', p2)):
            C.note_mark('spread B2-SG-%s %s' % (tag, c), 'K=%d' % p['K'], p['spread'], x, ch.Y(p['spread']), chart=dict(name=ch.name, y0=ch.y0, h=ch.h, yr=list(ch.yr), ylog=True, x=p['K'], dx=dx))
    text('%s ps' % fr, ch.X(16) + 46, ch.Y(q['first'][-1]['spread']) + (22 if fr == '0.85' else -22), SM, COL['ink'], False, 'LEFT', 'CENTER')

# ================================================================== (c) one slot per activation
YC = YBE + 46
C.panel_letter('c', 60, YC, 'One slot per activation, read without rounding: signal to error, dB')
yl = YC + 104
C.dashed((64, yl), (134, yl), LW['line'], COL['bad'], dash=16, gap=12, z=2)
text('42.5 dB: Part III\u2019s pass line, the error of 8-bit blocks (external; for Part III\u2019s activations, see (d); here the inputs are spread evenly)', 154, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
assert D['line'] == 42.5
yl += 58
for x, shape, w in ((76, 'circle', '0.85 ps'), (420, 'triangle', '0.40 ps')):
    C.nested(x, yl, None, shape, r1=9); C.nested(x + 36, None, yl, shape, r2=16, width=4)
    text(w, x + 66, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
for x, shape, op, w in ((902, 'circle', 0, 'equal arms'), (1230, 'diamond', -1, '0.5 %, trimmed'), (1646, 'diamond', 0, '1 %, trimmed'), (2022, 'triangle', 0, '1 %, no trim')):
    C.mark(x, yl, shape, op, r=13)
    text(w, x + 28, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
YCC, HC = yl + 96, 344
ch = C.Chart(210, YCC, 560, HC, (0.76, 84), (15, 110), xlog=True, name='one slot, cells')
text('both codes', ch.x0 + ch.w / 2, YCC - 42, SM, COL['ink'], True, 'CENTER', 'CENTER')
ch.frame((1, 4, 16, 64), (20, 40, 60, 80, 100), 'cells on one read', None)
ch.hline(D['line'], COL['bad'], LW['line'], dash=True, z=1.4)
for fr, tag in FRS:
    shape = 'circle' if fr == '0.85' else 'triangle'
    q = D['one_slot'][fr]
    for p1, p2 in zip(q['first'], q['second']):
        x = ch.X(p1['K'])
        for key in ('dB', 'free'):
            C.nested(x, ch.Y(p1[key]), ch.Y(p2[key]), shape, r1=8, r2=15, width=4)
            for c, p in (('first', p1), ('second', p2)):
                C.note_mark('one slot %s %s %s' % (fr, c, key), 'K=%d' % p['K'], p[key], x, ch.Y(p[key]), chart=dict(name=ch.name, y0=ch.y0, h=ch.h, yr=list(ch.yr), ylog=False, x=p['K']))
C.ptext('without noise', ch.x0 + ch.w / 2, ch.Y(84), SM, COL['ink'], False, 'CENTER', 'CENTER', pad=4)
C.ptext('thermal noise', ch.x0 + ch.w / 2, ch.Y(53), SM, COL['ink'], False, 'CENTER', 'CENTER', pad=4)
XL, WL = (960, 1740), 600
for j, (fr, tag) in enumerate(FRS):
    ch = C.Chart(XL[j], YCC, WL, HC, (0.82, 78), (20, 50), xlog=True, name='one slot, long %s' % fr)
    text('design program, %s ps' % fr, ch.x0 + ch.w / 2, YCC - 42, SM, COL['ink'], True, 'CENTER', 'CENTER')
    ch.frame((1, 3, 8, 16, 32, 64), (20, 30, 40, 50), 'length of the read, carrier periods', None)
    ch.hline(D['line'], COL['bad'], LW['line'], dash=True, z=1.4)
    for key, shape, op in (('equal', 'circle', 0), ('half_trimmed', 'diamond', -1), ('one_trimmed', 'diamond', 0), ('one_plain', 'triangle', 0)):
        q = D['long'][fr][key]
        ch.series(q['periods'], q['dB'], GREY, LW['line'], z=1.6)
        for n, v in zip(q['periods'], q['dB']):
            ch.mark('long %s %s' % (fr, key), 'periods=%d' % n, n, v, shape, op, r=12, z=2.6)

# ================================================================== (d) the dot product of the model's shape
YD = YCC + HC + 164
C.panel_letter('d', 60, YD, 'What this means for a dot product of the model\u2019s shape (machine arithmetic, ideal reader)')
yl = YD + 104
for x, shape, w in ((76, 'circle', 'equal hot arms'), (560, 'diamond', 'middle tolerances, trimmed'), (1290, 'triangle', 'middle tolerances, no trim')):
    line([(x, yl), (x + 62, yl)], LW['line'], DARK, z=1.6); C.mark(x, yl, shape, -1, r=11, color=DARK); C.mark(x + 62, yl, shape, 0, r=12, color=DARK)
    text(w, x + 92, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
yl += 58
text('open end: a read of one carrier period, filled end: of three', 60, yl, SM, COL['mid'], False, 'LEFT', 'CENTER')
C.nested(1444, yl, None, 'circle', r1=9); C.nested(1480, None, yl, 'circle', r2=15, width=4)
text('both codes: cold arms, one period', 1508, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
XD, WDD, YDD = 860, 1330, yl + 42
VERS = (('D4', 'digital, taps of 4 cells'), ('A2-K4', 'two bits per slot, taps of 4'), ('A2', 'two bits per slot, rows of 16'), ('A8', 'one slot per activation'))
SUB, GAP = 20, 66
HD = 56 + 3 * (2 * GAP + 14) + 8
ch = C.Chart(XD, YDD, WDD, HD, (10, 90), (0, 1), name='dot')
XMAX = 90
for v in (10, 20, 30, 40, 50, 60, 70, 80, 90):
    line([(ch.X(v), YDD), (ch.X(v), YDD + HD)], LW['thin'], COL['grid'], z=0.2)
    line([(ch.X(v), YDD + HD), (ch.X(v), YDD + HD + 12)], LW['thin'], COL['ink'], z=2)
    text('%d' % v, ch.X(v), YDD + HD + 18, SM, COL['ink'], False, 'CENTER', 'TOP')
line([(XD, YDD + HD), (XD + WDD, YDD + HD)], LW['thin'], COL['ink'], z=2)
text('signal to error of the dot product, dB', XD + WDD / 2, YDD + HD + 78, SM, COL['ink'], False, 'CENTER', 'TOP')
C.dashed_path([(ch.X(D['line']), YDD - 4), (ch.X(D['line']), YDD + HD)], LW['line'], COL['bad'], dash=16, gap=12, z=1.4)


def beyond(y_, x=None):
    """a filled arrow head at the right end of the scale: the value lies beyond it"""
    x = XD + WDD + 6
    C.poly([(x, y_ - 11), (x + 24, y_), (x, y_ + 11)], DARK, 2.6, 'head')


yy = YDD + 26
text(VERS[0][1], 60, yy, SM, COL['ink'], True, 'LEFT', 'CENTER')
mn = min(min(D['dot']['D4'][fr][k]) for fr, _ in FRS for k in ('equal', 'trimmed', 'plain'))
assert mn > 120
C.ground(ch.X(45), yy - 26, XD + WDD - 2, yy + 26, z=0.6)
text('both friction times, every case: beyond 90 dB', XD + WDD - 16, yy, SM, COL['ink'], False, 'RIGHT', 'CENTER')
beyond(yy)
yy += 30 + 30
for v, w in VERS[1:]:
    line([(60, yy - 30), (XD + WDD, yy - 30)], LW['thin'], COL['light'], z=0.4)
    text(w, 60, yy + GAP / 2 + 5, SM, COL['ink'], True, 'LEFT', 'CENTER')
    for i, (fr, tag) in enumerate(FRS):
        q = D['dot'][v][fr]
        yc = yy + i * GAP + 5
        text('%s ps' % fr, XD - 20, yc, SM, COL['ink'], False, 'RIGHT', 'CENTER')
        for k, (key, shape) in enumerate((('equal', 'circle'), ('trimmed', 'diamond'), ('plain', 'triangle'))):
            ys = yc + (k - 1) * SUB
            a, b = q[key]
            if a < XMAX:
                line([(ch.X(a), ys), (ch.X(min(b, XMAX)) + (6 if b > XMAX else 0), ys)], LW['line'], DARK, z=1.6, check=False)
                C.mark(ch.X(a), ys, shape, -1, r=11, color=DARK, z=2.8)
                C.note_mark('dot %s %s %s' % (v, fr, key), 'one period', a, ch.X(a), ys, 'x', dict(name='dot', x0=ch.x0, w=ch.w, xr=list(ch.xr)))
            if b < XMAX:
                C.mark(ch.X(b), ys, shape, 0, r=12, color=DARK, z=3.0)
                C.note_mark('dot %s %s %s' % (v, fr, key), 'three periods', b, ch.X(b), ys, 'x', dict(name='dot', x0=ch.x0, w=ch.w, xr=list(ch.xr)))
            else:
                beyond(ys)
            if key == 'equal':
                c1, c2 = q['cold']['first'], q['cold']['second']
                if max(c1, c2) < XMAX:
                    C.poly(C.shape_pts(ch.X(c1), ys, 'circle', 9), COL['code1'], 3.6, 'mark')
                    line(C.shape_pts(ch.X(c2), ys, 'circle', 15), 4, COL['code2'], 3.5, closed=True, check=False)
                    for c, val in (('first', c1), ('second', c2)):
                        C.note_mark('dot %s %s cold %s' % (v, fr, c), 'one period', val, ch.X(val), ys, 'x', dict(name='dot', x0=ch.x0, w=ch.w, xr=list(ch.xr)))
    yy += 2 * GAP + 14
print('FC8 F9: (b) %d, (c) %d, (d) %d, bottom %d of %d' % (YB, YC, YD, YDD + HD + 84 + 50, Hd))
C.finish('F9')
