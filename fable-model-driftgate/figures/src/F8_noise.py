# F8 - Counts and room against noise (final design): (a) the figure of merit F of SUM, CARRY and OR against the noise level,
# 1 to 4 times thermal, both codes, with the wrong counts; (b) the lowest right level in units of the margin; (c) the largest
# fluid speed against the velocity ceiling 0.429 and the admissibility line 0.386.
# Sources (through fc6_data.json 'f8', written by extract_data.py):
#   first code  gain/r3/post_r2.json, D1, keys n0.0038 ... n0.0152: n, wrong_S/C/O, F_S/C/O, lowest_right_S/C/O, umax
#               (= gain/r3/REPORT3.md, R2 table);
#   second code phase/r3/r3.json, items R2 design D1: slots, wrong_*, lowest_*, spread_*, umax (= phase/r3/REPORT3.md, R2 table);
#               F = margin / spread with the margins of phase/r3/runs/axes_r3.json D1 (this paper's arithmetic).
#   Cross-checked against the orchestrating session's own read, check/r3_myread.log (same values to the printed digits).
#   Velocity ceiling 0.429 (the Fermi velocity in the speed unit, BRIEF3 Section 4.2); admissibility line 0.386 (= 0.9 x 0.429,
#   the line the reports use: phase/r3/REPORT3.md R2). Part V's second rule, about 3 x the thermal size used here: external,
#   Part V Section 4.1 (the paper's Section 6.10 says what it means).
# Points of the six series are set apart sideways (by 0.09 of a noise step) so that none hides another; the lines only join them.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc6_common as C
from fc6_common import COL, FS, LW, text, line, rect

D = C.load_data()['f8']
F1, F2 = D['first'], D['second']
assert [r['mult'] for r in F1] == [1, 2, 3, 4] and [r['mult'] for r in F2] == [1, 2, 3, 4]
Wd, Hd = 2400, 2790
C.new_scene(Wd, Hd)
CEIL, ADM = 0.429, 0.386
X0, XW = 330, 1500
XR = (0.55, 4.45)
SHAPES = ('circle', 'square', 'triangle')
NAMES = ('SUM', 'CARRY', 'OR')
LETTER = ('S', 'C', 'O')
DX = 0.09
CODES = ((F1, COL['code1'], False, -1), (F2, COL['code2'], True, +1))


def xoff(code_sign, k):
    """sideways place of series k (0 SUM, 1 CARRY, 2 OR) of a code (-1 first, +1 second)."""
    return (k - 2.5) * DX if code_sign < 0 else (k + 0.5) * DX


def xticks(ch):
    for v in (1, 2, 3, 4):
        text('%d \u00d7' % v, ch.X(v), ch.y0 + ch.h + 22, FS['small'], COL['ink'], False, 'CENTER', 'TOP')
        line([(ch.X(v), ch.y0 + ch.h), (ch.X(v), ch.y0 + ch.h + 14)], LW['thin'], COL['ink'], z=2.0)


def plate(x, yc, s, size=FS['small'], bold=False):
    """white ground behind a label that a grid line would cross (above the grid, below curves and text)."""
    rect(x - 8, yc - size * 0.55, C.advance(s, size, bold) + 16, size * 1.1, COL['white'], z=0.6)


def rule3(ch, top=True):
    """vertical dashed line at 3 x thermal: Part V's second rule (external, open)."""
    C.dashed_path([(ch.X(3), ch.y0), (ch.X(3), ch.y0 + ch.h)], LW['line'], COL['mid'], dash=16, gap=12, z=1.0)
    y = ch.y0 + 34 if top else ch.y0 + ch.h - 92
    for i, s in enumerate(('Part V\u2019s second rule:', 'about 3 \u00d7 (open)')):
        plate(ch.X(3) + 16, y - 26 + FS['small'] * (0.42 + 1.25 * i), s)
    C.multiline(['Part V\u2019s second rule:', 'about 3 \u00d7 (open)'], ch.X(3) + 16, y - 26, FS['small'], COL['mid'])


def three(ch, key):
    for rows, col, op, sg in CODES:
        for k in range(3):
            xs = [r['mult'] + xoff(sg, k) for r in rows]
            ys = [r[key][k] for r in rows]
            ch.series(xs, ys, col, LW['line'], dash=op)
            for x, y in zip(xs, ys):
                C.marker(ch.X(x), ch.Y(y), SHAPES[k], col, r=14, z=3.2 + (0.4 if op else 0), open_=op)


def letters(ch, yv):
    """direct labels S, C, O above the cluster at 1 x thermal."""
    for rows, col, op, sg in CODES:
        for k in range(3):
            text(LETTER[k], ch.X(1 + xoff(sg, k)), ch.Y(yv), FS['small'], col, True, 'CENTER', 'CENTER')


