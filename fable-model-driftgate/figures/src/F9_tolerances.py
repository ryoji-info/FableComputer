# F9 - Tolerances of the final design. (a) arm B 1 % longer, noise-free: the SUM, CARRY and OR margins (axes found anew) and the
# residue on the difference port for equal bits against the trim offset d on both levels of arm B's source-side S gate, both
# codes; the chosen trim d = +0.105 (28.6 mV) and the matched pair's margins. (b) the other tolerances of the first code, one at
# a time, noise-free with the final design's frozen axes: the lowest right level of SUM, CARRY and OR. (c) the second code's
# linear allowances for a residue under 10 % of the SUM level.
# Sources (through fc6_data.json 'f9', written by extract_data.py):
#   (a) first code gain/r3/post_r4c.json (scan: d, m_S, m_C, m_O, resid_eq_max; best_d; "equal arms (stored)" = matched pair)
#       (= gain/r3/REPORT3.md R4 table); second code phase/r3/r3.json items R4 (scan_d-0.040 ... scan_d+0.100 of job A and
#       refine_d+0.0950, refine_d+0.1050 of job B; maxZD_eq) with the matched margins of phase/r3/runs/axes_r3.json D1
#       (= phase/r3/REPORT3.md R4 and runs/md_B.md). mV = d x 272.5 mV (parallel plates, 5 nm; BRIEF3 4.6).
#   (b) gain/r3/post_a2.json A2i ... A2v, nf_frozen low_S/C/O; thermal_frozen wrong counts (= gain/r3/REPORT3.md A2 table).
#   (c) phase/r3/r3.json items B2, allowed_for_10pc (= phase/r3/REPORT3.md B2 table); 7.8 mV = 0.0285 x 272.5 mV (arithmetic).
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc6_common as C
from fc6_common import COL, FS, LW, text, line, rect

D = C.load_data()['f9']
VPU = 272.5                                        # mV per unit of the density shift on 5 nm of hBN (parallel plates)
Wd, Hd = 2400, 2700
C.new_scene(Wd, Hd)
X0, XW = 330, 1380
XR = (-0.07, 0.125)
SHAPES = ('circle', 'square', 'triangle')
CODES = (('scan1', COL['code1'], False), ('scan2', COL['code2'], True))
best = D['best1']
assert abs(best - 0.105) < 1e-9 and max(D['scan2'], key=lambda r: min(r['m'][0], r['m'][1]))['d'] == best

# ------------------------------------------------------------------ (a) the trim of a 1 % longer arm B
C.panel_letter('a', 60, 40, 'Arm B 1 % longer: margins and residue against the trim d (noise-free)')
ch1 = C.Chart(X0, 300, XW, 500, XR, (0.14, 0.205))
ch2 = C.Chart(X0, 850, XW, 300, XR, (0.0, 0.07))
ch1.frame([], [0.14, 0.16, 0.18, 0.20], None, 'margin (axes anew)', yfmt='%.2f', ylabel_dx=170)
ch2.frame([-0.04, 0, 0.04, 0.08, 0.12], [0, 0.02, 0.04, 0.06], 'trim offset d on both levels of arm B\u2019s source-side S gate',
          'residue', xfmt=lambda v: ('%+.2f' % v) if abs(v) > 1e-9 else '0', yfmt='%.2f', ylabel_dx=170)
# upper axis in millivolts
yt = ch1.y0
for mv in (-10, 0, 10, 20, 30):
    x = ch1.X(mv / VPU)
    line([(x, yt), (x, yt - 14)], LW['thin'], COL['ink'], z=2.0)
    text('%+d' % mv if mv else '0', x, yt - 22, FS['small'], COL['ink'], False, 'CENTER', 'BOTTOM')
