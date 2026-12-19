# F11 - Dual stacking against a single layer (first code, large batches).
# (a) the two cells in 3D with the shared cell (fc5_common.cell3d): lengths along the cell to scale with each other
#     (fc5_data.CELL_DUAL_NM, CELL_SINGLE_NM from cc_cells.json), thicknesses exaggerated and equal (schematic).
# (b) margin with thermal noise, (c) wrong SUMs after two followers with thermal noise, at 0.85 / 0.90 / 0.95 x each
#     cell's own onset (fc5_data.DUAL, SINGLE; all_tables.json, checked by check_data.py; manuscript Table 5).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc5_common as C
import fc5_data as D
from fc5_common import COL, FS, LW, text, line, rect, arrow

Wd, Hd = 2400, 2070
C.new_scene(Wd, Hd, samples3d=True)
C.light3d()
DCOL = COL['t1']            # dual: the blue of T1 (dark)
SCOL = '#EBA9A9'            # single layer: a light tint of the S-gate red (much lighter than the dual bars)

# ------------------------------------------------------------ (a) the two cells
C.panel_letter('a', 70, 40, 'The two cells, lengths to scale with each other (thicknesses not)')
Ld = 800.0
Ls = Ld * sum(D.CELL_SINGLE_NM) / sum(D.CELL_DUAL_NM)
cd = C.cell3d(560, 430, Ld, D.CELL_DUAL_NM, t1=True, depth=0.42 * Ld, kref=Ld, name='dual')
cs = C.cell3d(1700, 445, Ls, D.CELL_SINGLE_NM, t1=False, depth=0.42 * Ld, kref=Ld, name='single')
text('dual stacking: T1 present', cd['bbox'][0] + 40, cd['bbox'][1] - 20, FS['label'], COL['ink'], True, 'LEFT', 'BOTTOM')
text('single layer: T1 removed', cs['bbox'][0] + 40, cs['bbox'][1] - 20, FS['label'], COL['ink'], True, 'LEFT', 'BOTTOM')


