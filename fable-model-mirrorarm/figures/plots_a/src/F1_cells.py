# F1 - The cells of the series side by side: sections along the cell of Part I, Part V, Part VI and the arm of Part VII, all on one
# length scale. The source ends of the three earlier cells and the middle of Part VII's arm stand on one line, because the arm is such a
# cell and its mirror image: where the earlier cells had an ideal source end, the arm has its own middle, with metal contacts at the side.
# Data: fc7_data.json, block F1 (lengths and hBN thicknesses with their sources). Lengths along the cells are to scale; the hBN layers
# have a scale of their own (enlarged), the metals have none; the waves are sketches (a quarter of a wave, or two of them).
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc7_common as C
from fc7_common import COL, FS, LW, text, line, arrow, rect

D = C.load_data()['F1']
Wd, Hd = 2400, 2420
C.new_scene(Wd, Hd)
MIN = '\u2212'
PX, VP = 1.42, 6.0                              # px per nm along the cells; px per nm of hBN (enlarged)
XS = 625                                        # source ends of (a), (b), (c); middle of (d)
RC, RV = 1500, 1716                             # right column: names, values
TOP, SHEET, SG, BACK = 54, 11, 50, 42           # drawn thickness of the metals and of the sheet (free)
DRIFT = '#3A3A3A'


def X(nm):
    return XS + nm * PX


def glyph(cx, cy, r, periods, col=COL['clock']):
    """white disc with a sine: one period for the 1-THz clock, two for a voltage at twice the carrier"""
    C.circle(cx, cy, r, COL['white'], z=1.2); C.ring(cx, cy, r, 4, col, z=1.4)
    line(C.wave_pts(cx - r * 0.66, cy, r * 1.32, r * 0.42, periods, +1), LW['thin'], col, z=1.5)


def wave(y, x0, x1, amp=42):
    """sketch of the wave: zero at the source line, largest at a closed or driven end"""
    line([(X(x0), y), (X(x1), y)], LW['thin'], COL['light'], z=0.4)
    n = 80
    line([(X(x0 + (x1 - x0) * k / n), y - amp * math.sin(math.pi / 2 * (x0 + (x1 - x0) * k / n) / max(abs(x0), abs(x1)))) for k in range(n + 1)], LW['line'], COL['ink'], z=1.5)


def section(y, x0, x1, hbn, top, sgates, name):
    """a section from x0 to x1 (nm from the source line); hbn: nm above the sheet, below it, below the S gates (None: not given); top, sgates: [(from, to, colour)].
    Returns the heights of the layers."""
    h1 = hbn[0] * VP; h2 = (hbn[1] if len(hbn) > 1 else 5.0) * VP; h3 = hbn[2] * VP if len(hbn) > 2 else 0.0
    ys = dict(top=y, h1=y + TOP, sheet=y + TOP + h1); ys['h2'] = ys['sheet'] + SHEET; ys['s'] = ys['h2'] + h2
    ys['h3'] = ys['s'] + (SG if sgates else 0); ys['back'] = ys['h3'] + h3; ys['end'] = ys['back'] + BACK
    w = (x1 - x0) * PX
    rect(X(x0), ys['h1'], w, ys['back'] - ys['h1'], COL['hbn'], z=0.1)
    rect(X(x0), ys['back'], w, BACK, COL['bg'], z=0.2)
    C.srect(X(x0), ys['sheet'], w, SHEET, COL['gr'], z=0.8, name=name + ' sheet', nmw=x1 - x0, scale=PX)
    for a, b, c in top:
        C.srect(X(a), y, (b - a) * PX, TOP, c, z=0.3, name=name + ' top level', nmw=b - a, scale=PX)
    for a, b, c in sgates:
        C.srect(X(a), ys['s'], (b - a) * PX, SG, c, z=0.3, name=name + ' S gate', nmw=b - a, scale=PX)
    text('back gate', X((x0 + x1) / 2), ys['back'] + BACK / 2, FS['small'], COL['white'], True, 'CENTER', 'CENTER')
    return ys


def wall(x, ys):
    """a closed end"""
    line([(X(x), ys['h1'] + 3), (X(x), ys['back'] - 3)], 8.0, COL['ink'], z=1.0)


