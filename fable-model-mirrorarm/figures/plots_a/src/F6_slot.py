# F6 - The slot. (a) One slot, stretched: the clock on the two halves of the top gate, the levels of the S gates with their edge after
# the clock, the wave at the two ends of both arms, the read period. (b) Four slots with the four input pairs: the odd part of each arm,
# their sum on one read, and the read of every slot against the two thresholds.
# Data: fc7_data.json, block F6: traces of four stored rows of the first code (set HS-85, the half adder with the strip read, friction
# 0.85 ps, clock 0.260, test group 17, slots 4 to 7; without noise and with thermal noise), recorded by record_traces_F6.py. Every curve
# is a stored trace; the bands and the arrows are the times of the model (plan of round 2, 1.6; of round 3, A1).
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc7_common as C
from fc7_common import COL, FS, LW, text, line, arrow, rect

D = C.load_data()['F6']
TU, S, J0 = D['unit_ps'], D['slot'], D['slots'][0]
TR, TC = D['read_end'], D['period']
tp = [(x - J0 * S) * TU for x in D['t']]        # ps from the start of the first slot shown
SP = S * TU                                     # one slot in ps
bA, bB = D['bits_a'], D['bits_b']
MIN = '\u2212'
AMB = '#9A6A00'
READ, EDGE, CLOUD = '#E2E2E2', '#F3EEDD', '#7C8797'      # read period, edge of the levels, a read with thermal noise (as in F7)
Wd, Hd = 2400, 2750
C.new_scene(Wd, Hd)
X0, XW = 340, 1990


def trace(ch, ys, cols, width, z=2.5, dash=None):
    """polyline inside the chart's range of time; cols: one colour, or one per sample (split where it changes)"""
    keep = [i for i, x in enumerate(tp) if ch.xr[0] <= x <= ch.xr[1]]
    if isinstance(cols, str):
        pts = [ch.P(tp[i], ys[i]) for i in keep]
        return C.dashed_path(pts, width, cols, dash=dash[0], gap=dash[1], z=z) if dash else line(pts, width, cols, z)
    seg, cur = [], None
    for i in keep:
        p = ch.P(tp[i], ys[i])
        if cols[i] != cur and seg:
            seg.append(p); line(seg, width, cur, z); seg = []
        cur = cols[i]; seg.append(p)
    if len(seg) > 1:
        line(seg, width, cur, z)


def bands(ch, slots):
    """read period (grey) and edge of the levels (light) of every slot; lines at the starts of the slots"""
    for j in slots:
        s0 = j * SP
        for a, b, col, z in ((s0 + (TR - TC) * TU, s0 + TR * TU, READ, 0.05), (s0 + 51.0 * TU, s0 + 57.0 * TU, EDGE, 0.04)):
            a, b = max(a, ch.xr[0]), min(b, ch.xr[1])
            if b > a:
                rect(ch.X(a), ch.y0, ch.X(b) - ch.X(a), ch.h, col, z=z)
        if ch.xr[0] <= s0 <= ch.xr[1]:
            line([(ch.X(s0), ch.y0), (ch.X(s0), ch.y0 + ch.h)], LW['thin'], COL['mid'], z=0.2)


def label(ch, s, sub=None, col=None):
    text(s, ch.x0 - 30, ch.y0 + ch.h / 2 - (28 if sub else 0), FS['small'], col or COL['ink'], True, 'RIGHT', 'CENTER')
    if sub:
        text(sub, ch.x0 - 30, ch.y0 + ch.h / 2 + 30, FS['small'], COL['mid'], False, 'RIGHT', 'CENTER')


def zero(ch, mid=True):
    if mid:
        line([(ch.x0, ch.Y(0)), (ch.x0 + ch.w, ch.Y(0))], LW['thin'], COL['light'], z=0.3)
    line([(ch.x0, ch.y0), (ch.x0, ch.y0 + ch.h)], LW['thin'], COL['ink'], z=2.0)


def time_axis(ch, ticks, y, title):
    for v in ticks:
        line([(ch.X(v), y), (ch.X(v), y + 14)], LW['thin'], COL['ink'])
        text('%g' % v, ch.X(v), y + 22, FS['small'], COL['ink'], False, 'CENTER', 'TOP')
    text(title, ch.x0 + ch.w / 2, y + 82, FS['label'], COL['ink'], False, 'CENTER', 'TOP')


