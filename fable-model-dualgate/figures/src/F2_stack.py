# F2 - The cell of Part V taken apart: top gate T1, hBN, graphene, hBN, S gates, hBN, back gate, substrate (stack 2/2/2).
# Sources: cc_cells.json "2/2/2" (lengths 109.97 | 68.94 | 109.97 nm, cell 288.87 nm at 1 THz; t = d_s = d_b = 2 nm; pump edge 10 nm),
# stage15-ha-report.txt lines 222-230 (over S: C(t) + C(d_s); over the S gap: C(t) + C(d_s + d_b); T1 and S enter only through
# capacitance; the pump acts through the S gates), ha_engine.py lines 116-131 (P = +1 source end, -1 drain end; 2 w0),
# report 19.2 / 19.6 (T1 20 nm and S metal 10 nm thick: field-level assumptions), report 4.1 (S gates carry the density).
# Panel (a) is schematic (exploded, thicknesses exaggerated, lane width shortened). Panel (b): lengths to scale, thicknesses not.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc5_common as C
from fc5_common import COL, FS, LW, text, line, arrow, wave, rect
from mathutils import Matrix, Vector

Wd, Hd = 2400, 2650
C.new_scene(Wd, Hd, samples3d=True)
C.sun((-0.35, 0.75, 1.0), 2.6, 15)

LS, LG = 109.97, 68.94                     # nm, cc_cells.json 2/2/2 at 1 THz
LC = 2 * LS + LG                           # 288.88 nm
# ------------------------------------------------------------ (a) exploded 3D view
C.panel_letter('a', 70, 50, 'One cell, taken apart (schematic, not to scale)')
grp = C.empty('cell3d')
base = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))          # model x -> X, model z -> Y (up), model y -> -Z (depth)
az, el = math.radians(-28), math.radians(24)
R = Matrix.Rotation(el, 3, 'X') @ Matrix.Rotation(az, 3, 'Y') @ base
grp.matrix_world = Matrix.Translation((800, -1250, -2000)) @ R.to_4x4()

X = 1000.0                                  # model units along the cell
sx = X / LC
D = 430.0                                   # lane depth drawn (shortened)
GAP = 100.0                                  # explode gap
layers = []                                 # (name, z_bottom, thickness)
z = 0.0


def slab(x0, x1, z0, th, mat, name):
    return C.box(((x0 + x1) / 2 - X / 2, 0, z0 + th / 2), (x1 - x0, D, th), mat, grp, name, bevel=1.5)


m = {k: C.pbr(COL[k], 0.6) for k in ('sub', 'bg', 'hbn', 'fill')}
m['t1'] = C.pbr(COL['t1'], 0.35, 0.6)
m['s'] = C.pbr(COL['s'], 0.35, 0.5)
m['bgm'] = C.pbr(COL['bg'], 0.4, 0.6)
m['gr'] = C.pbr(COL['gr'], 0.3, 0.0)
stack = [('sub', 70, m['sub']), ('bg', 40, m['bgm']), ('hbn_b', 20, m['hbn']), ('S', 40, None), ('hbn_s', 20, m['hbn']),
         ('gr', 7, m['gr']), ('hbn_t', 20, m['hbn']), ('t1', 50, m['t1'])]
zpos = {}
for i, (nm, th, mt) in enumerate(stack):
    zpos[nm] = (z, th)
    if nm == 'S':
        slab(0, LS * sx, z, th, m['s'], 'S_src')
        slab(LS * sx, (LS + LG) * sx, z, th * 0.999, m['fill'], 'fill')
        slab((LS + LG) * sx, X, z, th, m['s'], 'S_drn')
    else:
        slab(0, X, z, th, mt, nm)
    z += th + GAP

# leaders from the label column to the right front edge of each layer
lab = {
    't1':    ['top gate T1', 'adds capacitance: slows the wave'],
    'hbn_t': ['hBN, t = 2 nm'],
    'gr':    ['graphene: carries the wave'],
    'hbn_s': ['hBN, d_s = 2 nm'],
    'S':     ['S gates: set the density over the two ends', 'and carry the 2 THz pump (ends in antiphase)'],
    'hbn_b': ['hBN, d_b = 2 nm'],
    'bg':    ['back gate: reaches the sheet', 'through the S gap'],
    'sub':   ['substrate'],
}
order = ['t1', 'hbn_t', 'gr', 'hbn_s', 'S', 'hbn_b', 'bg', 'sub']
lx = 1560
for nm in order:
    z0, th = zpos[nm]
    px = C.to_px(grp, (X / 2 - 10, -D / 2 + 10, z0 + th / 2))
    lines = lab[nm]
    ty = px[1] - (len(lines) - 1) * 30
    for k, s in enumerate(lines):
        C.rtext(s, lx + 40, ty + k * 62, FS['label'] if k == 0 else FS['small'], COL['ink'] if k == 0 else COL['mid'],
                k == 0, 'LEFT', 'CENTER')        # rtext: 'd_s' is set with a real subscript
    C.leader((lx + 25, px[1]), px)
