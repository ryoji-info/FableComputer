# F2 - The gate lattice (the author's layout): top-gate segments in a lattice on a graphene sheet, with two S gates under each
# segment and a back gate below; two cells of it marked as the arms of the half adder.
# Sources: the author's concept (BRIEF3 Section 1: "a top gate placed on graphene in a lattice pattern"; "the S (sub?) gates from
# Part V will be placed under each top gate"); BRIEF3 Section 2 item 3 (one top-gate segment per cell, Part I Section 3.1);
# cell proportions S | gap | S = 136.056 | 85.290 | 136.056 nm (BRIEF3 4.3).
# LAYOUT ONLY, schematic: the spacing between cells, the width of the cells, the number of cells and the exploded heights are
# drawn freely; hBN layers are not drawn. The model is of single cells in one dimension and has no coupling between cells.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc6_common as C
from fc6_common import COL, FS, LW, text, line, arrow, rect

Wd, Hd = 2400, 1830
C.new_scene(Wd, Hd, samples3d=True)
C.light3d()
text('The gate lattice: the author\u2019s layout (schematic, not to scale)', 60, 44, FS['title'], COL['ink'], True, 'LEFT', 'TOP')

grp = C.empty('lattice')
grp.matrix_world = C.view_matrix(980, 1060, az=-24.0, el=30.0)
LS, LG = C.CELL_NM[0], C.CELL_NM[1]
L = 2 * LS + LG
k = 0.80                                       # drawing units per nm along the cell
NX, NY = 4, 3
CWID, PX, PY = 150.0, 90.0 * k + L * k, 240.0      # cell width (y), pitch along x, pitch along y
x00 = -(NX - 1) * PX / 2; y00 = -(NY - 1) * PY / 2
m = {'t1': C.pbr(COL['t1'], 0.35, 0.6), 's': C.pbr(COL['s'], 0.35, 0.5), 'bg': C.pbr(COL['bg'], 0.4, 0.6),
     'gr': C.pbr(COL['gr'], 0.35, 0.0), 'mark': C.pbr('#F2C14E', 0.4, 0.0)}
Z_BG, Z_S, Z_GR, Z_T = 0.0, 50.0, 560.0, 720.0
SW = (NX - 1) * PX + L * k + 260; SD = (NY - 1) * PY + CWID + 220
C.box((0, 0, Z_BG + 15), (SW, SD, 30), m['bg'], grp, 'backgate', bevel=2)
C.box((0, 0, Z_GR + 3), (SW, SD, 6), m['gr'], grp, 'graphene', bevel=1)
cells = {}
for i in range(NX):
    for j in range(NY):
        cx, cy = x00 + i * PX, y00 + j * PY
        x0 = cx - L * k / 2
        C.box((cx, cy, Z_T + 18), (L * k, CWID, 36), m['t1'], grp, 'top', bevel=2)
        C.box((x0 + LS * k / 2, cy, Z_S + 15), (LS * k, CWID, 30), m['s'], grp, 'Ssrc', bevel=2)
        C.box((x0 + (LS + LG) * k + LS * k / 2, cy, Z_S + 15), (LS * k, CWID, 30), m['s'], grp, 'Sdrn', bevel=2)
        cells[(i, j)] = (cx, cy)
