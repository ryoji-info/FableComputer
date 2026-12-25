# D2 - The half adder of two arms A85S: (a) taken apart level by level in three dimensions, (b) put together, from above, to scale,
# (c) the truth table and where the two thresholds lie on the read (schematic).
# Both (a) and (b) are built from one list of rectangles, fc7_layout.py (lengths from fc7_data.py, there with their sources).
# Full colour: parts that the model has, with the model's lengths along the arm and the model's width.  Pale: layout of the drawing, in
# no model: the space between the arms, leads, pads, contact fingers, ground line.  Heights in (a) are not to scale.
# The finished scene is measured again (work\D2_scale.json).
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc7_common as C
from fc7_common import COL, FS, LW, text, stext, line, arrow, rect, tint, dashed_path, dashed, scale_bar, dim_h, S_IN, S_OUTL, S_OUTR
from fc7_data import V
import fc7_layout as LY
from mathutils import Matrix

Wd, Hd = 2400, 2880
C.new_scene(Wd, Hd, samples3d=True)
C.sun((-0.35, 0.75, 1.0), 2.6, 15)
RECTS = LY.rects()
NAME = {'top': 'top', 'sheet': 'sheet', 'S': 'S', 'back': 'back'}


def colour(q):
    return COL[q['kind']] if q['model'] else tint(COL[q['kind']], 0.60)


# ================================================================== (a) taken apart
C.panel_letter('a', 60, 36, 'The half adder of two arms, taken apart')
AZ, EL, K, GAP = -54.0, 29.0, 0.56, 760.0
base = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))                       # model x -> X, y -> into the picture, z -> up
R3 = Matrix.Rotation(math.radians(EL), 3, 'X') @ Matrix.Rotation(math.radians(AZ), 3, 'Y') @ base
grp = C.empty('half_adder')
grp.matrix_world = Matrix.Translation((830.0, -975.0, -3000.0)) @ R3.to_4x4() @ Matrix.Scale(K, 4)
TH = {'back': 26.0, 'S': 26.0, 'sheet': 8.0, 'top': 34.0}               # drawn thickness of each level (free)
Z0 = {lv: (i - 1.5) * GAP for i, lv in enumerate(('back', 'S', 'sheet', 'top'))}
for q in RECTS:
    th = 22.0 if q['kind'] == 'cont' else TH[q['level']]
    m = C.pbr(colour(q), 0.45, 0.0 if q['kind'] == 'gr' else 0.3)
    ob = C.box(((q['x0'] + q['x1']) / 2, (q['y0'] + q['y1']) / 2, Z0[q['level']] + th / 2), (q['x1'] - q['x0'], q['y1'] - q['y0'], th), m, grp, q['name'])
    if q['model']:                                                      # measured in the model's own coordinates (nm)
        for ax, nm in (('x', q['x1'] - q['x0']), ('y', q['y1'] - q['y0'])):
            C.S['meas'].append(dict(name='(a) %s %s' % (q['name'], q['arm'] or ''), ob=ob, nm=nm, scale=1.0, axis=ax, world=False))
P = lambda x, y, lv, up=1.0: C.to_px(grp, (x, y, Z0[lv] + up * TH[lv]))
YA, YB = -(LY.Y0 + LY.Y1) / 2, (LY.Y0 + LY.Y1) / 2                       # middle lines of the two arms
# dashed lines that join the corners of the two sheets with the levels above and below (real lines in space, so that parts can hide them)
H = LY.half
for (x, y) in ((-H, -LY.Y1), (H, -LY.Y1), (H, LY.Y1)):
    for lo, hi in (('back', 'S'), ('S', 'sheet'), ('sheet', 'top')):
        z = Z0[lo] + TH[lo] + 8
        while z < Z0[hi] - 8:
            z1 = min(z + 30, Z0[hi] - 8)
            C.box((x, y, (z + z1) / 2), (5, 5, z1 - z), C.emit(COL['mid']), grp, 'dash')
            z += 54
# names on the parts
for nm, x in (('TL', -160), ('TR', 160)):
    for y in (YA, YB):
        px = P(x, y, 'top'); text(nm, px[0], px[1], 60, COL['white'], True, 'CENTER', 'CENTER')
for nm, y in (('arm A', YA), ('arm B', YB)):
    px = P(0, y + 130, 'sheet'); text(nm, px[0], px[1], 60, COL['white'], True, 'CENTER', 'CENTER')
    px = P(0, y + 110, 'S'); stext(S_IN, px[0], px[1], 60, COL['white'], True, 'CENTER', 'CENTER')


def tag(s_, x, y, lv, dx, dy, ax, size=FS['small'], bold=True, color=None):
    px = P(x, y, lv)
    stext(s_, px[0] + dx, px[1] + dy, size, color or COL['ink'], bold, ax, 'CENTER')


