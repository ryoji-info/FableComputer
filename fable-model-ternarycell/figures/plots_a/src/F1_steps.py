# F1 - From one arm to a unit, for the first-time reader, in four steps from top to bottom.  (a) Part VII's arm: a section along the arm, the
# length to scale, the thickness enlarged, with a sketch of the wave; at the right two and a half periods of the recorded waves of an arm at the
# high and at the low set.  (b) Part VII's half adder from above.  (c) The ternary cell of this Part, in the same view.  (d) A corner of the
# unit as a matrix of weights with its inputs and counts, and the whole unit.  Under it: what stands around the unit in a machine.
# Data: fc8_data.json, block F1 (there with the sources).  The views from above are to scale; pale parts, clock lines, the space between the
# arms, readers and the last line are layout of the drawing and not modelled.
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc8_common as C
from fc8_common import COL, FS, LW, text, line, arrow, rect, srect, tint, minus

D = C.block('F1')
nm, wid, gapa = D['nm'], float(D['width']), float(D['space'])
Wd, Hd = 2400, 2920
C.new_scene(Wd, Hd)
SM = FS['small']
HALF = nm['sheet'] / 2
st0, st1 = HALF - nm['strip'], HALF                               # places along the arm, nm from its middle
cl1 = nm['half']
in1 = nm['inner'] / 2
so0 = in1 + nm['gap']
co = nm['contact'] / 2
GAP0 = 6.0                                                        # half of the slit between the two gate halves in the drawing (in the model a step 10 nm wide)
XR = 1440                                                         # left edge of the right column


def head(letter, y, title, words):
    C.panel_letter(letter, 60, y, title)
    text(words, 168, y + 104, SM, COL['ink'], False, 'LEFT', 'CENTER')


# ================================================================== (a) the arm
head('a', 36, 'The arm (Part VII)', 'A 1-THz burst on two gate halves drives a wave in graphene; the levels of the S gates turn its phase.')
s = 1.60                                                          # units per nm along the arm
xm = 60 + 40 + HALF * s
X = lambda q: xm + q * s
yw = 262                                                          # axis of the sketch of the wave
A_ = 56
text('the wave (sketch)', xm, yw - 62, SM, COL['ink'], True, 'CENTER', 'CENTER')
line([(X(-HALF), yw), (X(HALF), yw)], LW['thin'], COL['light'], z=0.3)
for sg, dash in ((1, None), (-1, (14, 10))):
    pts = [(X(-HALF + nm['sheet'] * k / 60.0), yw - sg * A_ * math.sin(math.pi * (-0.5 + k / 60.0))) for k in range(61)]
    if dash:
        C.dashed_path(pts, LW['thin'] + 1, COL['one'], dash=dash[0], gap=dash[1], z=2.0)
    else:
        line(pts, LW['wave'], COL['ink'], z=2.5)
yt = 352                                                          # upper face of the top layer
HT, H1, HS, H2, HB = 72, 52, 52, 26, 46                           # drawn heights: top layer, hBN with the sheet, S gates, hBN, back gate
rect(X(-HALF), yt + HT, nm['sheet'] * s, H1 + HS + H2, COL['hbn'], z=0.05)
for a, b, col, name in ((-st1, -st0, COL['strip'], 'strip L'), (-cl1, -GAP0 / 2, COL['t1'], 'TL'), (GAP0 / 2, cl1, COL['t1'], 'TR'), (st0, st1, COL['strip'], 'strip R')):
    ob = rect(X(a), yt, (b - a) * s, HT, col, z=0.5, name=name)
    if 'strip' in name:
        C.measured('(a) ' + name, ob, nm['strip'], s, 'x')
for q, kind in ((-cl1 / 2, 'TL'), (cl1 / 2, 'TR')):
    text('clock', X(q) - 46, yt + HT / 2, SM, COL['white'], True, 'CENTER', 'CENTER')
    C.sign_mark(X(q) + 72, yt + HT / 2, D['signs']['P'][kind], 25, z=1.4)