# the two arms: a pale outline on the sheet under their top gates
arms = {'A': (1, 0), 'B': (2, 0)}
for nm, ij in arms.items():
    cx, cy = cells[ij]
    hx, hy = L * k / 2 + 14, CWID / 2 + 14
    pts = [(cx - hx, cy - hy, Z_GR + 7), (cx + hx, cy - hy, Z_GR + 7), (cx + hx, cy + hy, Z_GR + 7), (cx - hx, cy + hy, Z_GR + 7),
           (cx - hx, cy - hy, Z_GR + 7)]
    C.tube(pts, 4.0, m['mark'], grp, 'outline')
    # round B: thin dashed drop lines from the corners of the arm's top gate (its lower face) down to the corners of the outline,
    # so that the outline reads as the area under that top gate (3D tubes, so that the gates hide them where they should)
    for sx in (-1, 1):
        for sy in (-1, 1):
            xq, yq = cx + sx * L * k / 2, cy + sy * CWID / 2
            xo, yo = cx + sx * hx, cy + sy * hy
            zt, zb = Z_T, Z_GR + 7
            n_d = 22
            for q in range(n_d):
                f0, f1 = q / n_d, (q + 0.55) / n_d
                C.tube([(xq + (xo - xq) * f0, yq + (yo - yq) * f0, zt + (zb - zt) * f0),
                        (xq + (xo - xq) * f1, yq + (yo - yq) * f1, zt + (zb - zt) * f1)], 1.8, C.emit(COL['ink']), grp, 'drop')
# labels with leaders (picture plane)
lab_x = 1900
for nm, ij in arms.items():
    cx, cy = cells[ij]
    p = C.to_px(grp, (cx + L * k / 2 - 10, cy - CWID / 2 + 6, Z_T + 36))
    ly = p[1] - (190 if nm == 'A' else 110)
    C.leader((p[0] + 0, ly), p)
    rect(p[0] - 95, ly - 72, 190, 72, COL['white'], z=7.5, r=12)
    C.line(C.rect_pts(p[0] - 95, ly - 72, 190, 72, 12), LW['thin'], COL['ink'], z=7.6, closed=True)
    text('arm %s' % nm, p[0], ly - 36, FS['label'], COL['ink'], True, 'CENTER', 'CENTER', z=8.0)
# layer labels
cx, cy = cells[(NX - 1, NY - 1)]
for (z, s, sub) in ((Z_T + 18, 'top gates', 'one per cell; carry the clock'), (Z_GR + 3, 'graphene sheet', None),
                    (Z_S + 15, 'S gates', 'two under each top gate'), (Z_BG + 15, 'back gate', None)):
    p = C.to_px(grp, (SW / 2 - 4, -SD / 2 + 30 if z != Z_T + 18 and z != Z_S + 15 else cells[(NX - 1, 0)][1] - CWID / 2 + 4, z))
    if z in (Z_T + 18, Z_S + 15):
        p = C.to_px(grp, (cells[(NX - 1, 0)][0] + L * k / 2, cells[(NX - 1, 0)][1] - CWID / 2 + 4, z))
    C.leader((lab_x - 20, p[1]), p)
    text(s, lab_x, p[1] - (20 if sub else 0), FS['label'], COL['ink'], True, 'LEFT', 'CENTER')
    if sub:
        text(sub, lab_x, p[1] + 38, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
# drift direction along the cells (in the picture plane, along the front edge of the sheet)
p0 = C.to_px(grp, (x00 - L * k / 2, -SD / 2, Z_BG)); p1 = C.to_px(grp, (x00 + 1.2 * PX, -SD / 2, Z_BG))
d = (p1[0] - p0[0], p1[1] - p0[1])
a0 = (p0[0] + 0.05 * d[0], p0[1] + 0.05 * d[1] + 90); a1 = (p0[0] + 0.95 * d[0], p0[1] + 0.95 * d[1] + 90)
arrow(a0, a1, LW['thick'], COL['drift'], head=30, z=6)
text('drift current, from the source end to the drain end of each cell', max(90, a0[0] - 10), a1[1] + 70, FS['small'], COL['drift'], True, 'LEFT', 'CENTER')
# notes
C.multiline(['Layout only: the model is of single cells in one dimension. It has no coupling between',
             'neighbouring cells, and no wiring between the two arms is designed. Spacing, cell width and',
             'heights are drawn freely; hBN layers are not drawn.',
             'Outlined on the sheet: the areas under the two top gates used as the arms.'],
            90, Hd - 270, FS['small'], COL['ink'], False, 'LEFT', 1.3)
C.finish('F2')
