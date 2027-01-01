# F4 - The row and the unit.  (a) A piece of the unit, 4 rows of 8 cells, taken apart layer by layer in three dimensions, and put together.
# (b) One row of 16 cells from above, to scale, with its four taps, beside the quarter of the wave on its strip.  (c) One read as an example:
# one slot of one stored row of the first code, read as four taps of 4 cells, with the read axis and the two decodings.
# (a) and (b) are built from one list of rectangles, fc8_layout.py (lengths from fc8_data.json, there with their sources).
# Full colour: parts that the model of the two codes has, with the model's lengths along the arm and the model's width.  Pale: layout of the
# drawing.  Heights in (a) are not to scale.  The finished scene is measured again: work\F4_scale.json.
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc8_common as C
from fc8_common import COL, FS, LW, V, text, stext, line, arrow, rect, tint, dim_h, dashed, dashed_path, scale_bar, signed
import fc8_layout as LY
from mathutils import Matrix

Wd, Hd = 2400, 3100
C.new_scene(Wd, Hd)
C.S['facets'] = True                                   # even shades on the faces of the solids, no light and no noise
SMALL = FS['small']
EX = V('example')
ROWS, CELLS = 4, 8
order = ('row_trits_g19', 'row_trits_g18', 'row_trits_g17', 'row_trits_g16')     # the front row (the last one) is the row of the example
LEV = [[q[3] for q in V(k)] for k in order]
assert [LEV[-1][2 * c:2 * c + 2] for c in range(CELLS)] == EX['levels'][:CELLS]
KTAP = int(V('cells_per_tap'))
RECTS = LY.rects(ROWS, CELLS, LEV, KTAP)
assert not LY.overlaps(RECTS), LY.overlaps(RECTS)[:3]
KIND = {'sub': COL['sub'], 'bg': COL['bg'], 'latch': COL['mem'], 'reader': COL['strip'], 's': COL['s'], 'gr': COL['gr'], 'cont': COL['cont'], 't1': COL['t1'], 'strip': COL['strip'], 'clk': COL['clock']}


def colour(q):
    if q['kind'] in ('sub', 'latch'):
        return KIND[q['kind']]
    return KIND[q['kind']] if q['model'] else tint(KIND[q['kind']], 0.25 if q['kind'] == 'clk' else 0.60)


def um(v, d=1):
    return '%.*f \u00b5m' % (d, v)


# ================================================================== (a) taken apart
C.panel_letter('a', 60, 36, 'A piece of the unit, taken apart: %d rows of %d cells' % (ROWS, CELLS))
nl, nr, nc, na = (int(q) for q in V('unit_cells'))
text('The whole unit: %d clock lines by %d rows, %d cells, %d arms, %d taps.' % (nl, nr, nc, na, V('taps_per_unit')), 168, 122, SMALL, COL['mid'], False, 'LEFT', 'TOP')
AZ, EL, K = -14.0, 27.0, 0.1085
base = Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0)))                        # model y -> to the right, z -> up, x -> towards the viewer
R3 = Matrix.Rotation(math.radians(EL), 3, 'X') @ Matrix.Rotation(math.radians(AZ), 3, 'Y') @ base
TH = {'elec': 60.0, 'back': 60.0, 'S': 90.0, 'sheet': 26.0, 'top': 110.0, 'clock': 70.0}