ysh = yt + HT + H1 / 2
ob = rect(X(-HALF), ysh - 4, nm['sheet'] * s, 8, COL['gr'], z=0.6, name='sheet')
C.measured('(a) sheet', ob, nm['sheet'], s, 'x')
rect(X(-co), ysh - 13, 2 * co * s, 26, COL['cont'], z=0.55, name='side contact')
line([(xm, ysh), (xm, yw + 72)], LW['thin'], COL['ink'], z=3.0, check=False)      # the leader of the contact, up through the slit of the top gate
C.circle(xm, ysh, 7, COL['ink'], z=3.1)
text('contact', xm + 14, yw + 54, SM, COL['ink'], False, 'LEFT', 'CENTER')
yS = yt + HT + H1
for a, b, w in ((-HALF, -so0, 'outer'), (-in1, in1, 'inner S gate'), (so0, HALF, 'outer')):
    ob = rect(X(a), yS, (b - a) * s, HS, COL['s'], z=0.5, name='S gate')
    C.measured('(a) S gate, ' + w, ob, nm['inner'] if 'inner' in w else nm['outer'], s, 'x')
    text(w, X((a + b) / 2), yS + HS / 2 + 1, SM, COL['white'], True, 'CENTER', 'CENTER')
yB = yS + HS + H2
rect(X(-HALF), yB, nm['sheet'] * s, HB, COL['bg'], z=0.3, name='back gate')
text('back gate', xm, yB + HB / 2 + 1, SM, COL['white'], True, 'CENTER', 'CENTER')
yd = yB + HB + 34
C.dim_h(X(-HALF), X(HALF), yd, None, ya=yB + HB + 4)
text('%g nm (to be built: %g nm)' % (nm['sheet'], D['nm_built']['sheet']), X(-HALF), yd + 40, SM, COL['ink'], False, 'LEFT', 'CENTER')
text('length to scale, thickness enlarged', X(HALF), yd + 40, SM, COL['mid'], False, 'RIGHT', 'CENTER')
xl = X(HALF) + 30
for y1, yy, w in ((yt + HT / 2, yt + 6, 'strip'), (ysh, ysh + 4, 'sheet')):
    line([(X(HALF) + 2, y1), (xl, yy)], LW['thin'] - 0.5, COL['ink'], z=3.0)
    text(w, xl + 8, yy, SM, COL['ink'], False, 'LEFT', 'CENTER')
# the recorded waves
W_ = D['waves']
x0, w0 = 1530, 2330 - 1530
c1 = C.Chart(x0, 268, w0, 92, (W_['t'][0], W_['t'][-1]), (-0.30, 0.30), name='clock')
c2 = C.Chart(x0, 392, w0, 190, (W_['t'][0], W_['t'][-1]), (-0.72, 0.72), name='waves')
for c in (c1, c2):
    line([(c.x0, c.Y(0)), (c.x0 + c.w, c.Y(0))], LW['thin'], COL['light'], z=0.3)
c1.series(W_['t'], W_['clock'], COL['clock'], LW['line'], z=2.4)
c2.series(W_['t'], W_['high'], COL['plus'], LW['line'] + 1, z=2.6)
c2.series(W_['t'], W_['low'], COL['minus'], LW['line'] + 1, dash=True, pattern=(20, 11), z=2.5)
text('clock', x0, 236, SM, COL['clock'], True, 'LEFT', 'CENTER')
text('waves of two arms (first code)', x0 + 165, 236, SM, COL['mid'], False, 'LEFT', 'CENTER')
# the bracket: where the 1-THz part of each curve falls through zero (the curves have harmonics; their crests lie 0.14 ps apart, not 0.16)
ps = D['shift_deg']['first'] / 360.0                              # between the outputs of the code, which are the 1-THz parts; the period is 1 ps
N2, w1, zero = 100, 2 * math.pi, {}                               # the last two periods, 50 samples each
assert abs(W_['t'][-1] - W_['t'][-51] - 1.0) < 1e-3
yy = c2.y0 + c2.h + 10
for key in ('high', 'low'):
    a, b = (sum(v * f(w1 * q) for q, v in zip(W_['t'][-N2:], W_[key][-N2:])) * 2 / N2 for f in (math.cos, math.sin))
    zero[key] = 9.0 + (math.atan2(b, a) / w1 + 0.25) % 1.0        # a cos + b sin = r cos(w t - p) falls through zero a quarter period after its crest
    line([(c2.X(zero[key]), c2.Y(0.16)), (c2.X(zero[key]), yy + 14)], LW['thin'], COL['ink'], z=1.5)
    C.note_mark('bracket ' + key, 'the 1-THz part falls through zero, ps', zero[key], c2.X(zero[key]), c2.Y(0), 'x', chart=dict(name='waves', x0=c2.x0, w=c2.w, xr=list(c2.xr)))
