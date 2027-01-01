# F6 - The slots of a row.  (a) One slot, stretched, for three cells with the weights +1, 0 and -1 and the same input +1: the burst on the clock
# line, what the two arms of the cell give to the strips, and their sum.  (b) Five slots of a row of four cells with held weights and the sign
# input: the input and the product of every cell with its wave, the sum on the strip pair, and the read of every slot against the counts.
# Data: fc8_data.json, block F6: traces of stored arm rows of the first code (set R-SG-85, tuning group 4, cells 1 to 4, friction time 0.85 ps),
# recorded by record_traces_F6.py.  Every curve is a recorded trace; the bands are the read periods of the model.
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc8_common as C
from fc8_common import COL, FS, LW, text, line, arrow, rect, minus

D = C.block('F6')
Wd, Hd = 2400, 2596
C.new_scene(Wd, Hd)
SM = FS['small']
TU = D['unit_ps']; SP = D['slot'] * TU; TR, TC = D['read_end'] * TU, D['period'] * TU      # slot, read end and carrier period in ps
READ = '#E2E2E2'
SET = {'H': COL['plus'], 'L': COL['minus']}
PROD = {1: COL['plus'], -1: COL['minus'], 0: COL['one']}


def trace(ch, t, ys, col, width, z=2.5, dash=None):
    pts = [ch.P(a, b) for a, b in zip(t, ys) if ch.xr[0] <= a <= ch.xr[1]]
    return C.dashed_path(pts, width, col, dash=dash[0], gap=dash[1], z=z) if dash else line(pts, width, col, z)


def band(ch, starts):
    """the read period of every slot"""
    for s0 in starts:
        rect(ch.X(s0 + TR - TC), ch.y0, ch.X(s0 + TR) - ch.X(s0 + TR - TC), ch.h, READ, z=0.05)


def base(ch):
    line([(ch.x0, ch.Y(0)), (ch.x0 + ch.w, ch.Y(0))], LW['thin'], COL['light'], z=0.3)
    line([(ch.x0, ch.y0), (ch.x0, ch.y0 + ch.h)], LW['thin'], COL['ink'], z=2.0)


# ================================================================== (a) one slot, three cells
C.panel_letter('a', 60, 40, 'One slot, stretched: three weights, the same input +1')
XA, WA, GA = 330, 640, 56
A = D['a']
cols = [D['trit'].index(w) for w in (1, 0, -1)]                   # cells with the weights +1, 0, -1
assert D['trit'] == [1, 0, -1, -1] and cols == [0, 1, 2]
y0 = 300
rows = (('clock', 110, (-0.31, 0.31)), ('arms', 176, (-0.72, 0.72)), ('cell', 176, (-0.72, 0.72)))
for i, j in enumerate(cols):
    x0 = XA + i * (WA + GA)
    lp, ln = D['levels'][2 * j], D['levels'][2 * j + 1]
    C.trit_chip(x0 + 180, 168, D['trit'][j], w=92, h=58)
    text('weight', x0 + 120, 168, SM, COL['ink'], True, 'RIGHT', 'CENTER')
    word = {'H': 'high', 'L': 'low'}
    text('P %s, N %s' % (word[lp], word[ln]), x0 + 246, 168, SM, COL['ink'], False, 'LEFT', 'CENTER')
    y = y0
    ch = {}
    for key, h, yr in rows:
        ch[key] = C.Chart(x0, y, WA, h, (-0.3, SP), yr, name='slot %s %d' % (key, i)); y += h + 20
        band(ch[key], [0.0]); base(ch[key])
    trace(ch['clock'], A['t'], A['clock'], COL['clock'], LW['line'], z=2.5)
    P, N = A['arms']['P%d' % (j + 1)], A['arms']['N%d' % (j + 1)]
    trace(ch['arms'], A['t'], P, SET[lp], LW['line'], z=2.6)
    trace(ch['arms'], A['t'], N, SET[ln], LW['line'], z=2.5, dash=(15, 9))
    S = [a + b for a, b in zip(P, N)]
    trace(ch['cell'], A['t'], S, COL['ink'], LW['line'], z=2.6)
    k = max(range(len(S)), key=lambda q: S[q] if TR - TC <= A['t'][q] <= TR else -9)
    C.note_mark('slot cell %d' % (j + 1), 'crest in the read period', S[k], *ch['cell'].P(A['t'][k], S[k]), chart=dict(name='cell', y0=ch['cell'].y0, h=ch['cell'].h, yr=list(ch['cell'].yr), ylog=False))
    yb = ch['cell'].y0 + ch['cell'].h
    for v in range(0, 15, 2):
        line([(ch['cell'].X(v), yb + 6), (ch['cell'].X(v), yb + 20)], LW['thin'], COL['ink'])
        if v % 4 == 0:
            text('%d' % v, ch['cell'].X(v), yb + 28, SM, COL['ink'], False, 'CENTER', 'TOP')
    v = D['cell_reads'][j]
    text('read: %s' % ('0.00' if abs(v) < 0.005 else minus('%+.2f' % v)) + (' steps' if i == 0 else ''), ch['clock'].X(TR - TC / 2), y0 - 40, SM, COL['ink'], True, 'CENTER', 'CENTER')