def dims(c, nm, total):
    fb = c['front_bottom']
    off = 45
    for i in range(3):
        a, b = fb[i], fb[i + 1]
        a2, b2 = (a[0], a[1] + off), (b[0], b[1] + off)
        arrow((a2[0] + 3, a2[1]), (b2[0] - 3, b2[1]), LW['thin'], COL['ink'], head=16, both=True)
        mx, my = (a2[0] + b2[0]) / 2, (a2[1] + b2[1]) / 2
        text('%.3f' % nm[i], mx, my + (45 if i != 1 else 105), FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
    for p in fb:
        line([(p[0], p[1] + 8), (p[0], p[1] + off + 18)], LW['thin'], COL['mid'])
    text('one cell: %s nm (S, gap, S in nm)' % total, (fb[0][0] + fb[3][0]) / 2, max(p[1] for p in fb) + 175, FS['small'],
         COL['ink'], True, 'CENTER', 'CENTER')


dims(cd, D.CELL_DUAL_NM, '288.9')
dims(cs, D.CELL_SINGLE_NM, '343.7')

# ------------------------------------------------------------ charts (b) and (c)
yt = 920
C.panel_letter('b', 70, yt, 'Margin, thermal noise')
C.panel_letter('c', 1250, yt, 'Wrong SUMs after two followers')
ky = yt + 125
rect(700, ky - 22, 60, 44, DCOL, z=1)
text('dual (2/2/2)', 780, ky, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
rect(1150, ky - 22, 60, 44, SCOL, z=1)
line(C.rect_pts(1150, ky - 22, 60, 44), 2.0, COL['s'], z=1.1, closed=True)
text('single layer (T1 removed)', 1230, ky, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
gy0, gy1 = 1150, 1610
XO = [0.85, 0.90, 0.95]
bw = 80


def chart(x0, x1, vmin, vmax, ticks, key, fmt, ylab):
    def Y(v):
        return gy1 - (v - vmin) / (vmax - vmin) * (gy1 - gy0)
    for t in ticks:
        if t != 0:
            C.guide(x0, x1, Y(t))
        line([(x0 - 14, Y(t)), (x0, Y(t))], LW['thin'], COL['ink'])
        text('%d' % t, x0 - 26, Y(t), FS['small'], COL['ink'], False, 'RIGHT', 'CENTER')
    text(ylab, x0 - 120, (gy0 + gy1) / 2, FS['small'], COL['ink'], False, 'CENTER', 'CENTER', rot=90)
    gw = (x1 - x0) / 3.0
    for i, xo in enumerate(XO):
        xc = x0 + gw * (i + 0.5)
        for k, (rows, col) in enumerate(((D.DUAL, DCOL), (D.SINGLE, SCOL))):
            r = rows[i]
            v = r[1] if key == 'm' else r[2]
            xb = xc - bw - 4 if k == 0 else xc + 4
            ya, yb = sorted((Y(0), Y(v)))
            if yb - ya > 0.5:
                rect(xb, ya, bw, yb - ya, col, z=1.0)
                if k == 1:
                    line(C.rect_pts(xb, ya, bw, yb - ya), 2.0, COL['s'], z=1.1, closed=True)
            s = fmt(r, v)
            if v >= 0:
                text(s, xb + bw / 2, Y(v) - 35, FS['small'], COL['ink'], k == 0, 'CENTER', 'CENTER')
            else:
                text(s, xb + bw / 2, Y(v) + 38, FS['small'], COL['s'], True, 'CENTER', 'CENTER')
        line([(xc, gy1), (xc, gy1 + 14)], LW['thin'], COL['ink'])
        text('%.2f' % xo, xc, gy1 + 50, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
    text("\u00d7 each cell's own onset", (x0 + x1) / 2, gy1 + 115, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
    return Y


# (b) margin, % ; below zero = over the velocity ceiling, outside the model
bx0, bx1 = 330, 1130
Yb = chart(bx0, bx1, -7.0, 18.0, (0, 5, 10, 15), 'm', lambda r, v: ('\u2212%.1f' % -v) if v < 0 else '%.1f' % v, 'margin (%)')
rect(bx0, Yb(0), bx1 - bx0, Yb(-7.0) - Yb(0), '#E6E6E6', z=-0.5)
line([(bx0, Yb(0)), (bx1, Yb(0))], LW['line'], COL['s'], z=2.5)
text('velocity', bx1 + 15, Yb(0) - 30, FS['small'], COL['s'], True, 'LEFT', 'CENTER')
text('ceiling', bx1 + 15, Yb(0) + 30, FS['small'], COL['s'], True, 'LEFT', 'CENTER')
text('over the ceiling:', bx0 + 15, Yb(-2.0), FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('outside the model', bx0 + 15, Yb(-4.9), FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
C.axis_frame(bx0, gy0, bx1, Yb(-7.0))
# (c) wrong SUMs after two followers
cx0, cx1 = 1500, 2300
# round 3: a count from runs with a negative margin (over the ceiling, panel b) is marked with a dagger
Yc = chart(cx0, cx1, 0.0, 40.0, (0, 10, 20, 30, 40), 'c',
           lambda r, v: ('%d*' % v) if r[3] == 256 else (('%d\u2020' % v) if r[1] < 0 else '%d' % v), 'wrong SUMs')
C.axis_frame(cx0, gy0, cx1, gy1)
text('* of 256 slots (from the depth scan);', cx0, gy1 + 185, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('all other bars of 1024 slots', cx0, gy1 + 245, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('\u2020 from runs over the ceiling: outside the model', cx0, gy1 + 305, FS['small'], COL['s'], False, 'LEFT', 'CENTER')
text("first code \u00b7 large batches \u00b7 depth in units of each cell's own onset (dual 0.1481, single layer 0.1283) \u00b7 counts, not rates",
     Wd / 2, Hd - 55, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')
C.finish('F11')