assert abs((zero['low'] - zero['high']) - ps) < 0.001 and abs(D['shift_deg']['first'] - D['shift_deg']['second']) < 0.5
line([(c2.X(zero['high']), yy + 6), (c2.X(zero['low']), yy + 6)], LW['line'], COL['ink'], z=2)
text('%.2f ps' % ps, c2.X((zero['high'] + zero['low']) / 2), yy + 40, SM, COL['ink'], True, 'CENTER', 'CENTER')
yy += 40
line([(x0, yy), (x0 + 60, yy)], LW['line'] + 1, COL['plus'], z=2); text('high set', x0 + 72, yy, SM, COL['ink'], False, 'LEFT', 'CENTER')
C.dashed((x0 + w0 - 260, yy), (x0 + w0 - 200, yy), LW['line'] + 1, COL['minus'], dash=20, gap=11, z=2); text('low set', x0 + w0 - 186, yy, SM, COL['ink'], False, 'LEFT', 'CENTER')


# ================================================================== views from above, the same for (b) and (c)
s2 = 0.36
XA = 420.0                                                        # left edge of the sheet of the first arm


def above(y0, names, signs):
    """two arms side by side from above: halves of the top gate with the sign of the clock, read strips; y0: upper end of the sheets"""
    Y = lambda q: y0 + (q + HALF) * s2
    xs = (XA, XA + (wid + gapa) * s2)
    xe = xs[1] + wid * s2
    xread = xe + 130
    for a, b in ((-st1, -st0), (st0, st1)):
        rect(XA - 30, Y(a), xe + 70 - XA + 30, (b - a) * s2, tint(COL['strip'], 0.60), z=0.3, name='strips, layout')
    for x, n, sg in zip(xs, names, signs):
        for a, b in ((-st1, -st0), (st0, st1)):
            ob = srect(x, Y(a), wid * s2, (b - a) * s2, COL['strip'], 0.5, 'strip over arm ' + n, wid, nm['strip'], s2)
        for a, b, h in ((-cl1, 0.0, 'TL'), (0.0, cl1, 'TR')):
            srect(x, Y(a), wid * s2, (b - a) * s2, COL['t1'], 0.5, '%s of arm %s' % (h, n), wid, nm['half'], s2)
            C.sign_mark(x + wid * s2 / 2, Y((a + b) / 2), sg[h], 25, z=1.4)
        line([(x, Y(0)), (x + wid * s2, Y(0))], 4, COL['white'], z=0.8, check=False)
        text('arm ' + n, x + wid * s2 / 2, y0 - 34, SM, COL['ink'], True, 'CENTER', 'CENTER')
    # the read: the difference of the two strips, against the clock
    for q in (-(st0 + st1) / 2, (st0 + st1) / 2):
        line([(xe + 70, Y(q)), (xread, Y(q)), (xread, Y(0) + math.copysign(28, q))], LW['line'], COL['strip'], z=0.9, check=False)
    C.mixer_mark(xread, Y(0), 28, z=2.0)
    arrow((xread + 32, Y(0)), (XR - 34, Y(0)), LW['line'], COL['ink'], head=22)
    text('read', (xread + 32 + XR - 34) / 2 - 8, Y(0) - 34, SM, COL['ink'], True, 'CENTER', 'CENTER')
    return xs, Y, xe


AX = (XR + 340, XR + 570, XR + 800)                               # the three places of the read axis


def axis(y, words):
    arrow((AX[0] - 110, y), (AX[2] + 85, y), LW['line'], COL['ink'], head=22, z=1.0)
    for x in ((AX[0] + AX[1]) / 2, (AX[1] + AX[2]) / 2):
        C.dashed((x, y - 34), (x, y + 34), LW['line'], COL['ink'], dash=11, gap=8, z=1.2)
    for x, w in zip(AX, words):
        C.circle(x, y, 15, COL['ink'], z=2.0)
        text(w, x, y - 50, SM, COL['ink'], True, 'CENTER', 'CENTER')


YB = 752
head('b', YB, 'The half adder (Part VII): two arms on one strip pair', 'Each bit sets the S gates of one arm. The strips add the waves; two thresholds give SUM and CARRY.')
y0 = YB + 196
xs, Y, xe = above(y0, 'AB', (D['signs']['P'], D['signs']['P']))
yc = Y(HALF) + 48
for x, b, n in ((xs[0], 1, 'a'), (xs[1], 0, 'b')):
    C.chip(x + wid * s2 / 2, yc, 'bit %s = %d' % (n, b), COL['plus'] if b else COL['minus'], 220, 58)