def model3d(origin, k, z0, name, measure=False):
    grp = C.empty(name)
    grp.matrix_world = Matrix.Translation(origin) @ R3.to_4x4() @ Matrix.Scale(k, 4)
    for q in RECTS:
        th = {'latch': 150.0, 'reader': 230.0, 'cont': 70.0}.get(q['kind'], TH[q['level']])
        zb = z0[q['level']] + (TH['elec'] if q['kind'] in ('latch', 'reader') else 0.0)
        m = C.pbr(colour(q), 0.45, 0.0 if q['kind'] == 'gr' else 0.3)
        ob = C.box(((q['x0'] + q['x1']) / 2, (q['y0'] + q['y1']) / 2, zb + th / 2), (q['x1'] - q['x0'], q['y1'] - q['y0'], th), m, grp, q['name'])
        if measure and q['model'] and q['row'] is not None:
            for ax, nm in (('x', q['x1'] - q['x0']), ('y', q['y1'] - q['y0'])):
                C.S['meas'].append(dict(name='(a) %s row %s arm %s' % (q['name'], q['row'], q['arm']), ob=ob, nm=nm, scale=1.0, axis=ax, world=False))
        if q['name'] == 'TR':                                             # the slit between the two halves of the top gate, as a dark line
            C.box((q['x0'] - LY.HM, (q['y0'] + q['y1']) / 2, zb + th + 1), (24, q['y1'] - q['y0'], 4), C.emit('#10203F'), grp, 'slit')
        if q['name'] == 'Si':                                             # the held level as a plate on the inner S gate: amber = high, teal = low
            C.box(((q['x0'] + q['x1']) / 2, (q['y0'] + q['y1']) / 2, zb + th + 12), (0.62 * (q['x1'] - q['x0']), 0.70 * (q['y1'] - q['y0']), 24), C.pbr(COL['plus'] if q['state'] == 'H' else COL['minus'], 0.45, 0.2), grp, 'level')
    return grp


GAP = {'elec': -600.0, 'back': 2100.0, 'S': 2200.0, 'sheet': 4400.0, 'top': 6550.0, 'clock': 8650.0}
grp = model3d((846.0, -1322.0, -3000.0), K, GAP, 'unit_apart', True)
P = lambda x, y, lv, up=1.0: C.to_px(grp, (x, y, GAP[lv] + up * TH[lv]))
XF = LY.x_row(ROWS - 1, ROWS)                                            # middle of the front row
# the inputs of one slot at the rear ends of the clock lines
for c in range(CELLS):
    y = LY.y_arm(2 * c, 2 * CELLS) + LY.W + LY.G / 2
    px = P(LY.x_row(0, ROWS) - LY.half - 100, y, 'clock')
    C.sign_mark(px[0] + 10, px[1] - 36, EX['signs'][c], 27, z=6)
px = P(LY.x_row(0, ROWS) - LY.half - 100, LY.y_arm(0, 2 * CELLS), 'clock')
text('the inputs of one slot', px[0] - 20, px[1] - 92, SMALL, COL['clock'], True, 'LEFT', 'CENTER')
# the weights of the front row under its S gates
for c in range(CELLS):
    y = LY.y_arm(2 * c, 2 * CELLS) + LY.W + LY.G / 2
    px = P(XF + LY.half + 100, y, 'back', 0.0)
    C.trit_chip(px[0] - 2, px[1] + 40, EX['trits'][c], 84, 52, z=6)
