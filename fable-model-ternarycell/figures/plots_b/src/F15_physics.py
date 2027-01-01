# F15 - The row as a line, the reader, the hot cell, and power at 1 THz.  (a) The error of a count that the length of the strip alone makes, for a
# row read at one place.  (b) How many cells one read can tell apart against the length of the read, for a reader of published parts, and for the
# arms' own noise alone.  (c) A cell as to be built, with hot electrons, beside the two codes' cell.  (d) What the wave at 1 THz costs at the
# supply.  (e) Three readers for one tap of 4 cells: electronics of published parts, Part IV's pumped pair, light.
# Data: fc8_data.json, block F15.
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc8_common as C
from fc8_common import COL, FS, LW, text, line, rect

D = C.block('F15')
Wd, Hd = 2400, 2960
C.new_scene(Wd, Hd)
SM = FS['small']
GREY, DARK, INK = COL['one'], COL['mid'], COL['ink']
FRS = ('0.85', '0.40')
SH = {'0.85': 'circle', '0.40': 'triangle'}

rect(60, 30, Wd - 120, 124, COL['pale'], z=0.0, r=14)
text('A kinetic check, a field calculation, and arithmetic on published devices (one program each).', 90, 64, SM, INK, True, 'LEFT', 'CENTER')
text('Only the black and blue bars in (c) are from the two codes.', 90, 122, SM, INK, False, 'LEFT', 'CENTER')

# ================================================================== (a) the row as a line
YT = 192
C.panel_letter('a', 60, YT, 'A row is a line, not a point')
Y0, H = YT + 106, 470
A = C.Chart(250, Y0, 880, H, (0.84, 40), (0.004, 20), xlog=True, ylog=True, name='a')
A.frame((1, 2, 4, 8, 16, 32), (0.01, 0.1, 1, 10), 'cells read at one place', 'error of a count, steps', ylabel_dx=160)
for q, low in ((D['line']['plain']['quarter_um'], 0.004), ((D['line']['A']['quarter_um'] + D['line']['B']['quarter_um']) / 2, 0.0135)):
    K = (q + 0.2) / D['pitch_um']                                                    # a strip of K cells is K x 1.772 - 0.2 um long
    A.vline(K, COL['bad'], LW['line'] - 1, z=1.1, y1=A.Y(low))
for fr in FRS:                                                                       # the noise of hot arms, root of K
    s = D['noise'][fr]
    A.series([0.84, 40], [s * math.sqrt(0.84), s * math.sqrt(40)], COL['light'], LW['line'] + 3, z=0.9)
for key, col, dash, shape, code in (('plain', INK, False, 'circle', 1), ('A', DARK, False, 'square', 0), ('B', DARK, True, 'diamond', -1)):
    q = D['line'][key]
    xs, ys = [k for k, e in zip(q['K'], q['error']) if e > 1e-6], [e for e in q['error'] if e > 1e-6]
    A.series(xs, ys, col, LW['line'], dash=dash, z=2.0)
    for k, e in zip(xs, ys):
        A.mark('line %s' % key, 'K=%d' % k, k, e, shape, code, r=14, z=3.0, color=col)
C.ptext('noise of hot arms', A.X(0.9), A.Y(0.17), SM, DARK, False, 'LEFT', 'CENTER', pad=2)
e4 = D['line']['plain']['error'][2]
C.dashed_path([(A.X(4) + 20, A.Y(e4)), (A.x0 + A.w, A.Y(e4))], LW['line'], INK, dash=10, gap=10, z=1.6)
C.ptext('a tap every 4 cells: 0.01', A.x0 + A.w - 8, A.Y(e4) + 34, SM, INK, True, 'RIGHT', 'CENTER', pad=2)
text('quarter wave 7 \u00b5m', A.X(4.06) - 12, A.y0 - 26, SM, COL['bad'], False, 'RIGHT', 'CENTER')
text('21 to 22 \u00b5m', A.X(12.1) - 90, A.y0 - 26, SM, COL['bad'], False, 'LEFT', 'CENTER')