text('S gates', 60, yc, SM, COL['ink'], True, 'LEFT', 'CENTER')
text('clock', 60, Y(0), SM, COL['clock'], True, 'LEFT', 'CENTER')
text('strips', 60, Y(-(st0 + st1) / 2), SM, COL['ink'], True, 'LEFT', 'CENTER')
ya = y0 + 74
axis(ya, ('0 ones', '1 one', '2 ones'))
for k, (name, vals) in enumerate((('SUM', (0, 1, 0)), ('CARRY', (0, 0, 1)))):
    yy = ya + 88 + 74 * k
    text(name, XR, yy, SM, COL['ink'], True, 'LEFT', 'CENTER')
    for x, v in zip(AX, vals):
        C.chip(x, yy, '%d' % v, COL['plus'] if v else COL['minus'], 96, 58)

YC = yc + 64
head('c', YC, 'The ternary cell (this Part): two arms read against each other', 'The weight stays on the S gates, the input is the sign of the burst; the two waves leave weight \u00d7 input.')
y0 = YC + 204
xs, Y, xe = above(y0, 'PN', (D['signs']['P'], D['signs']['N']))
xc = xs[0] + wid * s2 + gapa * s2 / 2
for dx in (-13, 13):                                              # the clock line of the cell: two wires (layout)
    line([(xc + dx, y0 - 30), (xc + dx, Y(HALF) + 12)], 6, tint(COL['clock'], 0.25), z=1.0, check=False)
C.sign_mark(xc, y0 - 46, 1, 25, z=1.4)
yc = Y(HALF) + 48
word = {'H': ('high', COL['plus']), 'L': ('low', COL['minus'])}
for x, n in zip(xs, 'PN'):
    w, col = word[D['trits']['+1'][n]]
    C.chip(x + wid * s2 / 2, yc, w, col, 220, 58)
text('S gates, held:', 60, yc - 24, SM, COL['ink'], True, 'LEFT', 'CENTER')
text('weight +1', 60, yc + 36, SM, COL['ink'], False, 'LEFT', 'CENTER')
text('clock, input:', 60, Y(0) - 28, SM, COL['clock'], True, 'LEFT', 'CENTER')
text('sign +1', 60, Y(0) + 32, SM, COL['clock'], False, 'LEFT', 'CENTER')
ya = y0 + 74
axis(ya, (minus('-1 step'), '0', '+1 step'))
for k, inp in enumerate((1, -1)):
    yy = ya + 88 + 74 * k
    text('weight at', XR, yy, SM, COL['ink'], True, 'LEFT', 'CENTER')
    C.sign_mark(XR + 250, yy, inp, 24, z=1.4)
    for x, v in zip(AX, (-1, 0, 1)):
        C.trit_chip(x, yy, v * inp, 96, 58)                       # the weight that gives the read v at the input inp: v = weight x input

# ================================================================== (d) a row and a unit
YD = yc + 92
head('d', YD, 'A row and a unit (this Part): a matrix of weights', 'One strip pair adds the products of its cells; rows and clock lines form the matrix.')
E, U = D['example'], D['unit']
PX, PY, x0, y0 = 178.0, 90.0, 420.0, YD + 286
xread = x0 + 4 * PX + 20
for c in range(4):
    x = x0 + c * PX + 60
    for dx in (-9, 9):
        line([(x + dx, y0 - 62), (x + dx, y0 + 3 * PY + 44)], 5, tint(COL['clock'], 0.25), z=0.5, check=False)
    C.sign_mark(x, y0 - 86, E['inputs'][c], 25, z=1.4)
text('inputs, one slot', 380, y0 - 86, SM, COL['clock'], True, 'RIGHT', 'CENTER')
for r in range(4):
    y = y0 + r * PY
    for dy in (-34, 34):
        rect(x0 - 10, y + dy - 5, 4 * PX - 50, 10, COL['strip'], z=0.7)
    for c in range(4):
        C.trit_chip(x0 + c * PX + 60, y, E['trits'][r][c], 104, 52, z=1.0)
    line([(x0 + 4 * PX - 60, y - 34), (xread, y - 34), (xread, y - 24)], LW['line'], COL['strip'], z=0.7, check=False)
    line([(x0 + 4 * PX - 60, y + 34), (xread, y + 34), (xread, y + 24)], LW['line'], COL['strip'], z=0.7, check=False)
    C.mixer_mark(xread, y, 24, z=2.0)
    n = sum(E['trits'][r][c] * E['inputs'][c] for c in range(4))
    assert n == E['counts'][r]
    arrow((xread + 28, y), (xread + 92, y), LW['line'], COL['ink'], head=20)
    text('count %s' % ('0' if n == 0 else minus('%+d' % n)), xread + 108, y, SM, COL['ink'], True, 'LEFT', 'CENTER')
    text('row %d' % (r + 1), 60, y, SM, COL['ink'], True, 'LEFT', 'CENTER')