# the taps of the front row: from the two strips down to the reader (real lines in space, so that parts can hide them)
for t in range(CELLS // KTAP):
    yq = LY.tap_y(t, CELLS, KTAP) + LY.G / 2 - 25 - V('tap_lead') / 2
    for sg in (-1, 1):
        xq = XF + sg * (LY.half + 60)
        z = GAP['elec'] + TH['elec'] + 240
        while z < GAP['top'] - 10:
            z1 = min(z + 130, GAP['top'] - 10)
            C.box((xq, yq, (z + z1) / 2), (24, 24, z1 - z), C.emit(COL['ink']), grp, 'tap line')
            z += 230
    px = C.to_px(grp, (XF + V('reader_x') / 2, LY.tap_y(t, CELLS, KTAP), GAP['elec'] + 130))
    text('tap %d' % (t + 1), px[0] - 10, px[1] + 62, SMALL, COL['ink'], True, 'CENTER', 'CENTER')

# put together, at half the size
K2 = K * 0.46
grp2 = model3d((1930.0, -236.0, -1500.0), K2, {'elec': 0.0, 'back': 330.0, 'S': 400.0, 'sheet': 520.0, 'top': 580.0, 'clock': 730.0}, 'unit_together')
text('put together', 1930, 350, SMALL, COL['ink'], True, 'CENTER', 'CENTER')
text('whole unit %.1f \u00d7 %s, as to be built' % (V('unit_x_um'), um(V('unit_y_b_um'))), 2340, 402, SMALL, COL['mid'], False, 'RIGHT', 'CENTER')

# what each layer is (right side)
xr = 1740
XE, YE = LY.x_row(ROWS - 1, ROWS), LY.y_arm(2 * CELLS - 1, 2 * CELLS) + LY.W
blocks = [(474, 'clock', (LY.x_row(1, ROWS), LY.y_arm(2 * CELLS - 2, 2 * CELLS) + LY.W + 150), ['Clock lines', 'one for each column; its', 'burst has the input\u2019s sign']),
          (694, 'top', (LY.x_row(1, ROWS) + 200, YE - 40), ['Top layer', 'halves of the top gate; a pair', 'of read strips for each row,', 'cut after every %d cells' % KTAP]),
          (970, 'sheet', (LY.x_row(1, ROWS) + 200, YE - 40), ['Graphene sheets', 'two arms for each cell; side', 'contacts to ground']),
          (1190, 'S', (LY.x_row(1, ROWS) + 200, YE - 30), ['S gates above the back gate', 'inner S gate: amber (light)', 'high, teal (dark) low; two arms', 'hold one weight (chips: front row)']),
          (1466, 'elec', (LY.x_row(2, ROWS), YE), ['Electronics, not modelled', 'a latch for every arm, a', 'reader for every tap'])]
for yy, lv, (x, y), ls in blocks:
    text(ls[0], xr, yy, FS['body'], COL['ink'], True, 'LEFT', 'CENTER')
    for k, t in enumerate(ls[1:]):
        text(t, xr, yy + 60 + 56 * k, SMALL, COL['mid'], False, 'LEFT', 'CENTER')
    px = P(x, y, lv, 0.7)
    line([(xr - 16, yy), (xr - 40, yy), px], LW['thin'], COL['ink'], z=7.0)
    C.circle(px[0], px[1], 6, COL['ink'], z=7.1)
text('Heights in (a) are not to scale. Pale parts, clock lines, spaces and electronics: layout of the drawing.', 62, 1662, SMALL, COL['mid'], False, 'LEFT', 'CENTER')

# ================================================================== (b) one row from above, to scale
yb = 1712.0
C.panel_letter('b', 60, yb, 'One row of %d cells from above, to scale' % nl)
s = 0.0805                                                               # layout units per nm
x0 = 62.0
ROW = LY.rects(1, nl, [[l for c in EX['levels'] for l in c]], KTAP)
yleft = LY.y_arm(0, 2 * nl)
XB = lambda y: x0 + (y - yleft) * s
yr = yb + 236.0                                                          # middle of the row in the picture
YB = lambda x: yr + x * s
for q in ROW:
    if q['level'] != 'top':
        continue
    ob = rect(XB(q['y0']), YB(q['x0']), (q['y1'] - q['y0']) * s, (q['x1'] - q['x0']) * s, colour(q), z=0.8 if q['model'] else 0.6, name=q['name'])
    if q['model']:
        C.measured('(b) %s arm %s, across' % (q['name'], q['arm']), ob, q['y1'] - q['y0'], s, 'x')
        C.measured('(b) %s arm %s, along' % (q['name'], q['arm']), ob, q['x1'] - q['x0'], s, 'y')
n4 = V('row_um_%d' % KTAP)
for t in range(nl // KTAP):
    a0, a1 = LY.y_arm(2 * KTAP * t, 2 * nl), LY.y_arm(2 * KTAP * (t + 1) - 1, 2 * nl) + LY.W
    assert abs((a1 - a0) / 1000.0 - n4) < 1e-6
    ym = yr - 96
    xm = XB(LY.tap_y(t, nl, KTAP))
    line([(XB(a0), ym + 40), (XB(a0), ym), (xm - 26, ym)], LW['thin'], COL['ink'], z=1.2)
    line([(xm + 26, ym), (XB(a1), ym), (XB(a1), ym + 40)], LW['thin'], COL['ink'], z=1.2)
    C.mixer_mark(xm, ym, 24, z=2.0)
    line([(xm, ym + 24), (xm, YB(-355))], LW['thin'], COL['ink'], z=2.0, check=False)
    text('tap %d: %d cells, %s' % (t + 1, KTAP, um(n4)), xm, ym - 50, SMALL, COL['ink'], False, 'CENTER', 'CENTER')
ya = YB(LY.half) + 46
xa1 = XB(yleft + 1000.0 * V('row_um_%d' % nl))
bars = [(V('quarter_wave_plain_um'), None, 'a quarter of the wave on this strip: ' + um(V('quarter_wave_plain_um'))),
        (V('quarter_wave_head_B1_um'), V('quarter_wave_head_B_um'), 'the same with a thick head on the strip: %.0f to %s' % (V('quarter_wave_head_B1_um'), um(V('quarter_wave_head_B_um'), 0))),
        (V('row_um_%d' % nl), None, 'the row: ' + um(V('row_um_%d' % nl)))]
for k, (a, b, lab) in enumerate(bars):
    y = ya + 60 * k
    ob = rect(x0, y - 7, a * 1000 * s, 14, COL['clock'] if k < 2 else COL['ink'], z=1.0, name='bar')
    C.measured('(b) bar: ' + lab, ob, a * 1000, s, 'x')
    line([(x0, y - 16), (x0, y + 16)], 4, COL['clock'] if k < 2 else COL['ink'], z=1.1)
    xe = x0 + a * 1000 * s
    line([(xe, y - 16), (xe, y + 16)], 4, COL['clock'] if k < 2 else COL['ink'], z=1.1)
    if b:
        dashed((xe, y), (x0 + b * 1000 * s, y), 10, COL['clock'], 22, 14, z=1.0)
        xe = x0 + b * 1000 * s
        line([(xe, y - 16), (xe, y + 16)], 4, COL['clock'], z=1.1)
    if k == 0:
        text(lab, xe + 24, y, SMALL, COL['clock'], False, 'LEFT', 'CENTER')
    else:                                                                # the label stands on the bar, on a white ground
        w, col = C.advance(lab, SMALL, k == 2) + 40, COL['clock'] if k == 1 else COL['ink']
        xm = x0 + (a * 1000 * s) / 2
        rect(xm - w / 2, y - 26, w, 52, COL['white'], z=1.2)
        C.cover(xm - w / 2, y - 30, xm + w / 2, y + 30)
        text(lab, xm, y, SMALL, col, k == 2, 'CENTER', 'CENTER')
scale_bar(1800, ya, 5000, s, '5 \u00b5m', h=12)
heads = [V(k) for k in ('error_head_16', 'error_head_B_16', 'error_head_B1_16')]
C.multiline(['Read at one place, a row of %d is wrong by %.1f steps (rms) without any noise, by %.1f to %.1f with a thick head; %d cells at a tap: %.2f.' % (nl, V('error_plain_16'), min(heads), max(heads), KTAP, V('error_plain_4')),
             'Field calculation, one program; in the two codes a strip is a point. The strip is cut between two taps (design).'], 60, ya + 158, SMALL, COL['mid'], False, 'LEFT', 1.16)

# ================================================================== (c) one read as an example
yc = 2322.0
C.panel_letter('c', 60, yc, 'One read as an example: one slot of this row (first code, 0.40 ps, thermal noise)')
CW, GW = 120.0, 24.0
xc = lambda c: 330 + (c + 0.5) * CW + (c // KTAP) * GW
y1, y2, y3 = yc + 124, yc + 190, yc + 256
for y, t, col in ((y1, 'weight', COL['ink']), (y2, 'input', COL['clock']), (y3, 'product', COL['ink'])):
    text(t, 60, y, SMALL, col, True, 'LEFT', 'CENTER')
for c in range(nl):
    C.trit_chip(xc(c), y1, EX['trits'][c], 92, 54)
    C.sign_mark(xc(c), y2, EX['signs'][c], 25, z=1.4)
    C.trit_chip(xc(c), y3, EX['trits'][c] * EX['signs'][c], 92, 54)
y4 = y3 + 84
text('read', 60, y4, SMALL, COL['ink'], True, 'LEFT', 'CENTER')
text('count', 60, y4 + 62, SMALL, COL['ink'], True, 'LEFT', 'CENTER')
for t in range(4):
    a, b = xc(KTAP * t) - 52, xc(KTAP * t + KTAP - 1) + 52
    line([(a, y3 + 36), (a, y3 + 48), (b, y3 + 48), (b, y3 + 36)], LW['thin'], COL['ink'], z=1.2)
    q = EX['taps'][t]
    assert q['count'] == sum(EX['trits'][c] * EX['signs'][c] for c in range(4 * t, 4 * t + 4))
    text('tap %d: %s steps' % (t + 1, signed(q['v'])), (a + b) / 2, y4, SMALL, COL['ink'], False, 'CENTER', 'CENTER')
    text('%s' % (signed(q['count'], 0) if q['count'] else '0'), (a + b) / 2, y4 + 62, SMALL, COL['ink'], True, 'CENTER', 'CENTER')

# the read axis of tap 1
q1 = EX['taps'][0]
st = 130.0
xx = lambda v: 330 + (v + 4.5) * st
yp, yn, yx = y4 + 166, y4 + 232, y4 + 290
odd = q1['nonzero'] % 2
valid = [k for k in range(-4, 5) if abs(k) % 2 == odd and abs(k) <= q1['nonzero']]
dec_n = int(math.floor(q1['v'] + 0.5))
dec_p = q1['nonzero'] - 2 * int(math.floor((q1['nonzero'] - q1['v']) / 2 + 0.5))
assert dec_n == dec_p == q1['count']
C.S['q1'] = q1
text('parity rule', 60, yp, SMALL, COL['ink'], True, 'LEFT', 'CENTER')
text('nearest count', 60, yn, SMALL, COL['ink'], False, 'LEFT', 'CENTER')
for k in range(-4, 5):
    a, b = xx(k - 0.5), xx(k + 0.5)
    hit = k == dec_n
    rect(a + 2, yn - 27, b - a - 4, 54, '#F6D58E' if hit else COL['pale'], z=0.8)
    C.outline(a + 2, yn - 27, b - a - 4, 54, 2.0, COL['mid'], z=0.9)
    text(signed(k, 0) if k else '0', (a + b) / 2 - 32, yn, SMALL, COL['ink'] if hit else COL['mid'], hit, 'CENTER', 'CENTER')
for k in valid:
    a, b = xx(k - 1.0), xx(k + 1.0)
    hit = k == dec_p
    rect(a + 2, yp - 27, b - a - 4, 54, '#F6D58E' if hit else COL['pale'], z=0.8)
    C.outline(a + 2, yp - 27, b - a - 4, 54, 2.0, COL['mid'], z=0.9)
    text(signed(k, 0) if k else '0', (a + b) / 2 - 40, yp, SMALL, COL['ink'] if hit else COL['mid'], hit, 'CENTER', 'CENTER')
arrow((xx(-4.5), yx), (xx(4.5) + 40, yx), LW['line'], COL['ink'], head=24)
for k in range(-4, 5):
    line([(xx(k), yx - 12), (xx(k), yx + 12)], LW['thin'], COL['ink'], z=1.5)
line([(xx(q1['v']), yp - 44), (xx(q1['v']), yx)], LW['line'], COL['bad'], z=6.0, check=False)
C.circle(xx(q1['v']), yx, 12, COL['bad'], z=6.1)
text('the read of tap 1: %s steps' % signed(q1['v']), xx(q1['v']) + 20, yx + 42, SMALL, COL['bad'], True, 'CENTER', 'CENTER')
C.multiline(['Tap 1 has %d weights that are not zero,' % q1['nonzero'], 'and every input is +1 or \u22121, so its count', 'is %s: valid counts lie two steps apart,' % ('odd' if odd else 'even'), 'which gives twice the room for errors.', 'Logic adds the four counts: %s.' % signed(EX['count'], 0)],
            xx(4.5) + 100, yp - 40, SMALL, COL['ink'], False, 'LEFT', 1.14)
C.finish('F4')