# ================================================================== (b) the reader
C.panel_letter('b', 1240, YT, 'A reader of published parts')
B = C.Chart(1400, Y0, 940, H, (0.7, 260), (0.8, 110), xlog=True, ylog=True, name='b')
B.frame((1, 3, 10, 30, 100), (1, 2, 4, 8, 16, 32, 64), 'length of one read, slots of 14.49 ps', 'cells told apart', ylabel_dx=120)
top = 7.4
rect(B.x0 + 2, B.y0, B.w, B.Y(top) - B.y0, '#F3E3DE', z=0.05)
for fr, col in zip(FRS, (INK, DARK)):
    q = D['slots'][fr]
    pts = q['one_tap']
    B.series([p[0] for p in pts], [p[1] for p in pts], col, LW['line'], z=2.0)
    for s, k in pts:
        B.mark('one tap %s' % fr, 'K=%d' % k, s, k, SH[fr], 1 if k <= 4 else 2, r=15, z=3.0, color=col)
    for s, w in ((q['each_tap'], 'each tap'), (q['four_taps'], 'added')):
        X, Y = B.X(s), B.Y(16)
        C.star(X, Y, r=20, color=col, z=3.3, open_=w == 'added')
        C.note_mark('row of 16 %s %s' % (w, fr), 'slots', s, X, Y, 'x', dict(name='b', x0=B.x0, w=B.w, xr=list(B.xr), xlog=True))
    X, Y = B.X(1), B.Y(D['ideal'][fr]['cells'])
    C.marker(X, Y, SH[fr], col, r=15, z=3.0, open_=False)
    C.arrow((X + 18, Y), (X + 90, Y), LW['line'], col, head=22, z=2.5)
    C.note_mark('ideal %s' % fr, 'cells', D['ideal'][fr]['cells'], X, Y, chart=dict(name='b', y0=B.y0, h=B.h, yr=list(B.yr), ylog=True, x=1))
c85, c40 = (D['ideal'][fr]['cells'] for fr in FRS)
C.ground(B.X(1) + 98, B.Y(c85) - 24, B.X(1) + 118 + C.advance('the arms\u2019 own noise alone:', SM), B.Y(c85) + 86, '#F3E3DE')
text('the arms\u2019 own noise alone:', B.X(1) + 108, B.Y(c85) + 4, SM, INK, False, 'LEFT', 'CENTER')
text('%d / %d cells in one slot' % (round(c85), round(c40)), B.X(1) + 108, B.Y(c85) + 58, SM, INK, False, 'LEFT', 'CENTER')
C.ptext('shaded: too long for one tap', B.x0 + B.w - 10, B.Y(2.35), SM, COL['bad'], False, 'RIGHT', 'CENTER', pad=2)
C.ptext('(a strip allows 4 to 7 cells)', B.x0 + B.w - 10, B.Y(2.35) + 54, SM, COL['bad'], False, 'RIGHT', 'CENTER', pad=2)
# the legends
yk = Y0 + H + 172
C.mark(80, yk, 'circle', 1, r=14); text('strip of the drawing, 46 \u00d7 20 nm', 112, yk, SM, INK, False, 'LEFT', 'CENTER')
C.mark(80, yk + 56, 'square', 0, r=14, color=DARK); text('strip with a metal head, 200 \u00d7 100 nm', 112, yk + 56, SM, INK, False, 'LEFT', 'CENTER')
C.mark(80, yk + 112, 'diamond', -1, r=14, color=DARK); text('strip with a metal head, 300 \u00d7 150 nm', 112, yk + 112, SM, INK, False, 'LEFT', 'CENTER')
s = D['slots']
C.marker(1260, yk, 'circle', INK, r=14); text('0.85 ps,', 1290, yk, SM, INK, False, 'LEFT', 'CENTER')
C.marker(1530, yk, 'triangle', DARK, r=14); text('0.40 ps: all cells on one tap', 1560, yk, SM, INK, False, 'LEFT', 'CENTER')
C.star(1260, yk + 56, r=19, color=INK)
text('row of 16, four taps, each decoded: %d / %d slots' % (s['0.85']['each_tap'], s['0.40']['each_tap']), 1290, yk + 56, SM, INK, False, 'LEFT', 'CENTER')
C.star(1260, yk + 112, r=19, color=INK, open_=True)
text('the four outputs added first: %d / %d slots' % (s['0.85']['four_taps'], s['0.40']['four_taps']), 1290, yk + 112, SM, INK, False, 'LEFT', 'CENTER')
yk += 112