# the whole unit, to scale as to be built: every box one cell
s3 = 0.0245
cx, cy = 2 * (wid + gapa) * s3, (D['nm_built']['sheet'] + gapa) * s3
ux, uy = 1530, YD + 226
for r in range(U['rows']):
    for c in range(U['lines']):
        t = E['trits'][r][c]
        rect(ux + c * cx + 1.5, uy + r * cy + 1.5, cx - 3, cy - 3, {1: COL['plus'], -1: COL['minus'], 0: '#ECECEC'}[t], z=0.4)      # in grey: +1 middle, -1 dark, 0 nearly white
C.outline(ux - 5, uy - 5, U['lines'] * cx + 10, U['rows'] * cy + 10, 3, COL['mid'], z=0.6)
C.outline(ux - 1, uy - 1, 4 * cx + 2, 4 * cy + 2, 6, COL['ink'], z=0.9)
text('the whole unit; at the left its corner', ux - 5, uy - 40, SM, COL['ink'], True, 'LEFT', 'CENTER')
um = lambda v: v / 1000.0
assert U['rows'] * U['lines'] == U['cells'] and 2 * U['cells'] == U['arms'] and U['cells'] // U['taps'] == 4
print('FC8 the whole unit is %.1f x %.1f um as to be built' % (um(2 * U['lines'] * (wid + gapa)), um(U['rows'] * (D['nm_built']['sheet'] + gapa))))
text('%d rows by %d clock lines, %d cells;' % (U['rows'], U['lines'], U['cells']), ux - 5, uy + U['rows'] * cy + 40, SM, COL['ink'], False, 'LEFT', 'CENTER')
text('a reader for every %d cells of a row' % (U['cells'] // U['taps']), ux - 5, uy + U['rows'] * cy + 98, SM, COL['ink'], False, 'LEFT', 'CENTER')

# ================================================================== what stands around the unit
YE = y0 + 3 * PY + 140
line([(60, YE - 30), (2340, YE - 30)], LW['thin'], COL['light'], z=0.3)
text('Around the unit in a machine (none of it is in the model of the two codes; see Figure 14)', 60, YE + 20, SM, COL['ink'], True, 'LEFT', 'CENTER')
boxes = (('1-THz source', COL['white'], COL['clock']), ('sign switches', COL['white'], COL['clock']), ('unit', COL['pale'], COL['ink']), ('readers', COL['white'], COL['ink']), ('adders', COL['white'], COL['ink']), ('memory', COL['white'], COL['ink']))
bw = [C.advance(b[0], SM, True) + 56 for b in boxes]
gap = (2280 - sum(bw)) / (len(boxes) - 1)
x, yb = 60, YE + 94
mid = {}
for (w, fill, col), b in zip(boxes, bw):
    rect(x, yb - 34, b, 68, fill, z=0.6, r=12)
    line(C.rect_pts(x, yb - 34, b, 68, 12), 4, col, z=0.8, closed=True, check=False)
    text(w, x + b / 2, yb + 1, SM, col, True, 'CENTER', 'CENTER')
    mid[w] = (x, x + b)
    x += b + gap
for p, q in zip(boxes[:-1], boxes[1:]):
    arrow((mid[p[0]][1] + 8, yb), (mid[q[0]][0] - 8, yb), LW['line'], q[2] if q[0] == 'sign switches' else (COL['clock'] if q[0] == 'unit' else COL['ink']), head=20)
xu = sum(mid['unit']) / 2
w = C.advance('latches', SM, True) + 56
rect(xu - w / 2, yb + 72, w, 64, COL['white'], z=0.6, r=12)
line(C.rect_pts(xu - w / 2, yb + 72, w, 64, 12), 4, COL['s'], z=0.8, closed=True, check=False)
text('latches', xu, yb + 105, SM, COL['s'], True, 'CENTER', 'CENTER')
arrow((xu, yb + 70), (xu, yb + 38), LW['line'], COL['s'], head=18)
print('FC8 F1: (b) at %d, (c) at %d, (d) at %d, last line at %d, bottom %d of %d' % (YB, YC, YD, YE, yb + 142 + 30, Hd))
C.finish('F1')