# ------------------------------------------------------------ (b) section along the cell, lengths to scale
yb0 = 1540
C.panel_letter('b', 70, yb0, 'Section along the cell: lengths to scale, thicknesses not')
x0 = 360
pxnm = 6.0                                  # px per nm (horizontal)
xa, xb, xc, xd = x0, x0 + LS * pxnm, x0 + (LS + LG) * pxnm, x0 + LC * pxnm
yy = yb0 + 310
hh = {'t1': 100, 'hbn': 46, 'gr': 12, 's': 92, 'bg': 70, 'sub': 60}
t1y = yy; rect(xa, t1y, xd - xa, hh['t1'], COL['t1'], z=0.5)
text('top gate T1 (20 nm, assumed)', (xa + xd) / 2, t1y + hh['t1'] / 2, FS['label'], COL['white'], True, 'CENTER', 'CENTER')
y1 = t1y + hh['t1']; rect(xa, y1, xd - xa, hh['hbn'], COL['hbn'], z=0.5)
y2 = y1 + hh['hbn']; rect(xa, y2, xd - xa, hh['gr'], COL['gr'], z=0.5)
y3 = y2 + hh['gr']; rect(xa, y3, xd - xa, hh['hbn'], COL['hbn'], z=0.5)
y4 = y3 + hh['hbn']
rect(xa, y4, xb - xa, hh['s'], COL['s'], z=0.5)
rect(xb, y4, xc - xb, hh['s'], COL['fill'], z=0.5)
rect(xc, y4, xd - xc, hh['s'], COL['s'], z=0.5)
text('S gate (10 nm, assumed)', (xa + xb) / 2, y4 + hh['s'] / 2, FS['small'], COL['white'], True, 'CENTER', 'CENTER')
text('S gate', (xc + xd) / 2, y4 + hh['s'] / 2, FS['label'], COL['white'], True, 'CENTER', 'CENTER')
text('fill', (xb + xc) / 2, y4 + hh['s'] / 2, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
y5 = y4 + hh['s']; rect(xa, y5, xd - xa, hh['hbn'], COL['hbn'], z=0.5)
y6 = y5 + hh['hbn']; rect(xa, y6, xd - xa, hh['bg'], COL['bg'], z=0.5)
text('back gate', (xa + xd) / 2, y6 + hh['bg'] / 2, FS['label'], COL['white'], True, 'CENTER', 'CENTER')
y7 = y6 + hh['bg']; rect(xa, y7, xd - xa, hh['sub'], COL['sub'], z=0.5)
text('substrate', (xa + xd) / 2, y7 + hh['sub'] / 2, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
y8 = y7 + hh['sub']
# right-hand thickness labels
rx = xd + 30
for (yc, s) in ((y1 + hh['hbn'] / 2 - 14, 'hBN 2 nm'), (y2 + hh['gr'] / 2 + 6, ''), (y3 + hh['hbn'] / 2 + 14, 'hBN 2 nm'),
                (y5 + hh['hbn'] / 2, 'hBN 2 nm')):
    if s:
        line([(xd + 4, yc), (rx, yc)], LW['thin'], COL['ink'])
        text(s, rx + 12, yc, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
line([(xd + 4, y2 + 6), (rx - 6, y2 + 6)], LW['thin'], COL['ink'])
text('graphene', rx + 12, y2 + 6 - 1, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
# NOTE: the graphene label sits between the two hBN labels (spacing checked by the layout test)
# dimensions above T1
dy = yy - 70
for (a, b, s) in ((xa, xb, '109.97 nm'), (xb, xc, '68.94 nm'), (xc, xd, '109.97 nm')):
    arrow((a + 3, dy), (b - 3, dy), LW['thin'], COL['ink'], head=18, both=True)
    text(s, (a + b) / 2, dy - 38, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
for xx in (xa, xb, xc, xd):
    line([(xx, dy - 20), (xx, yy - 6)], LW['thin'], COL['mid'])
dy2 = dy - 120
arrow((xa + 3, dy2), (xd - 3, dy2), LW['thin'], COL['ink'], head=18, both=True)
text('one cell: 288.87 nm (1 THz)', (xa + xd) / 2, dy2 - 38, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
text('source end', xa, y8 + 45, FS['label'], COL['ink'], True, 'LEFT', 'CENTER')
text('drain end', xd, y8 + 45, FS['label'], COL['ink'], True, 'RIGHT', 'CENTER')
# pump marks under the S gates, antiphase
py = y8 + 160
for (xm, sg, s) in (((xa + xb) / 2, +1, 'pump 2 THz'), ((xc + xd) / 2, -1, 'pump 2 THz, antiphase')):
    wave(xm - 110, py, 220, 28, 2.0, sg, COL['pump'], LW['line'])
    text(s, xm, py + 75, FS['small'], COL['pump'], True, 'CENTER', 'CENTER')
C.finish('F2')
