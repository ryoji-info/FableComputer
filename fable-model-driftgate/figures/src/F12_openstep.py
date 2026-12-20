# F12 - The open step: the steady density shift that a wave at the carrier, fed continuously to the source end of a following
# cell (an unshifted main cell without a clock), leaves at that cell's drain, against the amplitude of the wave, at four biases;
# rows in which the fluid passes the velocity ceiling are marked as unusable; the swings an S gate needs. Panel (b): the steady
# shift that a continuous clock through the top gate leaves at the drain of its own cell at 0.7 of the threshold (two codes).
# Sources (through fc6_data.json 'f12', written by extract_data.py):
#   (a) phase/r3/runs/b1.json, 20 rows: f (bias / threshold), A (amplitude at the source end), hL_minus1 (steady drain shift
#       h(L) - 1), umax_run (largest fluid speed of the run), usable (umax_run under 0.429) (= phase/r3/REPORT3.md B1). One code.
#   Swings: final design 0.40 - (-0.20) = 0.60, alternative 0.40 - (-0.05) = 0.45 (the levels of the two designs, the paper's
#   Section 6.4; arithmetic), and 0.20.
#   Largest usable shift 0.1265 (f = 0.3, A = 0.20); 0.60 / 0.1265 = 4.7 (arithmetic; b1.json summary ratio_D1).
#   The points of the four biases are set apart sideways (by 0.055 of a decade), so that none hides another: at A = 0.20 the
#   shifts at 0.3 and 0.5 of the threshold differ by less than 0.001, and only the second one is over the ceiling.
#   (b) round 2, question Q9: gain/r2/runs/cw/q8q9.json q9.drain_minus_rest (cases q9_0197, q9_040; = gain/r2/REPORT2.md K4) and
#       phase/r2/runs/q9.json rows drain_minus_hs (= phase/r2/REPORT2.md K4).
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc6_common as C
from fc6_common import COL, FS, LW, text, line, rect

D = C.load_data()['f12']
CEIL = D['ceiling']
Wd, Hd = 2400, 2120
C.new_scene(Wd, Hd)
L10 = math.log10
BIAS = ((0.0, 'circle'), (0.3, 'square'), (0.5, 'triangle'), (0.7, 'diamond'))
DX = {f: (i - 1.5) * 0.055 for i, (f, _) in enumerate(BIAS)}        # sideways place of each bias, in decades
rows = D['rows']
assert all(r['usable'] == (r['umax'] < CEIL) for r in rows)
usable = [r for r in rows if r['usable']]
best = max(usable, key=lambda r: r['shift'])
assert abs(best['f'] - 0.3) < 1e-9 and abs(best['A'] - 0.2) < 1e-9

# ------------------------------------------------------------------ (a) the steady shift in a following cell
C.panel_letter('a', 60, 40, 'What a wave leaves as a steady level in a following cell (second code)')
ch = C.Chart(330, 230, 1300, 1180, (L10(0.015), L10(0.55)), (0.0, 0.66))
ch.frame([], [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6], None, 'steady density shift at the drain', yfmt='%.1f', ylabel_dx=150)
for a in (0.02, 0.05, 0.1, 0.2, 0.4):
    line([(ch.X(L10(a)), ch.y0 + ch.h), (ch.X(L10(a)), ch.y0 + ch.h + 14)], LW['thin'], COL['ink'], z=2.0)
    text('%g' % a, ch.X(L10(a)), ch.y0 + ch.h + 22, FS['small'], COL['ink'], False, 'CENTER', 'TOP')
text('amplitude of the wave fed to the source end / rest density (log scale)', ch.x0 + ch.w / 2, ch.y0 + ch.h + 90, FS['label'],
     COL['ink'], False, 'CENTER', 'TOP')