def ideal_source(ys):
    """the ideal source end: not a thing, a rule of the model; drawn as a dashed frame at the end of the sheet"""
    yc = ys['sheet'] + SHEET / 2
    C.dashed_path([(XS - 4, yc - 24), (XS - 44, yc - 24), (XS - 44, yc + 24), (XS - 4, yc + 24)], LW['line'], COL['ink'], dash=12, gap=8, z=1.0)
    text('ideal source end:', XS - 66, yc - 28, FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
    text('density held', XS - 66, yc + 30, FS['small'], COL['ink'], False, 'RIGHT', 'CENTER')


def drift(ys, x1):
    y = ys['end'] + 34
    text('drift current', XS + 22, y, FS['small'], DRIFT, True, 'LEFT', 'CENTER')
    arrow((XS + 344, y), (X(x1), y), LW['thick'], DRIFT, head=28, z=2.0)


def words(y, rows):
    for k, (a, b) in enumerate(rows):
        if a:
            text(a, RC, y + 56 * k, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
        text(b, RV, y + 56 * k, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')


def stack(h):
    return ' / '.join('%g' % v for v in h) + ' nm'


# ------------------------------------------------------------------ (a) Part I
y0 = 40
p = D['part1']; L = p['length']
C.panel_letter('a', 60, y0, 'Part I: one gate and a drift current')
wave(y0 + 180, 0, L)
ya = section(y0 + 206, 0, L, p['hbn'], [(0, L, COL['t1'])], [], 'Part I')
text('top gate', X(L / 2), ya['top'] + TOP / 2, FS['small'], COL['white'], True, 'CENTER', 'CENTER')
ideal_source(ya); drift(ya, L)
words(y0 + 176, [('wave', 'fed by the drift current,'), ('', 'which amplifies a 1-THz pulse'), ('bit', 'size of the pulse'), ('length', '%.0f nm' % L), ('hBN', '%g nm under the top gate' % p['hbn'][0])])
# ------------------------------------------------------------------ (b) Part V
y0 = 595
p = D['part5']; l = p['lengths']; L = sum(l)
C.panel_letter('b', 60, y0, 'Part V: a pump at twice the carrier, no drift')
wave(y0 + 180, 0, L)
yb = section(y0 + 206, 0, L, p['hbn'], [(0, L, COL['t1'])], [(0, l[0], COL['s']), (l[0] + l[1], L, COL['s'])], 'Part V')
text('top gate', X(L / 2), yb['top'] + TOP / 2, FS['small'], COL['white'], True, 'CENTER', 'CENTER')
for xc, sg in ((l[0] / 2, '+'), (L - l[0] / 2, MIN)):
    glyph(X(xc) - 26, yb['s'] + SG / 2, 21, 2); text(sg, X(xc) + 26, yb['s'] + SG / 2, FS['title'], COL['white'], True, 'CENTER', 'CENTER')
ideal_source(yb); wall(L, yb)
words(y0 + 176, [('wave', 'fed by a 2-THz voltage on two'), ('', "S gates (Part V's pump)"), ('bit', 'phase of the wave'), ('length', '%.1f nm, far end closed' % L), ('hBN', stack(p['hbn']))])
# ------------------------------------------------------------------ (c) Part VI
y0 = 1105
p = D['part6']; l = p['lengths']; L = sum(l)
C.panel_letter('c', 60, y0, 'Part VI: a 1-THz clock, a drift current, a bit on an S gate')
wave(y0 + 180, 0, L)
yc = section(y0 + 206, 0, L, p['hbn'], [(0, L, COL['t1'])], [(0, l[0], COL['s']), (l[0] + l[1], L, COL['s'])], 'Part VI')
glyph(X(L / 2) - 100, yc['top'] + TOP / 2, 23, 1); text('clock', X(L / 2) - 62, yc['top'] + TOP / 2, FS['small'], COL['white'], True, 'LEFT', 'CENTER')
text('bit', X(l[0] / 2), yc['s'] + SG / 2, FS['small'], COL['white'], True, 'CENTER', 'CENTER')
text('0 V', X(L - l[2] / 2), yc['s'] + SG / 2, FS['small'], COL['white'], True, 'CENTER', 'CENTER')
ideal_source(yc); drift(yc, L)
words(y0 + 176, [('wave', 'fed by the clock on the top gate'), ('', 'and by the drift current'), ('bit', 'level of one S gate'), ('length', '%.1f nm' % L), ('hBN', stack(p['hbn']))])
# ------------------------------------------------------------------ (d) Part VII
y0 = 1660
p = D['part7']; l = p['lengths']; one = l['inner_S'] + l['gap'] + l['outer_S']; b0, b1 = l['inner_S'], l['inner_S'] + l['gap']; xe = one - p['strip'] - p['slit']
C.panel_letter('d', 60, y0, 'Part VII: the mirrored arm with metal contacts, no drift and no pump')
wave(y0 + 148, -one, one)
yd = section(y0 + 206, -one, one, p['hbn'], [(-one, -one + p['strip'], COL['strip']), (-xe, -5.0, COL['t1']), (5.0, xe, COL['t1']), (one - p['strip'], one, COL['strip'])],
             [(-one, -b1, COL['s']), (-b0, b0, COL['s']), (b1, one, COL['s'])], 'Part VII')
for xc, sg in ((-xe / 2, MIN), (xe / 2, '+')):
    glyph(X(xc) - 98, yd['top'] + TOP / 2, 23, 1); text('clock ' + sg, X(xc) - 60, yd['top'] + TOP / 2, FS['small'], COL['white'], True, 'LEFT', 'CENTER')
for a, b in ((-one, -b1), (-b0, b0), (b1, one)):
    text('bit', X((a + b) / 2), yd['s'] + SG / 2, FS['small'], COL['white'], True, 'CENTER', 'CENTER')
yc_ = yd['sheet'] + SHEET / 2; lc = p['contact']
rect(X(-lc / 2), yc_ - 19, lc * PX, 38, COL['cont'], z=0.6); C.dashed_rect(X(-lc / 2), yc_ - 19, lc * PX, 38, 3.0, COL['ink'], dash=13, gap=8, z=0.7)
wall(-one, yd); wall(one, yd)
words(y0 + 176, [('wave', 'fed by the clock on two halves'), ('', 'of the top gate, in antiphase'), ('bit', 'levels of three S gates'), ('length', '%.0f nm, both ends closed' % (2 * one)), ('contact', '%.0f \u03a9\u00b7\u00b5m, at the two sides' % p['contact_ohm_um']), ('hBN', stack(p['hbn']))])

# ------------------------------------------------------------------ the common line: source ends and the middle of the arm
for q, y1, y2 in ((ya, 40, 595), (yb, 595, 1105), (yc, 1105, 1660), (yd, 1660, None)):
    C.dashed((XS, y1 + 100), (XS, q['top'] - 2), LW['thin'], COL['mid'], dash=14, gap=10, z=0.6)
    C.dashed((XS, q['end'] + 4), (XS, y2 - 14 if y2 else q['end'] + 50), LW['thin'], COL['mid'], dash=14, gap=10, z=0.6)
text('The middle of the arm stands on the line of the source ends.', XS, yd['end'] + 78, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')

# ------------------------------------------------------------------ key and scale
yk = yd['end'] + 172
C.scale_bar(80, yk, 100, PX, '100 nm (all four)')
kx = 700
for s, col, dx in (('top gate', COL['t1'], 278), ('read strip', COL['strip'], 304), ('S gate', COL['s'], 238), ('side contact', COL['cont'], 350), ('hBN', COL['hbn'], 192), ('graphene', COL['gr'], 0)):
    rect(kx, yk - 20, 44, 40, col, z=0.5); text(s, kx + 58, yk, FS['small'], COL['ink'], False, 'LEFT', 'CENTER'); kx += dx
text('Lengths along the cells to scale; hBN enlarged, metals without scale; the black curves are sketches of the wave.', 80, yk + 74, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
print('F1 rows end at', ya['end'], yb['end'], yc['end'], yd['end'], 'key at', yk, 'height', Hd)
C.finish('F1')
