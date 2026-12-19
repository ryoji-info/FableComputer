# F8 - The half adder: 12 cells and 13 links on five levels, the NOT link marked, CARRY and SUM with their followers,
# and the truth table.  Source: ha_jobs.py lines 27-40 (HA_C = 12, HA_LV, HA_LK, NOTL = 7), line 51 (450 deg on the NOT
# link), stage15-ha-report.txt lines 24-29. Links are ideal one-way connections with a loss and a phase; their routing
# here is drawn only to be read and is schematic (the model has no layout).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc5_common as C
from fc5_common import COL, FS, LW, text, line, arrow, rect

Wd, Hd = 2400, 2090
C.new_scene(Wd, Hd)
C.panel_letter('a', 70, 50, 'The circuit: 12 cells, 13 links, 5 levels')
GW, GH = 250, 150
colx = [130, 590, 1050, 1510, 1970]


def cell(lev, y, lab, sub=None, fill=None):
    return C.cell_glyph(colx[lev], y, GW, GH, lab, sub, size=FS['label'], fill=fill)


# level labels
for k in range(5):
    text('level %d' % k, colx[k] + GW / 2, 175, FS['label'], COL['ink'], True, 'CENTER', 'CENTER')
arrow((colx[0], 235), (colx[4] + GW, 235), LW['thin'], COL['mid'], head=20)
text('each level opens its pump window 1/3 slot after the one before', (colx[0] + colx[4] + GW) / 2, 280, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')

yF, ya, yb, yT = 340, 560, 780, 1000
cF = cell(0, yF, 'F', 'const FALSE')
ca = cell(0, ya, 'a', 'input')
cb = cell(0, yb, 'b', 'input')
cT = cell(0, yT, 'T', 'const TRUE')
cAND = cell(1, 450, 'AND', 'CARRY gate')
cOR = cell(1, 890, 'OR')
cF2 = cell(1, 1150, 'F2', 'const FALSE')
cXOR = cell(2, 1000, 'XOR', 'SUM gate')
cC1 = cell(2, 450, 'C1', 'follower')
cC2 = cell(3, 450, 'C2', 'follower')
cS1 = cell(3, 1000, 'S1', 'follower')
cS2 = cell(4, 1000, 'S2', 'follower')


def port(c, k):            # k = -1, 0, +1: upper, middle, lower input of a gate
    return (c['x'], c['y'] + GH / 2 + k * 36)


def out(c):
    return c['out']


def link(src, dst_pt, xch, color=COL['ink'], width=LW['line'], start=None):
    s = start or out(src)
    pts = [s, (xch, s[1]), (xch, dst_pt[1]), dst_pt]
    C.arrow_path(pts, width, color, head=22)


def dot(p):
    C.circle(p[0], p[1], 10, COL['ink'], z=3)


# level 0 -> 1 (channel x 380 .. 590)
link(cF, port(cAND, -1), 470, COL['false'], LW['thick'])
link(ca, port(cAND, 0), 510)
link(cb, port(cAND, +1), 550)
# fan-out of a and b: second taps
link(ca, port(cOR, -1), 430, start=(out(ca)[0], out(ca)[1]))
link(cb, port(cOR, 0), 450, start=(out(cb)[0], out(cb)[1]))
link(cT, port(cOR, +1), 490, COL['true'], LW['thick'])
dot((430, out(ca)[1])); dot((450, out(cb)[1]))
# level 1 -> 2 (channel x 840 .. 1050)
yA = out(cAND)[1]
C.arrow_path([out(cAND), (cC1['x'], yA)], LW['line'], COL['ink'], head=22)
dot((890, yA))
C.arrow_path([(890, yA), (990, yA), (990, port(cXOR, -1)[1]), port(cXOR, -1)], LW['thick'] + 2, COL['ink'], head=26)
link(cOR, port(cXOR, 0), 930)
link(cF2, port(cXOR, +1), 960, COL['false'], LW['thick'])
# NOT label on the NOT link (vertical part at x = 990)
C.rect(1000, 700, 215, 120, COL['white'], z=2.5)
text('NOT link', 1010, 735, FS['label'], COL['ink'], True, 'LEFT', 'CENTER')
text('450°', 1010, 792, FS['label'], COL['ink'], True, 'LEFT', 'CENTER')
# followers
C.arrow_path([out(cC1), (cC2['x'], out(cC1)[1])], LW['line'], COL['ink'], head=22)
C.arrow_path([out(cXOR), (cS1['x'], out(cXOR)[1])], LW['line'], COL['ink'], head=22)
C.arrow_path([out(cS1), (cS2['x'], out(cS1)[1])], LW['line'], COL['ink'], head=22)
# outputs
C.arrow_path([out(cC2), (colx[4] + 60, out(cC2)[1])], LW['line'], COL['ink'], head=22)
text('CARRY', colx[4] + 80, out(cC2)[1], FS['body'], COL['ink'], True, 'LEFT', 'CENTER')
C.arrow_path([out(cS2), (colx[4] + GW + 50, out(cS2)[1]), (colx[4] + GW + 50, out(cS2)[1] + 150)], LW['line'], COL['ink'], head=22)
text('SUM', colx[4] + GW + 50, out(cS2)[1] + 195, FS['body'], COL['ink'], True, 'CENTER', 'CENTER')
# notes
text('All links 10 dB, 270° (delay 3/4 period), except the NOT link: 450°. A dot marks a fan-out (two taps on one drain).',
     1200, 1360, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
text('CARRY = MAJ(a, b, FALSE) = a AND b.   SUM = MAJ(OR, NOT AND, FALSE) = a XOR b, with OR = MAJ(a, b, TRUE).',
     1200, 1430, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')

# ------------------------------------------------------------ (b) truth table
yt0 = 1520
C.panel_letter('b', 70, yt0, 'Truth table')
cols = ['a', 'b', 'OR', 'AND', 'NOT AND', 'SUM', 'CARRY']
cw = 290
tx = 1200 - cw * len(cols) / 2
hy = yt0 + 120
for i, s in enumerate(cols):
    text(s, tx + cw * i + cw / 2, hy, FS['label'], COL['ink'], True, 'CENTER', 'CENTER')
line([(tx, hy + 40), (tx + cw * len(cols), hy + 40)], LW['thin'], COL['mid'])
for r, (a, b) in enumerate([(False, False), (False, True), (True, False), (True, True)]):
    vals = [a, b, a or b, a and b, not (a and b), a != b, a and b]
    yy = hy + 100 + r * 85
    for i, v in enumerate(vals):
        C.bit_chip(tx + cw * i + cw / 2, yy, v, w=180, h=62)
line([(tx + cw * 5 - 4, hy - 40), (tx + cw * 5 - 4, hy + 100 + 3 * 85 + 40)], LW['thin'], COL['mid'])
C.finish('F8')
