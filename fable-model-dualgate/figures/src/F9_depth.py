# F9 - Results against pump depth: the depth scan of the half adder (first code only).
# All numbers from fc5_data.SCAN (all_tables.json, jobs r11_scan_*; manuscript Table B5), checked by check_data.py.
# Chart drawn as flat Blender geometry in the style of F7. Series told apart by marker shape (lines) and lightness (bars).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc5_common as C
import fc5_data as D
from fc5_common import COL, FS, LW, text, line, rect

Wd, Hd = 2400, 2100
C.new_scene(Wd, Hd)
DARK = '#4D4D4D'
BLUE = COL['t1']
LIGHTBLUE = '#A9BCE0'
x0, x1 = 430, 2290
XA, XB = 0.78, 1.12                                   # padded depth axis


def X(xo):
    return x0 + (xo - XA) / (XB - XA) * (x1 - x0)


ya0, ya1, ymin, ymax = 220, 920, -3.0, 22.0          # panel (a): margin in %
yb0, yb1, cmax = 1120, 1570, 25.0                     # panel (b): wrong SUMs of 256


def YA(m):
    return ya1 - (m - ymin) / (ymax - ymin) * (ya1 - ya0)


def YB(c):
    return yb1 - c / cmax * (yb1 - yb0)


# working window (shaded) and headline depth (dashed), behind both panels
rect(X(D.WINDOW[0]), ya0 - 100, X(D.WINDOW[1]) - X(D.WINDOW[0]), yb1 - ya0 + 100, '#EEF1F6', z=-1)
text('working window: 0.90 to about 1.05 \u00d7 onset', X(0.975), ya0 - 55, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
for (yt, yb) in ((ya0, ya1), (yb0 - 40, yb1)):
    C.dashed((X(D.HEADLINE_XO), yt), (X(D.HEADLINE_XO), yb), LW['thin'] + 1, COL['ink'], 16, 10, z=0.5)

# ------------------------------------------------------------ (a) margin
C.panel_letter('a', 70, 40, 'Margin to the velocity ceiling')
rect(x0, YA(0), x1 - x0, YA(ymin) - YA(0), '#E6E6E6', z=-0.5)
text('over the ceiling: outside the model', x0 + 20, (YA(0) + YA(ymin)) / 2, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
for m in (5, 10, 15, 20):
    C.guide(x0, x1, YA(m))
for m in (0, 5, 10, 15, 20):
    line([(x0 - 14, YA(m)), (x0, YA(m))], LW['thin'], COL['ink'])
    text('%d' % m, x0 - 28, YA(m), FS['small'], COL['ink'], False, 'RIGHT', 'CENTER')
line([(x0, YA(0)), (x1, YA(0))], LW['line'], COL['s'], z=2.5)
text('velocity ceiling (margin 0)', x0 + 20, YA(0) - 32, FS['small'], COL['s'], True, 'LEFT', 'CENTER')
C.axis_frame(x0, ya0, x1, ya1)
text('margin (%)', 150, (ya0 + ya1) / 2, FS['label'], COL['ink'], False, 'CENTER', 'CENTER', rot=90)
for r in D.SCAN:
    line([(X(r[0]), ya1), (X(r[0]), ya1 + 14)], LW['thin'], COL['ink'])
p0 = [(X(r[0]), YA(r[2])) for r in D.SCAN]
pt = [(X(r[0]), YA(r[3])) for r in D.SCAN]
line(p0, LW['line'], DARK, z=2.8)
line(pt, LW['line'], BLUE, z=2.8)
for p in p0:
    C.marker(p[0], p[1], 'circle', DARK, 15, z=3.0, open_=True)
for p in pt:
    C.marker(p[0], p[1], 'square', BLUE, 15, z=3.0)
text('without noise (open circles)', X(0.86), YA(17.2) - 70, FS['small'], DARK, True, 'LEFT', 'CENTER')
text('with thermal noise (squares)', X(0.80) + 20, YA(14.6) + 45, FS['small'], BLUE, True, 'LEFT', 'CENTER')
for r in D.SCAN:
    if r[0] in (0.90, 0.95, 1.05, 1.10):
        text('%.1f' % r[3], X(r[0]) + 22, YA(r[3]) + 45, FS['small'], BLUE, False, 'LEFT', 'CENTER')

# ------------------------------------------------------------ (b) wrong SUMs
C.panel_letter('b', 70, 990, 'Wrong SUMs with thermal noise, of 256 slots per depth')
for c in (5, 10, 15, 20, 25):
    C.guide(x0, x1, YB(c))
for c in (0, 5, 10, 15, 20, 25):
    line([(x0 - 14, YB(c)), (x0, YB(c))], LW['thin'], COL['ink'])
    text('%d' % c, x0 - 28, YB(c), FS['small'], COL['ink'], False, 'RIGHT', 'CENTER')
text('wrong SUMs', 150, (yb0 + yb1) / 2, FS['label'], COL['ink'], False, 'CENTER', 'CENTER', rot=90)
bw = 46
for r in D.SCAN:
    xc = X(r[0])
    for k, (val, col) in enumerate(((r[5], LIGHTBLUE), (r[6], BLUE))):
        xb = xc - bw - 2 if k == 0 else xc + 2
        if val > 0:
            rect(xb, YB(val), bw, YB(0) - YB(val), col, z=1.0)
            line(C.rect_pts(xb, YB(val), bw, YB(0) - YB(val)), 2.0, BLUE, z=1.1, closed=True)
        text('%d' % val, xb + bw / 2, YB(val) - 32, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
C.axis_frame(x0, yb0, x1, yb1)
kx, ky = X(0.99), yb0 + 40                           # key in the empty right part of the panel
rect(kx, ky - 22, 60, 44, LIGHTBLUE, z=1)
line(C.rect_pts(kx, ky - 22, 60, 44), 2.0, BLUE, z=1.1, closed=True)
text('after one follower', kx + 80, ky, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
rect(kx, ky + 50, 60, 44, BLUE, z=1)
text('after two followers', kx + 80, ky + 72, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('headline depth', X(D.HEADLINE_XO) - 20, yb0 + 20, FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
text('0.95 \u00d7 onset = 0.1407', X(D.HEADLINE_XO) - 20, yb0 + 80, FS['small'], COL['ink'], False, 'RIGHT', 'CENTER')

# ------------------------------------------------------------ the shared depth axis, two rows
ty1, ty2 = yb1 + 50, yb1 + 115
for r in D.SCAN:
    line([(X(r[0]), yb1), (X(r[0]), yb1 + 14)], LW['thin'], COL['ink'])
    lab = ('%.2f' % r[0]) if round(r[0] * 1000) % 50 == 0 else ('%.3f' % r[0])
    text(lab, X(r[0]), ty1, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
    if round(r[0] * 1000) % 50 == 0:
        text('%.4f' % r[1], X(r[0]), ty2, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')
text('\u00d7 onset', x0 - 70, ty1, FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
text('depth', x0 - 70, ty2, FS['small'], COL['mid'], True, 'RIGHT', 'CENTER')
text("pump depth: multiple of the first code's onset 0.1481 (upper row) and absolute depth (lower row)", Wd / 2,
     yb1 + 195, FS['label'], COL['ink'], False, 'CENTER', 'CENTER')
text('No CARRY was wrong at any depth. Without noise no output was wrong at any depth.', Wd / 2, yb1 + 285,
     FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
text('At the SUM gate itself: 2 of 256 wrong at 0.80, none at the other depths.', Wd / 2, yb1 + 345,
     FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
text('first code only \u00b7 256 slots per depth with thermal noise \u00b7 one 8-slot input pattern repeated \u00b7 counts, not rates',
     Wd / 2, yb1 + 435, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')
C.finish('F9')