ye = LY.SP1
for nm, x, dx in ((S_OUTL, -390, 58), (S_IN, 150, 26), (S_OUTR, 390, 26)):
    tag(nm, x, ye, 'S', dx, -26, 'LEFT')
tag(S_OUTL, -480, -ye, 'S', 22, -68, 'LEFT'); tag(S_IN, 60, -ye, 'S', -16, 30, 'RIGHT'); tag(S_OUTR, 480, -ye, 'S', -84, 4, 'RIGHT')
tag('strip L', -600, LY.PAD0 + 20, 'top', -24, 0, 'RIGHT'); tag('strip R', 600, LY.PAD0 + 40, 'top', 24, 40, 'CENTER')
tag('to ground', LY.GX0, -640, 'sheet', 20, -52, 'RIGHT')

# what each level is (right side)
xr = 1640
blocks = [(330, 'top', (600, LY.PAD1 - 60), ['Top layer', 'top gate in two halves, TL and TR (clock),', 'and two read strips; one set for both arms']),
          (700, 'sheet', (H - 40, LY.Y1 - 15), ['Graphene sheets', 'one for each arm; side contacts at the', 'middle of both side edges']),
          (1130, 'S', (480, LY.SP1 - 60), ['S gates', '%s, %s, %s under each sheet; bit a' % (S_OUTL, S_IN, S_OUTR), 'sets those of arm A, bit b those of arm B']),
          (1500, 'back', (H + 45, LY.Y1 - 40), ['Back gate', 'one plate, at a fixed voltage'])]