# ------------------------------------------------------------------ (a) F with the counts
C.panel_letter('a', 60, 40, 'Figure of merit F of SUM, CARRY and OR (final design)')
cha = C.Chart(X0, 190, XW, 540, XR, (0, 16))
cha.frame([], [0, 4, 8, 12, 16], None, 'F = margin / spread', ylabel_dx=150)
xticks(cha)
rule3(cha)
three(cha, 'F')
letters(cha, 14.0)
y1 = cha.y0 + cha.h
text('Wrong SUM / CARRY / OR, of the counted slots (a count, not a rate):', X0, y1 + 108, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
for i, (rows, nm) in enumerate(((F1, 'first code'), (F2, 'second code'))):
    yy = y1 + 172 + i * 60
    text(nm, X0 - 30, yy, FS['small'], COL['code1'] if i == 0 else COL['code2'], True, 'RIGHT', 'CENTER')
    for r in rows:
        text('%d/%d/%d of %s' % (tuple(r['wrong']) + ('{:,}'.format(r['n']),)), cha.X(r['mult']), yy, FS['small'], COL['ink'],
             False, 'CENTER', 'CENTER')
# legend (right column)
lx, ly = 1890, 210
text('first code: filled,', lx, ly, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
text('solid lines', lx, ly + 56, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
for k in range(3):
    yy = ly + 130 + k * 62
    line([(lx, yy), (lx + 90, yy)], LW['line'], COL['code1'])
    C.marker(lx + 45, yy, SHAPES[k], COL['code1'], r=14, z=3.2)
    text('%s (%s)' % (NAMES[k], LETTER[k]), lx + 115, yy, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
ly2 = ly + 360
text('second code: open,', lx, ly2, FS['small'], COL['code2'], True, 'LEFT', 'CENTER')
text('dashed lines', lx, ly2 + 56, FS['small'], COL['code2'], True, 'LEFT', 'CENTER')
for k in range(3):
    yy = ly2 + 130 + k * 62
    C.dashed_path([(lx, yy), (lx + 90, yy)], LW['line'], COL['code2'], dash=16, gap=10)
    C.marker(lx + 45, yy, SHAPES[k], COL['code2'], r=14, z=3.2, open_=True)
    text('%s (%s)' % (NAMES[k], LETTER[k]), lx + 115, yy, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')

# ------------------------------------------------------------------ (b) lowest right level
yb = 1080
C.panel_letter('b', 60, yb, 'Lowest right level, in units of the margin (0 = on the threshold)')
chb = C.Chart(X0, yb + 150, XW, 420, XR, (-0.1, 1.0))
chb.frame([], [0, 0.2, 0.4, 0.6, 0.8], None, 'lowest right level', yfmt='%.1f', ylabel_dx=150)
xticks(chb)
line([chb.P(XR[0], 0), chb.P(XR[1], 0)], LW['line'], COL['ink'], z=1.1)
text('threshold', chb.x0 + chb.w + 20, chb.Y(0), FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
rule3(chb)
three(chb, 'low')
letters(chb, 0.93)
text('Markers and lines as in (a).', 1890, chb.y0 + 40, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')

# ------------------------------------------------------------------ (c) largest fluid speed
yc = 1800
C.panel_letter('c', 60, yc, 'Largest fluid speed of the rows against the velocity ceiling')
chc = C.Chart(X0, yc + 150, XW, 440, XR, (0.34, 0.45))
chc.frame([], [0.34, 0.36, 0.38, 0.40, 0.42, 0.44], None, 'largest fluid speed', yfmt='%.2f', ylabel_dx=170)
xticks(chc)
line([chc.P(XR[0], CEIL), chc.P(XR[1], CEIL)], LW['thick'], COL['ink'], z=1.1)
line([chc.P(XR[0], ADM), chc.P(XR[1], ADM)], LW['thin'], COL['ink'], z=1.1)
plate(chc.X(0.62), chc.Y(CEIL) - 36, 'velocity ceiling 0.429 (the Fermi velocity)', bold=True)
text('velocity ceiling 0.429 (the Fermi velocity)', chc.X(0.62), chc.Y(CEIL) - 34, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
text('admissibility line 0.386', chc.x0 + chc.w + 20, chc.Y(ADM), FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
rule3(chc, top=False)
for rows, col, op, sg in CODES:
    xs = [r['mult'] + sg * 0.06 for r in rows]
    ys = [r['umax'] for r in rows]
    chc.series(xs, ys, col, LW['line'], dash=op)
    for x, y in zip(xs, ys):
        C.marker(chc.X(x), chc.Y(y), 'circle', col, r=14, z=3.2 + (0.4 if op else 0), open_=op)
over = F1[3]
assert over['umax'] > CEIL
p = chc.P(4 - 0.06, over['umax'])
C.leader((chc.x0 + chc.w + 20, chc.Y(0.4385)), (p[0] + 16, p[1]), dot=4)
C.multiline(['over the ceiling (%.4f):' % over['umax'], 'model not credible'], chc.x0 + chc.w + 30, chc.Y(0.4385) - 60,
            FS['small'], COL['ink'], True)
# legend for (c)
lx, ly = 1890, chc.y0 + 340
line([(lx, ly), (lx + 90, ly)], LW['line'], COL['code1']); C.marker(lx + 45, ly, 'circle', COL['code1'], r=14, z=3.2)
text('first code', lx + 115, ly, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
C.dashed_path([(lx, ly + 62), (lx + 90, ly + 62)], LW['line'], COL['code2'], dash=16, gap=10)
C.marker(lx + 45, ly + 62, 'circle', COL['code2'], r=14, z=3.2, open_=True)
text('second code', lx + 115, ly + 62, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('noise level (times thermal noise, the size taken over from Part V)', X0 + XW / 2, chc.y0 + chc.h + 22 + 70,
     FS['label'], COL['ink'], False, 'CENTER', 'TOP')
C.multiline(['In-model; the final design with its frozen axes, fresh noise seeds. Points set apart sideways for reading;',
             'the lines only join them. Speed unit 2.3312e6 m/s. Round 2\u2019s batches of 1,024 slots are not drawn here.'],
            X0 - 270, chc.y0 + chc.h + 200, FS['small'], COL['mid'], False, 'LEFT', 1.25)
C.finish('F8')