# ================================================================== (a) one slot, stretched
j = 1                                           # the slot with a = 1, b = 0; arm b changes to bit 1 after it
assert (bA[j], bB[j]) == (1, 0) and (bA[j + 1], bB[j + 1]) == (1, 1)
C.panel_letter('a', 60, 40, 'One slot, stretched (arm A holds bit 1, arm B holds bit 0)')      # capital letters for the arms, small ones for their bits
xr = (j * SP - 0.3, (j + 1) * SP + 0.35)
ya = 260
R = {}
for key, h, yr, gap in (('clock', 120, (-0.33, 0.33), 22), ('lev', 176, (-0.42, 1.25), 22), ('a', 184, (-0.78, 0.74), 22), ('b', 184, (-0.78, 0.74), 0)):
    R[key] = C.Chart(X0, ya, XW, h, xr, yr); ya += h + gap
for key, ch in R.items():
    bands(ch, (j, j + 1)); zero(ch, key != 'lev')
neg = [-v for v in D['clock']]
ch = R['clock']; label(ch, 'clock', 'right, left')
trace(ch, D['clock'], COL['clock'], LW['line'], z=2.6); trace(ch, neg, COL['clock'], LW['thin'], z=2.5, dash=(13, 9))
ch = R['lev']; label(ch, 'S gates', 'of arm B')
trace(ch, [v[0] for v in D['levels_b']], COL['s'], LW['line'], z=2.6); trace(ch, [v[1] for v in D['levels_b']], COL['s'], LW['line'], z=2.5, dash=(22, 13))
xt = ch.X(j * SP + 0.25)
text('outer (dashed): +1.00, then +0.20', xt, ch.Y(1.0) + 38, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('inner: ' + MIN + '0.20, then +1.00', xt, ch.Y(-0.20) - 34, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
xa, xb = ch.X(j * SP + TR * TU), ch.X(j * SP + 51.0 * TU)      # the time between the read and the edge of the levels: what a stage has
arrow((xa + 3, ch.Y(0.22)), (xb - 3, ch.Y(0.22)), LW['thin'], COL['ink'], head=16, z=2.0, both=True)
text('%.1f ps' % ((51.0 - TR) * TU), (xa + xb) / 2, ch.Y(0.22) - 34, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
for key, i, bits in (('a', 0, bA), ('b', 1, bB)):
    ch = R[key]; col = COL['bit1'] if bits[j] else COL['bit0']
    label(ch, 'arm ' + key.upper(), 'two ends')
    trace(ch, D['right'][i], col, LW['line'], z=2.6); trace(ch, D['left'][i], col, LW['thin'], z=2.5, dash=(13, 9))
ch = R['b']
time_axis(ch, [], ch.y0 + ch.h + 8, 'time after the start of the slot (ps)')
for v in range(0, 15, 2):
    line([(ch.X(j * SP + v), ch.y0 + ch.h + 8), (ch.X(j * SP + v), ch.y0 + ch.h + 22)], LW['thin'], COL['ink'])
    text('%d' % v, ch.X(j * SP + v), ch.y0 + ch.h + 30, FS['small'], COL['ink'], False, 'CENTER', 'TOP')
# the times, above the clock
ch = R['clock']; yy = ch.y0 - 34
X = lambda u: ch.X(j * SP + u * TU)             # u: time in the slot in units
arrow((X(0) + 3, yy), (X(0.8 * S) - 3, yy), LW['thin'], COL['clock'], head=18, both=True)
text('clock on: %.2f ps' % (0.8 * S * TU), (X(0) + X(TR - TC)) / 2, yy - 36, FS['small'], COL['clock'], True, 'CENTER', 'CENTER')
text('read, 1 ps', X(TR - TC / 2), yy - 36, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
text('edge, 1.5 ps', X(54.0), yy - 36, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
line([(X(51.0), yy), (X(57.0), yy)], LW['line'], COL['ink'])
# legend of (a)
yl = R['b'].y0 + R['b'].h + 178
line([(X0, yl), (X0 + 80, yl)], LW['line'], COL['ink']); text('right half, right end', X0 + 98, yl, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
C.dashed((X0 + 640, yl), (X0 + 720, yl), LW['thin'], COL['ink'], dash=13, gap=9); text('left half, left end', X0 + 738, yl, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
rect(X0 + 1210, yl - 22, 56, 44, READ, z=0.05); text('read period', X0 + 1282, yl, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
rect(X0 + 1590, yl - 22, 56, 44, EDGE, z=0.05); text('edge of the levels', X0 + 1662, yl, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')

# ================================================================== (b) four slots
yb = yl + 78
C.panel_letter('b', 60, yb, 'Four slots: the two arms, their sum, and the read')
xr = (0.0, 4 * SP)
Q = {}
y = yb + 110
for key, h, yr, gap in (('bits', 66, (0, 1), 14), ('lev', 92, (-0.50, 1.30), 16), ('a', 136, (-0.72, 0.72), 16), ('b', 136, (-0.72, 0.72), 16), ('sum', 176, (-1.36, 1.36), 34), ('v', 256, (-0.74, 0.94), 0)):
    Q[key] = C.Chart(X0, y, XW, h, xr, yr); y += h + gap
for key in ('lev', 'a', 'b', 'sum'):
    bands(Q[key], range(5)); zero(Q[key], key != 'lev')
odd = [[(r - l) / 2 for r, l in zip(D['right'][i], D['left'][i])] for i in range(4)]
ch = Q['bits']; text('a, b', ch.x0 - 30, ch.y0 + ch.h / 2, FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
for k in range(4):
    xc = ch.X((k + 0.5) * SP)
    C.bit_chip(xc - 66, ch.y0 + ch.h / 2, bA[k], w=110, h=58); C.bit_chip(xc + 66, ch.y0 + ch.h / 2, bB[k], w=110, h=58)
ch = Q['lev']; label(ch, 'inner S gates', 'A, B (dashed)')
trace(ch, [v[0] for v in D['levels_a']], COL['s'], LW['line'], z=2.5)
trace(ch, [v[0] - 0.13 for v in D['levels_b']], COL['ink'], LW['line'], z=2.6, dash=(18, 11))      # drawn 7 px lower, so that both can be seen where they are equal
for key, i, lv in (('a', 0, 'levels_a'), ('b', 1, 'levels_b')):
    ch = Q[key]; label(ch, 'arm ' + key.upper())
    trace(ch, odd[i], [COL['bit1'] if v[0] > 0.4 else COL['bit0'] for v in D[lv]], LW['thin'] + 1, z=2.5)
ch = Q['sum']; label(ch, 'sum of', None); text('both arms', ch.x0 - 30, ch.y0 + ch.h / 2 + 58, FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
trace(ch, [p + q for p, q in zip(odd[0], odd[1])], COL['ink'], LW['thin'], z=2.5)
# the read of every slot
ch = Q['v']
line([(ch.x0, ch.y0), (ch.x0, ch.y0 + ch.h)], LW['thin'], COL['ink'], z=2.0)
for k in range(1, 4):
    line([(ch.X(k * SP), ch.y0), (ch.X(k * SP), ch.y0 + ch.h)], LW['thin'], COL['light'], z=0.2)
for v, s in ((-0.5, MIN + '0.5'), (0, '0'), (0.5, '+0.5')):
    line([(ch.x0 - 14, ch.Y(v)), (ch.x0, ch.Y(v))], LW['thin'], COL['ink'], z=2)
    text(s, ch.x0 - 24, ch.Y(v), FS['small'], COL['ink'], False, 'RIGHT', 'CENTER')
text('read', 84, ch.y0 + ch.h / 2, FS['small'], COL['ink'], True, 'CENTER', 'CENTER', rot=90)
for c, m, s in zip(D['thresholds'], D['margins'], ('OR', 'CARRY')):
    line([(ch.x0, ch.Y(c)), (ch.x0 + ch.w, ch.Y(c))], LW['line'], COL['ink'], z=1.0)
    text('threshold of ' + s, ch.x0 + 18, ch.Y(c) - 32, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
for k in range(4):
    xc = ch.X(k * SP + TR * TU)
    C.ring(xc, ch.Y(D['read'][0][k]), 18, 4.5, COL['ink'], z=3.0, n=40)
    C.circle(xc, ch.Y(D['read'][1][k]), 10, CLOUD, z=3.2)
yo = ch.y0 + ch.h + 40
for name, f in (('OR', lambda q: q >= 1), ('CARRY', lambda q: q == 2), ('SUM', lambda q: q == 1)):
    text(name, X0 - 30, yo, FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
    for k in range(4):
        C.bit_chip(ch.X((k + 0.5) * SP), yo, int(f(D['level'][k])), w=110, h=52)
    yo += 60
time_axis(ch, range(0, 58, 10), yo - 24, 'time from the start of the first slot shown (ps)')
yn = yo + 146
C.ring(X0 + 18, yn, 18, 4.5, COL['ink'], z=3.0, n=40); text('read without noise', X0 + 50, yn, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
C.circle(X0 + 650, yn, 10, CLOUD, z=3.0); text('with thermal noise', X0 + 676, yn, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('first code, friction time 0.85 ps, clock 0.260', X0 + 1210, yn, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
print('F6 bottom', yn, 'of', Hd)
C.finish('F6')
