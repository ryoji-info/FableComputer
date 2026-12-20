# F1 - The cell of Part VI taken apart (stack 5/5/5): top gate, hBN 5 nm, graphene, hBN 5 nm, the two S gates with the fill
# between them, hBN 5 nm, back gate, substrate; and a section along one cell with the lengths to scale.
# Sources: BRIEF3 Section 4.3 (G1: S 136.056 | gap 85.290 | S 136.056 nm, 357.402 nm; top gate, S gates and back gate each 5 nm
# of hBN from the next layer), Section 4.1 (source end x = 0: density clamp; drain end x = L: current q = J), Section 4.6 and Q8
# (a voltage on an S gate shifts the rest density under it; the top-gate clock swings h_ref along the whole cell);
# gain/code/ha/g_engine.py lines 5-9 (same equations and ends in the code); gain/r2/runs/grid/gridC.json rows G09_*_nf
# (bit on the source-side gate: lv0 = [-0.2, 0], lv1 = [0.4, 0]; drain-side gate 0); mV by parallel plates, 0.2725 V per unit
# (BRIEF3 4.6); clock 0.060 = 16.4 mV (gain/r3/a4_heat_units.json). The trim of unequal arms (BRIEF5 R4) is on the
# source-side gate, so the drain-side gate has no role in the final design.
# Panel (a) is schematic (exploded, thicknesses exaggerated, lane width shortened). Panel (b): lengths to scale, thicknesses not.
# Metal thicknesses are not part of the cell model and are not given.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc6_common as C
from fc6_common import COL, FS, LW, text, rtext, line, arrow, wave, rect
from mathutils import Matrix

Wd, Hd = 2400, 2920
C.new_scene(Wd, Hd, samples3d=True)
C.light3d()

LS, LG = C.CELL_NM[0], C.CELL_NM[1]       # 136.056, 85.290 nm
LC = 2 * LS + LG                           # 357.402 nm
# ------------------------------------------------------------ (a) exploded 3D view
C.panel_letter('a', 60, 40, 'One cell, taken apart (schematic, not to scale)')
grp = C.empty('cell3d')
grp.matrix_world = C.view_matrix(780, 1205)
X = 1000.0
sx = X / LC
D = 430.0
GAP = 100.0
z = 0.0


def slab(x0, x1, z0, th, mat, name):
    return C.box(((x0 + x1) / 2 - X / 2, 0, z0 + th / 2), (x1 - x0, D, th), mat, grp, name, bevel=1.5)


m = {k: C.pbr(COL[k], 0.6) for k in ('sub', 'hbn', 'fill')}
m['t1'] = C.pbr(COL['t1'], 0.35, 0.6)
m['s'] = C.pbr(COL['s'], 0.35, 0.5)
m['bgm'] = C.pbr(COL['bg'], 0.4, 0.6)
m['gr'] = C.pbr(COL['gr'], 0.3, 0.0)
stack = [('sub', 70, m['sub']), ('bg', 40, m['bgm']), ('hbn_b', 30, m['hbn']), ('S', 40, None), ('hbn_s', 30, m['hbn']),
         ('gr', 7, m['gr']), ('hbn_t', 30, m['hbn']), ('t1', 50, m['t1'])]
zpos = {}
for nm, th, mt in stack:
    zpos[nm] = (z, th)
    if nm == 'S':
        slab(0, LS * sx, z, th, m['s'], 'S_src')
        slab(LS * sx, (LS + LG) * sx, z, th * 0.999, m['fill'], 'fill')
        slab((LS + LG) * sx, X, z, th, m['s'], 'S_drn')
    else:
        slab(0, X, z, th, mt, nm)
    z += th + GAP

lab = {
    't1':    ['top gate (one per cell)', 'carries the 1-THz clock'],
    'hbn_t': ['hBN, 5 nm'],
    'gr':    ['graphene', 'carries the wave and the drift current'],
    'hbn_s': ['hBN, 5 nm'],
    'S':     ['two S gates and the fill between them', 'source-side: the bit; drain-side: held at 0'],
    'hbn_b': ['hBN, 5 nm'],
    'bg':    ['back gate', 'reaches the sheet through the gap'],
    'sub':   ['substrate'],
}
order = ['t1', 'hbn_t', 'gr', 'hbn_s', 'S', 'hbn_b', 'bg', 'sub']
lx = 1480
for nm in order:
    z0, th = zpos[nm]
    px = C.to_px(grp, (X / 2 - 10, -D / 2 + 10, z0 + th / 2))
    lines = lab[nm]
    ty = px[1] - (len(lines) - 1) * 30
    for k, s in enumerate(lines):
        text(s, lx + 40, ty + k * 62, FS['label'] if k == 0 else FS['small'], COL['ink'] if k == 0 else COL['mid'],
             k == 0, 'LEFT', 'CENTER')
    C.leader((lx + 25, px[1]), px)
# the two ends and the drift on the graphene layer (picture plane)
zg = zpos['gr'][0] + 3.5
ps = C.to_px(grp, (-X / 2, -D / 2, zg)); pd = C.to_px(grp, (X / 2, -D / 2, zg))