for v, s in ((0.60, 'swing of the final design, 0.60'), (0.45, 'swing of the alternative design, 0.45'), (0.20, 'a swing of 0.20')):
    line([ch.P(ch.xr[0], v), ch.P(ch.xr[1], v)], LW['line'], COL['ink'], z=1.1)
    text(s, ch.X(L10(0.017)), ch.Y(v) - 32, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
for f, sh in BIAS:
    rr = sorted([r for r in rows if abs(r['f'] - f) < 1e-9], key=lambda r: r['A'])
    assert len(rr) == 5
    ch.series([L10(r['A']) + DX[f] for r in rr], [r['shift'] for r in rr], COL['code2'], LW['line'], dash=True)
    for r in rr:
        P = ch.P(L10(r['A']) + DX[f], r['shift'])
        C.marker(P[0], P[1], sh, COL['code2'], r=15, z=3.4, open_=True)
        if not r['usable']:
            for s in (1, -1):
                line([(P[0] - 19, P[1] - 19 * s), (P[0] + 19, P[1] + 19 * s)], LW['line'], COL['ink'], z=3.8)
# the largest usable shift and how far it is from the swing
P = ch.P(L10(best['A']) + DX[best['f']], best['shift'])
C.ring(P[0], P[1], 24, LW['thin'] + 1, COL['ink'], z=3.9)
text('largest usable: %.3f' % best['shift'], P[0] - 44, ch.Y(0.180), FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
text('(0.3 of the threshold, amplitude 0.20)', P[0] - 44, ch.Y(0.148), FS['small'], COL['ink'], False, 'RIGHT', 'CENTER')
xa = ch.X(L10(0.2825))
C.arrow((xa, ch.Y(best['shift'])), (xa, ch.Y(0.60) + 4), LW['line'], COL['ink'], head=26, both=True, z=3.0)
text('5 times short', xa - 20, ch.Y(0.36) - 30, FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
text('(0.60 / %.4f = %.1f)' % (best['shift'], 0.60 / best['shift']), xa - 20, ch.Y(0.36) + 28, FS['small'], COL['ink'], False, 'RIGHT', 'CENTER')
text('no detector is modelled', ch.X(L10(0.017)), ch.Y(0.53), FS['label'], COL['ink'], True, 'LEFT', 'CENTER')
# legend
lx, ly = 1720, 250
text('second code: open markers,', lx, ly, FS['small'], COL['code2'], True, 'LEFT', 'CENTER')
text('dashed lines; bias of the', lx, ly + 56, FS['small'], COL['code2'], True, 'LEFT', 'CENTER')
text('following cell:', lx, ly + 112, FS['small'], COL['code2'], True, 'LEFT', 'CENTER')
for i, (f, sh) in enumerate(BIAS):
    y = ly + 190 + i * 60
    C.dashed_path([(lx, y), (lx + 90, y)], LW['line'], COL['code2'], dash=16, gap=10)
    C.marker(lx + 45, y, sh, COL['code2'], r=15, z=3.4, open_=True)
    text('%g of the threshold' % f if f else 'no drift current', lx + 115, y, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
y = ly + 190 + 4 * 60 + 20
for s in (1, -1):
    line([(lx + 45 - 19, y - 19 * s), (lx + 45 + 19, y + 19 * s)], LW['line'], COL['ink'], z=3.8)
C.multiline(['over the ceiling: the fluid', 'passes 0.429; unusable'], lx + 115, y - 28, FS['small'], COL['ink'])

# ------------------------------------------------------------------ (b) a clock in its own cell (round 2, Q9)
yb = 1000
C.panel_letter('b', 1720, yb - 160)
C.multiline(['A continuous clock in its own', 'cell, 0.7 of the threshold'], 1720 + 110, yb - 156, FS['small'], COL['ink'], True)
chb = C.Chart(1910, yb + 40, 420, 360, (0, 0.045), (0, 0.04))
chb.frame([0, 0.02, 0.04], [0, 0.02, 0.04], None, 'drain shift', yfmt='%.2f', xfmt='%.2f', ylabel_dx=170)
text('clock / rest density', chb.x0 + chb.w / 2, chb.y0 + chb.h + 90, FS['small'], COL['ink'], False, 'CENTER', 'TOP')
for pts, col, op, sh in ((D['q9_first'], COL['code1'], False, 'circle'), (D['q9_second'], COL['code2'], True, 'square')):
    xs = [0.0] + [p['A'] for p in pts]; ys = [0.0] + [p['shift'] for p in pts]
    chb.series(xs, ys, col, LW['line'], dash=op)
    for p in pts:
        C.marker(chb.X(p['A']), chb.Y(p['shift']), sh, col, r=14, z=3.4 + (0.3 if op else 0), open_=op)
ly2 = chb.y0 + chb.h + 190
line([(1740, ly2), (1830, ly2)], LW['line'], COL['code1']); C.marker(1785, ly2, 'circle', COL['code1'], r=14, z=3.4)
text('first code', 1855, ly2, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
C.dashed_path([(1740, ly2 + 60), (1830, ly2 + 60)], LW['line'], COL['code2'], dash=16, gap=10)
C.marker(1785, ly2 + 60, 'square', COL['code2'], r=14, z=3.4, open_=True)
text('second code', 1855, ly2 + 60, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
f1, s1 = D['q9_first'], D['q9_second']
C.multiline(['first: %.4f and %.4f' % (f1[0]['shift'], f1[1]['shift']), 'second: %.4f and %.4f' % (s1[0]['shift'], s1[1]['shift'])],
            1740, ly2 + 110, FS['small'], COL['mid'])
C.multiline(['In-model. Following cell: unshifted main cell (5/5/5), no clock; continuous wave at the carrier for 400 units; shift',
             'averaged over the last 8 carrier periods. The model holds no detector, rectifier or amplifier at DC: a wave cannot set',
             'a following S gate here. Panel (b): values of round 2 (first / second code), clocks 0.0197 and 0.040.'],
            90, Hd - 220, FS['small'], COL['mid'], False, 'LEFT', 1.25)
C.finish('F12')