# ================================================================== (c) the hot cell
YC = yk + 58
C.panel_letter('c', 60, YC, 'A cell as to be built is hot')
yy = YC + 40
C.pbar(1010, yy - 18, 50, 36, COL['code1']); text('first code', 1074, yy, SM, INK, False, 'LEFT', 'CENTER')
C.pbar(1330, yy - 18, 50, 36, COL['white'], edge=COL['code2'], lw=5); text('second code', 1394, yy, SM, INK, False, 'LEFT', 'CENTER')
C.pbar(1720, yy - 18, 50, 36, GREY); text('hot cell (kinetic check)', 1784, yy, SM, INK, False, 'LEFT', 'CENTER')
GROUPS = (('step, share of the rest density', 'step', 0.7, '%.3f'), ('electrons at the read, K', 'T', 860.0, '%.0f'), ('F of one cell, nearest count', 'F', 42.0, '%.1f'))
GX = (60, 850, 1610)
BW = 370
for (head, key, mx, fmt), gx in zip(GROUPS, GX):
    y = YC + 118
    text(head, gx, y, SM, INK, True, 'LEFT', 'CENTER')
    y += 52
    x0 = gx + 190
    ya = y - 26
    for fr in FRS:
        q = D['cell'][fr]
        text('%s ps' % fr, gx, y + 48, SM, INK, False, 'LEFT', 'CENTER')
        for c in ('first', 'second', 'hot'):
            v = q[c][key]
            if key == 'T' and c == 'second':
                continue
            lo = v[0] if isinstance(v, list) else None
            v = v[1] if isinstance(v, list) else v
            w = v / mx * BW
            yb = y - 20
            if key == 'T' and c == 'first':
                C.pbar(x0, yb + 24, w, 40, COL['code1'], z=1.6)
                text('353', x0 + w + 14, y + 24, SM, INK, False, 'LEFT', 'CENTER')
                C.note_mark('cell T codes %s' % fr, c, v, x0 + w, y + 24, 'x', dict(name='c T', x0=x0, w=BW, xr=[0, mx]))
                y += 96
                continue
            if c == 'first':
                C.pbar(x0, yb, w, 40, COL['code1'], z=1.6)
            elif c == 'second':
                C.pbar(x0, yb, w, 40, COL['white'], z=1.6, edge=COL['code2'], lw=5)
            else:
                C.pbar(x0, yb, w, 40, GREY, z=1.6)
                if lo:
                    line([(x0 + lo / mx * BW, yb), (x0 + lo / mx * BW, yb + 40)], 5, COL['white'], z=1.9, check=False)
            text(('%.0f\u2013%.0f' % (lo, v)) if lo else fmt % v, x0 + w + 14, y, SM, INK, c == 'hot', 'LEFT', 'CENTER')
            C.note_mark('cell %s %s' % (key, fr), c, v, x0 + w, y, 'x', dict(name='c ' + key, x0=x0, w=BW, xr=[0, mx]))
            y += 48
        y += 22
    line([(x0, ya), (x0, y - 40)], LW['thin'], INK, z=2.4, check=False)
YCE = y