line([(ch1.x0, yt), (ch1.x0 + ch1.w, yt)], LW['thin'], COL['ink'], z=2.0)
text('mV (5 nm, parallel plates)', ch1.x0 + ch1.w + 20, yt - 40, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
# chosen trim
for ch in (ch1, ch2):
    rect(ch.X(best) - 9, ch.y0, 18, ch.h, '#F3EEDD', z=0.08)
text('chosen trim +0.105 (28.6 mV), both codes', ch2.X(best) - 16, ch2.Y(0.060), FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
# matched pair
for m, col, op, nm in ((D['matched1'][0], COL['code1'], False, 'first'), (D['matched2'][0], COL['code2'], True, 'second')):
    if op:
        C.dashed_path([ch1.P(XR[0], m), ch1.P(XR[1], m)], LW['thin'], col, dash=14, gap=10, z=1.0)
    else:
        line([ch1.P(XR[0], m), ch1.P(XR[1], m)], LW['thin'], col, z=1.0)
    text('matched, %s code: %.4f' % (nm, m), ch1.x0 + ch1.w + 20, ch1.Y(m), FS['small'], col, False, 'LEFT', 'CENTER')
for key, col, op in CODES:
    rows = D[key]
    xs = [r['d'] for r in rows]
    for k in range(3):
        ys = [r['m'][k] for r in rows]
        ch1.series(xs, ys, col, LW['line'], dash=op)
        for x, y in zip(xs, ys):
            C.marker(ch1.X(x), ch1.Y(y), SHAPES[k], col, r=12, z=3.2 + (0.4 if op else 0) + 0.1 * k, open_=op)
    ys = [r['resid'] for r in rows]
    ch2.series(xs, ys, col, LW['line'], dash=op)
    for x, y in zip(xs, ys):
        C.marker(ch2.X(x), ch2.Y(y), 'diamond', col, r=12, z=3.2 + (0.4 if op else 0), open_=op)
# direct labels at the left end
for key, col in (('scan1', COL['code1']), ('scan2', COL['code2'])):
    r0 = D[key][0]
    text('SUM', ch1.X(r0['d']) - 24, ch1.Y(r0['m'][0]), FS['small'], col, True, 'RIGHT', 'CENTER')
    text('C, O', ch1.X(r0['d']) - 24, ch1.Y(r0['m'][1]), FS['small'], col, True, 'RIGHT', 'CENTER')
# legend (right column)
lx, ly = 1760, 560
items = [('circle', 'SUM margin'), ('square', 'CARRY margin'), ('triangle', 'OR margin'), ('diamond', 'residue')]
text('first code: filled, solid', lx, ly, FS['small'], COL['code1'], True, 'LEFT', 'CENTER')
text('second code: open, dashed', lx, ly + 56, FS['small'], COL['code2'], True, 'LEFT', 'CENTER')
for i, (sh, s) in enumerate(items):
    y = ly + 130 + i * 60
    C.marker(lx + 30, y, sh, COL['code1'], r=12, z=3.2)
    C.marker(lx + 72, y, sh, COL['code2'], r=12, z=3.2, open_=True)
    text(s, lx + 110, y, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
C.multiline(['Residue: the largest', '|difference port| for', 'equal bits.', 'CARRY and OR margins lie', 'within 0.001 of each other.', 'Second code: scan to +0.105.'],
            lx, ly + 400, FS['small'], COL['mid'])

# ------------------------------------------------------------------ (b) other tolerances, first code
yb = 1370
C.panel_letter('b', 60, yb, 'Other tolerances (first code; noise-free, the final design\u2019s frozen axes)')
tol = D['tol1']
assert all(t['all_right'] for t in tol) and all(t['thermal_n'] == 128 and t['thermal_wrong'] == [0, 0, 0] for t in tol)
chb = C.Chart(X0, yb + 170, XW, 400, (0.5, 5.5), (0.80, 1.02))
chb.frame([], [0.80, 0.85, 0.90, 0.95, 1.00], None, 'lowest right level', yfmt='%.2f', ylabel_dx=170)
line([chb.P(0.5, 1.0), chb.P(5.5, 1.0)], LW['line'], COL['ink'], z=1.1)
text('1 = as clean as the matched pair', chb.x0 + chb.w + 20, chb.Y(1.0), FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
labels = [('arm B\u2019s clock', '+5 %'), ('both clocks', '\u221210 %'), ('both clocks', '+10 %'), ('arm B\u2019s bias', '+2 %'),
          ('arm B\u2019s levels', '+0.02 (5.45 mV)')]
for i, t in enumerate(tol):
    xc = i + 1
    for k in range(3):
        x = xc + (k - 1) * 0.16
        line([chb.P(x, 0.80), chb.P(x, t['low'][k])], LW['thin'], COL['light'], z=1.0)
        C.marker(chb.X(x), chb.Y(t['low'][k]), SHAPES[k], COL['code1'], r=14, z=3.2)
    text(labels[i][0], chb.X(xc), chb.y0 + chb.h + 40, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
    text(labels[i][1], chb.X(xc), chb.y0 + chb.h + 100, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
lx, ly = 1760, chb.y0 + 110
for k, s in enumerate(('SUM', 'CARRY', 'OR')):
    C.marker(lx + 30, ly + k * 60, SHAPES[k], COL['code1'], r=14, z=3.2)
    text(s, lx + 70, ly + k * 60, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('No case made a slot wrong in 128 slots with thermal noise (first code).', X0, chb.y0 + chb.h + 170, FS['small'], COL['ink'],
     False, 'LEFT', 'CENTER')

# ------------------------------------------------------------------ (c) linear allowances, second code
yc = 2230
C.panel_letter('c', 60, yc, 'Allowed error for a residue under 10 % of the SUM level')
text('linear model of the cell (second code), one arm off at a time', 60 + 110, yc + 80, FS['small'], COL['mid'], False, 'LEFT', 'TOP')
b2 = D['b2']
rows = [('cell length', '%.2f %%' % (100 * b2['cell+1%']['allowed'])),
        ('source-side S stretch', '%.2f %%' % (100 * b2['srcS+1%']['allowed'])),
        ('source-side level', '%.3f of the rest density = %.1f mV' % (b2['src_level+0.02']['allowed'], b2['src_level+0.02']['allowed'] * VPU)),
        ('bias current', '%.1f %%' % (100 * b2['bias+2%']['allowed']))]
ty = yc + 190
cx1, cx2 = X0, 1150
for i, (a, b) in enumerate(rows):
    y = ty + i * 66
    text(a, cx1, y, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
    text(b, cx2, y, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
    if i < len(rows) - 1:
        line([(cx1, y + 33), (2000, y + 33)], LW['thin'], '#D9D9D9', z=0.5)
C.finish('F9')