text('time after the start of the slot (ps)', XA + 1.5 * WA + GA, yb + 92, SM, COL['ink'], False, 'CENTER', 'TOP')
for key, a, b in (('clock', 'clock line', None), ('arms', 'arm P', 'arm N (dashed)'), ('cell', 'the cell:', 'P + N')):
    c = ch[key]
    ym = c.y0 + c.h / 2
    text(a, XA - 26, ym - (30 if b else 0), SM, COL['clock'] if key == 'clock' else COL['ink'], True, 'RIGHT', 'CENTER')
    if b:
        text(b.split(' (')[0], XA - 26, ym + 30, SM, COL['ink'], True, 'RIGHT', 'CENTER')
yl = yb + 186
rect(XA, yl - 22, 56, 44, READ, z=0.05); text('read period, 1 ps', XA + 72, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
line([(XA + 540, yl), (XA + 620, yl)], LW['line'], COL['ink']); text('arm P', XA + 636, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
C.dashed((XA + 810, yl), (XA + 890, yl), LW['line'], COL['ink'], dash=15, gap=9); text('arm N', XA + 906, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
text('amber (light): high set, teal (dark): low set', XA + 1080, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')

# ================================================================== (b) five slots of a row of four cells
YB = yl + 66
C.panel_letter('b', 60, YB, 'Five slots of a row of four cells, weights held')
B = D['b']
X0, XW = 330, 2010
n = len(D['slots'])
xr = (0.0, n * SP)
y = YB + 104
RH, WH = 58, 96                                                  # height of the line with input and product; height of the wave under it
for j in range(4):
    text('cell %d' % (j + 1), 60, y + 30, SM, COL['ink'], True, 'LEFT', 'CENTER')
    text('weight', 60, y + 30 + 62, SM, COL['mid'], False, 'LEFT', 'CENTER')
    C.trit_chip(274, y + 30 + 62, D['trit'][j], w=76, h=54)
    ch = C.Chart(X0, y + RH, XW, WH, xr, (-0.66, 0.66), name='wave of cell %d' % (j + 1))
    band(ch, [k * SP for k in range(n)]); base(ch)
    for k in range(n):
        p = D['trit'][j] * D['g'][j][k]
        xc = ch.X((k + 0.40) * SP)
        C.sign_mark(xc - 118, y + RH / 2 - 2, D['g'][j][k], r=22)
        text('\u00d7', xc - 72, y + RH / 2 - 2, SM, COL['mid'], False, 'CENTER', 'CENTER')
        C.trit_chip(xc - 14, y + RH / 2 - 2, D['trit'][j], w=70, h=46)
        text('=', xc + 46, y + RH / 2 - 2, SM, COL['mid'], False, 'CENTER', 'CENTER')
        C.trit_chip(xc + 104, y + RH / 2 - 2, p, w=70, h=46)
        a, b = k * SP, (k + 1) * SP
        i0 = [i for i, v in enumerate(B['t']) if a <= v <= b]
        line([ch.P(B['t'][i], B['cells'][j][i]) for i in i0], 4.0, PROD[p], 2.5)
    for k in range(1, n + 1):
        line([(ch.X(k * SP), y), (ch.X(k * SP), ch.y0 + ch.h)], LW['thin'], COL['light'], z=0.2)
    y += RH + WH + 16
# the sum
y += 6
ch = C.Chart(X0, y, XW, 170, xr, (-1.95, 1.95), name='sum')
band(ch, [k * SP for k in range(n)]); base(ch)
S = [sum(c) for c in zip(*B['cells'])]
trace(ch, B['t'], S, COL['ink'], 4.0)
text('sum on the', 60, y + 55, SM, COL['ink'], True, 'LEFT', 'CENTER')
text('strip pair', 60, y + 55 + 60, SM, COL['ink'], True, 'LEFT', 'CENTER')
for k in range(1, n + 1):
    line([(ch.X(k * SP), y), (ch.X(k * SP), y + 170)], LW['thin'], COL['light'], z=0.2)
y += 170 + 30
# the read of every slot
ch = C.Chart(X0, y, XW, 300, xr, (-4.1, 4.1), name='reads')
line([(ch.x0, ch.y0), (ch.x0, ch.y0 + ch.h)], LW['thin'], COL['ink'], z=2.0)
q = D['reads']
assert q['n'] == 3 and set(q['count']) <= {-3, -1, 1, 3}
for v in (-3, -1, 1, 3):
    line([(ch.x0 - 14, ch.Y(v)), (ch.x0, ch.Y(v))], LW['thin'], COL['ink'], z=2)
    text(minus('%+d' % v), ch.x0 - 24, ch.Y(v), SM, COL['ink'], False, 'RIGHT', 'CENTER')
    line([(ch.x0, ch.Y(v)), (ch.x0 + ch.w, ch.Y(v))], LW['thin'], COL['grid'], z=0.2)
for v in (-2, 0, 2):
    line([(ch.x0, ch.Y(v)), (ch.x0 + ch.w, ch.Y(v))], LW['line'], COL['ink'], z=1.0)
for k in range(1, n + 1):
    line([(ch.X(k * SP), ch.y0), (ch.X(k * SP), ch.y0 + ch.h)], LW['thin'], COL['light'], z=0.2)
for k in range(n):
    x = ch.X(k * SP + TR)
    C.ring(x, ch.Y(q['without'][k]), 18, 4.5, COL['ink'], z=3.0, n=40)
    C.circle(x, ch.Y(q['noise'][k]), 10, COL['cloud'], z=3.2)
    for key in ('without', 'noise'):
        C.note_mark('reads ' + key, 'slot %d' % D['slots'][k], q[key][k], x, ch.Y(q[key][k]), chart=dict(name='reads', y0=ch.y0, h=ch.h, yr=list(ch.yr), ylog=False))
    C.ptext('count ' + minus('%+d' % q['count'][k]), x - 40, ch.Y(q['count'][k]), SM, COL['ink'], True, 'RIGHT', 'CENTER')
text('read,', 60, y + 116, SM, COL['ink'], True, 'LEFT', 'CENTER')
text('in steps', 60, y + 116 + 60, SM, COL['ink'], True, 'LEFT', 'CENTER')
yb = y + 300
for v in range(0, 73, 10):
    line([(ch.X(v), yb + 6), (ch.X(v), yb + 20)], LW['thin'], COL['ink'])
    text('%d' % v, ch.X(v), yb + 28, SM, COL['ink'], False, 'CENTER', 'TOP')
text('time from the start of the first slot shown (ps); a slot takes %.2f ps' % SP, X0 + XW / 2, yb + 92, SM, COL['ink'], False, 'CENTER', 'TOP')
yl = yb + 188
C.ring(84, yl, 18, 4.5, COL['ink'], z=3.0, n=40); text('without noise', 118, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
C.circle(500, yl, 10, COL['cloud'], z=3.0); text('with thermal noise', 526, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
line([(1010, yl), (1090, yl)], LW['line'], COL['ink']); text('threshold, parity rule', 1106, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
text('first code, friction time 0.85 ps', 1700, yl, SM, COL['mid'], False, 'LEFT', 'CENTER')
print('FC8 F6: (b) at %d, bottom %d of %d' % (YB, yl + 30, Hd))
C.finish('F6')