# ================================================================== (d) power at 1 THz
YD = YCE + 14
C.panel_letter('d', 60, YD, 'What the wave costs: J per token')
assert D['efficiency'] == 0.002 and D['card_J'] == 1.95
yl = YD + 36
C.marker(1010, yl, 'square', DARK, r=14, open_=True); text('as a wave at 1 THz', 1040, yl, SM, INK, False, 'LEFT', 'CENTER')
C.marker(1560, yl, 'square', DARK, r=14); text('from the supply, 0.2 % (published)', 1590, yl, SM, INK, False, 'LEFT', 'CENTER')
XD, WD_ = 960, 1380
YP = YD + 92
RHD, GAPD = 54, 20
HD = 6 * RHD + 2 * GAPD + 10
e = C.Chart(XD, YP, WD_, HD, (3e-5, 40), (0, 1), xlog=True, name='d')
for k in range(-4, 2):
    v = 10.0 ** k
    line([(e.X(v), YP), (e.X(v), YP + HD)], LW['thin'], COL['grid'], z=0.2)
    line([(e.X(v), YP + HD), (e.X(v), YP + HD + 12)], LW['thin'], INK, z=2)
    C.mtext({-1: '0.1', -2: '0.01', -3: '0.001'}.get(k, C.pow10(k)), e.X(v), YP + HD + 20, SM, INK, False, 'CENTER', 'TOP')
line([(XD, YP + HD), (XD + WD_, YP + HD)], LW['thin'], INK, z=2)
C.dashed_path([(e.X(D['card_J']), YP - 6), (e.X(D['card_J']), YP + HD)], LW['line'], COL['bad'], dash=16, gap=12, z=1.3)
text('a graphics card takes 1.95 J (external, Part III)', XD + WD_, YP + HD + 84, SM, COL['bad'], False, 'RIGHT', 'TOP')
y = YP + 32
for key, w1, w2 in (('ideal', 'the arms\u2019 clock behind', 'a perfect reader, one slot'), ('clock', 'the arms\u2019 clock with the', 'reader of (b), 6 / 12 slots'), ('oscillators', 'the oscillators of the', 'mixers of that reader')):
    text(w1, 60, y, SM, INK, True, 'LEFT', 'CENTER'); text(w2, 60, y + RHD, SM, INK, False, 'LEFT', 'CENTER')
    for i, fr in enumerate(FRS):
        a, b = D['power'][fr][key]
        assert abs(a / D['efficiency'] / b - 1) < 1e-9
        ys = y + i * RHD
        text('%s ps' % fr, XD - 20, ys, SM, INK, False, 'RIGHT', 'CENTER')
        C.arrow((e.X(a) + 14, ys), (e.X(b) - 16, ys), LW['line'], DARK, head=24, z=1.6)
        C.marker(e.X(a), ys, 'square', DARK, r=15, z=3, open_=True)
        C.marker(e.X(b), ys, 'square', DARK, r=15, z=3)
        for nm, v in (('wave', a), ('supply', b)):
            C.note_mark('power %s %s' % (key, fr), nm, v, e.X(v), ys, 'x', dict(name='d', x0=e.x0, w=e.w, xr=list(e.xr), xlog=True))
        s_ = ('%.3f' if b < 0.1 else '%.2f' if b < 1 else '%.1f') % b
        C.ptext(s_, e.X(b) + 26, ys, SM, INK, True, 'LEFT', 'CENTER', pad=2, gz=1.45)
    y += 2 * RHD + GAPD
assert [D['slots'][fr]['each_tap'] for fr in FRS] == [6, 12] == [D['power'][fr]['slots'] for fr in FRS]