# ------------------------------------------------------------ (b) section along the cell, lengths to scale
yb0 = 1420
C.panel_letter('b', 60, yb0, 'Section along the cell: lengths to scale, thicknesses not')
x0 = 330
pxnm = 4.8                                  # px per nm (horizontal)
xa, xb, xc, xd = x0, x0 + LS * pxnm, x0 + (LS + LG) * pxnm, x0 + LC * pxnm
yy = yb0 + 470
hh = {'t1': 96, 'hbn': 52, 'gr': 12, 's': 92, 'bg': 70, 'sub': 56}
t1y = yy
rect(xa, t1y, xd - xa, hh['t1'], COL['t1'], z=0.5)
text('top gate', (xa + xd) / 2, t1y + hh['t1'] / 2, FS['label'], COL['white'], True, 'CENTER', 'CENTER')
y1 = t1y + hh['t1']; rect(xa, y1, xd - xa, hh['hbn'], COL['hbn'], z=0.5)
y2 = y1 + hh['hbn']; rect(xa, y2, xd - xa, hh['gr'], COL['gr'], z=0.5)
y3 = y2 + hh['gr']; rect(xa, y3, xd - xa, hh['hbn'], COL['hbn'], z=0.5)
y4 = y3 + hh['hbn']
rect(xa, y4, xb - xa, hh['s'], COL['s'], z=0.5)
rect(xb, y4, xc - xb, hh['s'], COL['fill'], z=0.5)
rect(xc, y4, xd - xc, hh['s'], COL['s'], z=0.5)
text('source-side S gate', (xa + xb) / 2, y4 + hh['s'] / 2, FS['small'], COL['white'], True, 'CENTER', 'CENTER')
text('drain-side S gate', (xc + xd) / 2, y4 + hh['s'] / 2, FS['small'], COL['white'], True, 'CENTER', 'CENTER')
text('fill', (xb + xc) / 2, y4 + hh['s'] / 2, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
y5 = y4 + hh['s']; rect(xa, y5, xd - xa, hh['hbn'], COL['hbn'], z=0.5)
y6 = y5 + hh['hbn']; rect(xa, y6, xd - xa, hh['bg'], COL['bg'], z=0.5)
text('back gate', (xa + xd) / 2, y6 + hh['bg'] / 2, FS['label'], COL['white'], True, 'CENTER', 'CENTER')
y7 = y6 + hh['bg']; rect(xa, y7, xd - xa, hh['sub'], COL['sub'], z=0.5)
text('substrate', (xa + xd) / 2, y7 + hh['sub'] / 2, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
y8 = y7 + hh['sub']
rx = xd + 30
for (yc, s) in ((y1 + hh['hbn'] / 2 - 12, 'hBN 5 nm'), (y3 + hh['hbn'] / 2 + 12, 'hBN 5 nm'), (y5 + hh['hbn'] / 2, 'hBN 5 nm')):
    line([(xd + 4, yc), (rx, yc)], LW['thin'], COL['ink'])
    text(s, rx + 12, yc, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
line([(xd + 4, y2 + 6), (rx - 6, y2 + 6)], LW['thin'], COL['ink'])
text('graphene', rx + 12, y2 + 6 - 1, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
# dimensions above the top gate
dy = yy - 70
for (a, b, s) in ((xa, xb, '136.1 nm'), (xb, xc, '85.3 nm'), (xc, xd, '136.1 nm')):
    arrow((a + 3, dy), (b - 3, dy), LW['thin'], COL['ink'], head=18, both=True)
    text(s, (a + b) / 2, dy - 38, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
for xx in (xa, xb, xc, xd):
    line([(xx, dy - 20), (xx, yy - 6)], LW['thin'], COL['mid'])
dy2 = dy - 120
arrow((xa + 3, dy2), (xd - 3, dy2), LW['thin'], COL['ink'], head=18, both=True)
text('one cell: 357.4 nm (carrier 1 THz)', (xa + xd) / 2, dy2 - 38, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
# the clock on the top gate (above the dimension lines, at the left)
wave(xa - 10, dy2 - 150, 300, 30, 3.0, +1, COL['clock'], LW['line'], env=lambda u: C.win_env(u, 0, 1, 0.2))
text('clock 1 THz on the top gate:', xa + 320, dy2 - 150 - 24, FS['small'], COL['clock'], True, 'LEFT', 'CENTER')
text('0.060 of the rest density (16.4 mV), the same at every point of the cell', xa + 320, dy2 - 150 + 34, FS['small'],
     COL['clock'], False, 'LEFT', 'CENTER')
# ends and drift (below the stack)
text('source end', xa, y8 + 45, FS['label'], COL['ink'], True, 'LEFT', 'CENTER')
text('density held (clamp)', xa, y8 + 105, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
text('drain end', xd, y8 + 45, FS['label'], COL['ink'], True, 'RIGHT', 'CENTER')
text('current held at the drift; output', xd, y8 + 105, FS['small'], COL['mid'], False, 'RIGHT', 'CENTER')
C.drift_arrow((xa + 640, y8 + 75), (xd - 640, y8 + 75), label=None)
text('drift current', (xa + xd) / 2, y8 + 135, FS['small'], COL['drift'], True, 'CENTER', 'CENTER')
# what the S gates and the back gate carry
ly = y8 + 240
C.bit_chip(xa + 60, ly, False, w=96, h=56, word='0'); C.bit_chip(xa + 170, ly, True, w=96, h=56, word='1')
text('bit on the source-side S gate: 0 = \u22120.20, 1 = +0.40 of the rest density under it (\u221254.5 / +109.0 mV)',
     xa + 240, ly, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('drain-side S gate: held at 0 (no role in the final design).  Back gate: fixed.',
     xa, ly + 80, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('Voltages by the parallel-plate rule on 5 nm of hBN. Metal thicknesses are not part of the model.',
     xa, ly + 150, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
C.finish('F1')