for yy, lv, (x, y), ls in blocks:
    text(ls[0], xr, yy, FS['body'], COL['ink'], True, 'LEFT', 'CENTER')
    for k, t in enumerate(ls[1:]):
        stext(t, xr, yy + 62 + 58 * k, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
    px = P(x, y, lv, 0.6)
    line([(xr - 16, yy), (px[0] + 60, yy), px] if px[0] + 60 < xr - 30 else [(xr - 16, yy), px], LW['thin'], COL['ink'], z=3.0)
    C.circle(px[0], px[1], 6, COL['ink'], z=3.1)
# legend
for k, (tt, model) in enumerate((('in the model, to scale (contacts: length only)', True), ('layout of the drawing, not modelled', False))):
    yy = 72 + 66 * k
    for i, kd in enumerate(('t1', 'strip', 's', 'cont')):
        rect(1420 + i * 44, yy - 18, 40, 36, COL[kd] if model else tint(COL[kd], 0.60), z=1.0)
    text(tt, 1420 + 4 * 44 + 16, yy, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('Heights in (a) are not to scale: in the device 5 nm of hBN lie between neighbouring layers.', 62, 1790, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')

# ================================================================== (b) put together, from above, to scale
yb = 1880.0
C.panel_letter('b', 60, yb, 'Put together, from above (to scale)')
s = 0.5                                                    # layout units per nm
x0, y0 = 190.0, yb + 110.0
XB = lambda y: x0 + (y + LY.SP1) * s                       # y (across the arms) runs to the right
YBB = lambda x: y0 + (x - LY.GX0) * s                      # x (along the arms) runs down: the same view as (a), from above
zlev = {'back': 0.2, 'S': 0.4, 'sheet': 0.6, 'top': 0.8}
for q in RECTS:
    ob = rect(XB(q['y0']), YBB(q['x0']), (q['y1'] - q['y0']) * s, (q['x1'] - q['x0']) * s, colour(q), z=zlev[q['level']] + (0.02 if q['model'] else 0.0), name=q['name'])
    if q['model']:
        C.measured('(b) %s %s, across' % (q['name'], q['arm'] or ''), ob, q['y1'] - q['y0'], s, 'x')
        C.measured('(b) %s %s, along' % (q['name'], q['arm'] or ''), ob, q['x1'] - q['x0'], s, 'y')
# hidden edges: sheets (white), S gates (light red), side contacts (light brass)
for sg in (-1, 1):
    ya, yb_ = sorted((sg * LY.Y0, sg * LY.Y1))
    pts = [(XB(ya), YBB(-H)), (XB(yb_), YBB(-H)), (XB(yb_), YBB(H)), (XB(ya), YBB(H)), (XB(ya), YBB(-H))]
    dashed_path(pts, 2.5, COL['white'], 13, 9, z=1.2)
    for xx in (-LY.so0, LY.in0, LY.in1, LY.so0):
        dashed_path([(XB(ya), YBB(xx)), (XB(yb_), YBB(xx))], 2.5, '#FF9C9C', 13, 9, z=1.1)
    for yy in ((sg * LY.Y1, sg * (LY.Y1 + LY.TOE)), (sg * (LY.Y0 - LY.TOE), sg * LY.Y0)):
        a_, b_ = sorted(yy)
        dashed_path([(XB(a_), YBB(LY.co0)), (XB(b_), YBB(LY.co0)), (XB(b_), YBB(LY.co1)), (XB(a_), YBB(LY.co1)), (XB(a_), YBB(LY.co0))], 3, '#7A5A10', 9, 6, z=1.3)
for nm, x in (('TL', -160), ('TR', 160)):
    for y in (YA, YB):
        text(nm, XB(y), YBB(x), FS['small'], COL['white'], True, 'CENTER', 'CENTER')
for nm, x in ((S_OUTL, -390), (S_IN, 150), (S_OUTR, 390)):
    stext(nm, XB(-LY.SP1) - 14, YBB(x), FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
    stext(nm, XB(LY.SP1) + 14, YBB(x), FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
for x, sgn in ((-160, '\u2212'), (160, '+')):
    C.clock_mark(XB(LY.PAD1 - 60), YBB(x), 26)
    text(sgn, XB(LY.PAD1 - 60) - 44, YBB(x), FS['small'], COL['clock'], True, 'CENTER', 'CENTER')
for x, nm in ((-600, 'strip L'), (560, 'strip R')):
    text(nm, XB(LY.PAD1) + 14, YBB(x) + (22 if x < 0 else 0), FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
text('clock,', XB(LY.PAD1) + 14, YBB(-150) + 4, FS['small'], COL['clock'], True, 'LEFT', 'CENTER')
text('1 THz', XB(LY.PAD1) + 14, YBB(-150) + 60, FS['small'], COL['clock'], True, 'LEFT', 'CENTER')
text('to ground', XB(0), YBB((LY.GX0 + LY.GX1) / 2), FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
yd = YBB(H) + 76
for (ya, yb_), nm, col in (((-LY.Y1, -LY.Y0), 'arm A, %g nm' % V('width'), COL['ink']), ((-LY.Y0, LY.Y0), '%g' % V('between_arms'), COL['mid']), ((LY.Y0, LY.Y1), 'arm B, %g nm' % V('width'), COL['ink'])):
    dim_h(XB(ya), XB(yb_), yd, nm, ya=YBB(H + 45) + 4, above=False, color=col)
scale_bar(62, yd + 26, 200, s, '200 nm in (b)')
C.multiline(['Dashed in (b): hidden edges of the sheets (white), of the S gates (red) and', 'of the side contacts (brown).'], 60, yd + 90, FS['small'], COL['mid'], False, 'LEFT', 1.16)

# ================================================================== (c) the read (schematic)
xc = 1642.0                                                 # (24 px further right since 25 December 2026: room for the names of arm B's S gates in (b))
C.panel_letter('c', xc, yb, 'What one read gives')
cols = [(xc + 50, 'a'), (xc + 142, 'b'), (xc + 252, 'ones'), (xc + 366, 'OR'), (xc + 506, 'CARRY'), (xc + 660, 'SUM')]
hy = yb + 130
for x, t in cols:
    text(t, x, hy, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
line([(xc, hy + 36), (xc + 720, hy + 36)], LW['thin'], COL['mid'])
for i, (a, b) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))):
    y = hy + 78 + i * 64
    for x, v in ((cols[0][0], a), (cols[1][0], b), (cols[3][0], a | b), (cols[4][0], a & b), (cols[5][0], a ^ b)):
        C.bit_chip(x, y, v, w=76, h=48)
    text('%d' % (a + b), cols[2][0], y, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
ya = hy + 78 + 4 * 64 + 146                                 # the read axis: three levels, two thresholds half way between them
xl = [xc + 110, xc + 350, xc + 590]
arrow((xc, ya), (xc + 720, ya), LW['line'], COL['ink'], head=24)
for k, x in enumerate(xl):
    C.circle(x, ya, 15, COL['ink'], z=3.0)
    text(('0 ones', '1 one', '2 ones')[k], x, ya + 52, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
for k, nm in enumerate(('OR', 'CARRY')):
    x = (xl[k] + xl[k + 1]) / 2
    dashed((x, ya - 72), (x, ya + 26), 4.5, COL['ink'], 14, 9, z=2.5)
    text(nm, x, ya - 98, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
C.multiline(['Schematic. The read is the difference of the', 'two strips, taken against the clock. Two', 'thresholds (dashed) give OR and CARRY;', 'SUM is OR without CARRY.'],
            xc, ya + 100, FS['small'], COL['mid'], False, 'LEFT', 1.16)
C.finish('D2')