# ================================================================== (e) three readers for one tap
YE = YP + HD + 84 + 50 + 34
C.panel_letter('e', 60, YE, 'Three readers of a tap: pJ per read')
yl = YE + 36
C.marker(1190, yl, 'square', DARK, r=14, open_=True); text('at the device', 1220, yl, SM, INK, False, 'LEFT', 'CENTER')
C.marker(1600, yl, 'square', DARK, r=14); text('from the supply', 1630, yl, SM, INK, False, 'LEFT', 'CENTER')
text('slots', 2340, yl, SM, INK, True, 'RIGHT', 'CENTER')
XE, WE, YQ = 960, 1000, YE + 90
RHE, GAPE = 50, 14
HE = 8 * RHE + 3 * GAPE + 10
r = C.Chart(XE, YQ, WE, HE, (0.4, 5e4), (0, 1), xlog=True, name='e')
for k in range(0, 5):
    v = 10.0 ** k
    line([(r.X(v), YQ), (r.X(v), YQ + HE)], LW['thin'], COL['grid'], z=0.2)
    line([(r.X(v), YQ + HE), (r.X(v), YQ + HE + 12)], LW['thin'], INK, z=2)
    text(format(int(v), ','), r.X(v), YQ + HE + 20, SM, INK, False, 'CENTER', 'TOP')
line([(XE, YQ + HE), (XE + WE, YQ + HE)], LW['thin'], INK, z=2)


def sig(v, n):
    """v with n significant digits, thousands with a comma"""
    q = 10.0 ** (math.floor(math.log10(v)) - n + 1)
    return format(int(round(round(v / q) * q)), ',') if v >= 10 else '%.*f' % (max(0, n - 1 - int(math.floor(math.log10(v)))), v)


y = YQ + 30
for key, w1, w2, n in (('electronic', 'electronics of', 'published parts', 3), ('pair', 'Part IV\u2019s pumped pair,', 'pump source of 0.8 \u00d7 10^{-6}', 2), ('light_130', 'light, the measured', 'modulator', 2), ('light_40', 'light, the best value', 'of its class', 2)):
    text(w1, 60, y, SM, INK, True, 'LEFT', 'CENTER'); C.mtext(w2, 60, y + RHE, SM, INK, False, 'LEFT', 'CENTER')
    for i, fr in enumerate(FRS):
        q, ys = D['readers'][fr][key], y + i * RHE
        text('%s ps' % fr, XE - 20, ys, SM, INK, False, 'RIGHT', 'CENTER')
        dv, sp = q['device'], q['supply']
        assert max(dv) < min(sp)
        C.arrow((r.X(dv[-1]) + 14, ys), (r.X(sp[0]) - 15, ys), LW['line'], DARK, head=22, z=1.6)
        for nm, v, op in (('device', dv, True), ('supply', sp, False)):
            if len(v) == 1:
                C.marker(r.X(v[0]), ys, 'square', DARK, r=14, z=3, open_=op)
            else:
                C.pbar(r.X(v[0]), ys - 14, r.X(v[1]) - r.X(v[0]), 28, COL['white'] if op else DARK, z=3, edge=DARK, lw=5)
            for j, u in enumerate(v):
                C.note_mark('reader %s %s' % (key, fr), '%s %d' % (nm, j), u, r.X(u), ys, 'x', dict(name='e', x0=r.x0, w=r.w, xr=list(r.xr), xlog=True))
        C.ptext('\u2013'.join(sig(u, n) for u in sp), r.X(sp[-1]) + 26, ys, SM, INK, True, 'LEFT', 'CENTER', pad=2, gz=1.45)
        text('\u2013'.join(sig(u, 2) if len(q['slots']) > 1 else '%d' % u for u in q['slots']), 2340, ys, SM, INK, False, 'RIGHT', 'CENTER')
    y += 2 * RHE + GAPE
yb = YQ + HE + 116
text('The pair: Part IV (external) and one circuit model; with a lossless pump source %s / %s pJ from the supply.' % (sig(D['readers']['0.85']['pair']['device'][0], 2), sig(D['readers']['0.40']['pair']['device'][0], 2)), 60, yb, SM, DARK, False, 'LEFT', 'CENTER')
print('FC8 F15: (c) %d, (d) %d, (e) %d, bottom %d of %d' % (YC, YD, YE, yb + 28, Hd))
C.finish('F15')
