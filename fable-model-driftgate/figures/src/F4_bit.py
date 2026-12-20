# F4 - A bit is a gate voltage. (a) the rest density along the cell for bit 0 and bit 1 (source-side S gate at -0.20 / +0.40);
# (b) the drain wave of the two states over two carrier periods, drawn from the stored phasors; (c) and (d) the control curve
# at the final design's working point: phase and size of the drain wave against the gate level, both codes, source-side and
# drain-side gate.
# Sources (through fc6_data.json): (a) gain/r3/profiles_D1.npz hs_s020m, hs_s040p, x_nm, gate_edges_nm (first code);
# (b) gain/r3/post_r6.json R7 (|Z| and phase against the clock of R6s-0.20 and R6s+0.40, read end 42.864, slot 4);
# (c), (d) gain/r3/post_r6.json table (first code) and phase/r3/r3.json items R6 (second code): held states, 0.5 J_th, burst
# clock 0.060 through the top gate, no noise, slot 4, read end 42.864; phase against the unshifted state.
# mV by parallel plates on 5 nm: 0.2725 V per unit of the density shift (BRIEF3 4.6).
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc6_common as C
from fc6_common import COL, FS, LW, text, line, arrow, rect

D = C.load_data()
Wd, Hd = 2400, 2400
C.new_scene(Wd, Hd)
VPU = 0.2725                                        # V per unit shift, 5 nm, parallel plates

# ------------------------------------------------------------------ (a) rest density along the cell
C.panel_letter('a', 60, 40, 'The bit sets the density under the source-side S gate')
P = D['profiles']
cha = C.Chart(300, 200, 1000, 520, (0, 357.402), (0.5, 1.5))
cha.frame([0, 100, 200, 300], [0.6, 0.8, 1.0, 1.2, 1.4], 'position along the cell (nm)', 'density / rest density', yfmt='%.1f', ylabel_dx=170)
ge = P['gate_edges_nm']
for x0, x1 in ((ge[0], ge[1]), (ge[2], ge[3])):
    rect(cha.X(x0), cha.y0 + cha.h - 26, cha.X(x1) - cha.X(x0), 22, COL['s'], z=0.6)
text('source-side S gate', cha.X((ge[0] + ge[1]) / 2), cha.Y(0.62), FS['small'], COL['s'], True, 'CENTER', 'CENTER')
text('drain-side S gate', cha.X((ge[2] + ge[3]) / 2), cha.Y(0.62), FS['small'], COL['s'], True, 'CENTER', 'CENTER')
cha.series(P['x_nm'], P['hs_bit1'], COL['bit1'], LW['thick'])
cha.series(P['x_nm'], P['hs_bit0'], COL['bit0'], LW['thick'])
text('bit 1: +0.40 (+109.0 mV)', cha.X(20), cha.Y(1.4) - 40, FS['small'], COL['bit1'], True, 'LEFT', 'CENTER')
text('bit 0: \u22120.20 (\u221254.5 mV)', cha.X(20), cha.Y(0.8) + 38, FS['small'], COL['bit0'], True, 'LEFT', 'CENTER')
text('source end', cha.X(0), cha.y0 - 34, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
text('drain end', cha.X(357.402), cha.y0 - 34, FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
# ------------------------------------------------------------------ (b) the two drain waves
C.panel_letter('b', 1450, 40)
text('Drain wave: turned, not switched off', 1450 + 110, 44, FS['title'], COL['ink'], True, 'LEFT', 'TOP')
R7 = D['r6_first']['R7']
chb = C.Chart(1520, 200, 780, 520, (0, 2.0), (-0.5, 0.5))
chb.frame([0, 1, 2], [-0.4, 0, 0.4], 'time (carrier periods of 1 ps)', 'drain wave / rest density', ylabel_dx=150)
for key, col in (('R6s-0.20', COL['bit0']), ('R6s+0.40', COL['bit1'])):
    a, ph = R7[key]['absZ'], math.radians(R7[key]['phase_deg'])
    xs = [k / 200 * 2.0 for k in range(201)]
    chb.series(xs, [a * math.sin(2 * math.pi * x + ph) for x in xs], col, LW['thick'])
dph = R7['pair']['phase_diff_deg']
text('bit 1', chb.X(0.44), chb.Y(0.36) - 36, FS['small'], COL['bit1'], True, 'CENTER', 'CENTER')
text('bit 0', chb.X(0.80), chb.Y(0.43) - 4, FS['small'], COL['bit0'], True, 'LEFT', 'CENTER')
text('%.1f\u00b0 apart, sizes %.3f and %.3f' % (dph, R7['R6s-0.20']['absZ'], R7['R6s+0.40']['absZ']), chb.X(1.0), chb.y0 - 34 + 0,
     FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
text('from the stored phasors (first code)', chb.X(1.0), chb.y0 + chb.h + 200, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')

# ------------------------------------------------------------------ (c), (d) control curves
r1 = D['r6_first']['rows']; r2 = D['r6_second']['rows']
src1 = sorted([r for r in r1 if r['side'] == 'src'], key=lambda r: r['s'])
src2 = sorted([r for r in r2 if r['side'] == 'src'], key=lambda r: r['s'])
z1 = [r for r in src1 if abs(r['s']) < 1e-9][0]; z2 = [r for r in src2 if abs(r['s']) < 1e-9][0]
drn1 = sorted([r for r in r1 if r['side'] == 'drn'] + [dict(z1, side='drn')], key=lambda r: r['s'])
drn2 = sorted([r for r in r2 if r['side'] == 'drn'] + [dict(z2, side='drn')], key=lambda r: r['s'])
yc = 1000
C.panel_letter('c', 60, yc, 'Size of the drain wave')
C.panel_letter('d', 1250, yc, 'Phase against the unshifted cell')
chc = C.Chart(1490, yc + 160, 830, 760, (-0.32, 0.52), (-30, 50))
chd = C.Chart(310, yc + 160, 830, 760, (-0.32, 0.52), (0.28, 0.50))
fmt_s = lambda v: ('%+.1f' % v) if abs(v) > 1e-9 else '0'
chc.frame([-0.2, 0, 0.2, 0.4], [-20, 0, 20, 40], 'gate level (shift of the rest density)', 'phase (degrees)', xfmt=fmt_s, ylabel_dx=150)
chd.frame([-0.2, 0, 0.2, 0.4], [0.3, 0.35, 0.4, 0.45, 0.5], 'gate level (shift of the rest density)', 'size / rest density', xfmt=fmt_s,
          yfmt='%.2f', ylabel_dx=180)
for ch in (chc, chd):
    for sv, col in ((-0.2, COL['bit0']), (0.4, COL['bit1'])):
        rect(ch.X(sv) - 10, ch.y0, 20, ch.h, col, z=0.08)
    text('bit 0', ch.X(-0.2), ch.y0 - 30, FS['small'], COL['bit0'], True, 'CENTER', 'CENTER')
    text('bit 1', ch.X(0.4), ch.y0 - 30, FS['small'], COL['bit1'], True, 'CENTER', 'CENTER')


def plot(ch, rows, key, color, dash, shape, op):
    xs = [r['s'] for r in rows]; ys = [r[key] for r in rows]
    ch.series(xs, ys, color, LW['line'], dash=dash)
    for x, y in zip(xs, ys):
        C.marker(ch.X(x), ch.Y(y), shape, color, r=13, z=3.2 + (0.4 if op else 0), open_=op)


for ch, key in ((chc, 'phase'), (chd, 'absZ')):
    plot(ch, drn1, key, COL['mid'], False, 'triangle', False)
    plot(ch, drn2, key, COL['mid'], True, 'triangle', True)
    plot(ch, src1, key, COL['ink'], False, 'circle', False)
    plot(ch, src2, key, COL['code2'], True, 'square', True)
text('source-side gate', chc.X(0.10), chc.Y(38), FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
text('drain-side gate', chc.X(0.20), chc.Y(-10), FS['small'], COL['mid'], True, 'CENTER', 'CENTER')
# legend under (c) and (d)
ly = yc + 160 + 760 + 190
items = [('circle', COL['ink'], False, False, 'source-side gate, first code'), ('square', COL['code2'], True, True, 'source-side gate, second code'),
         ('triangle', COL['mid'], False, False, 'drain-side gate, first code'), ('triangle', COL['mid'], True, True, 'drain-side gate, second code')]
for i, (sh, col, dash, op, s) in enumerate(items):
    x = 300 + (i % 2) * 1100; y = ly + (i // 2) * 66
    if dash:
        C.dashed_path([(x, y), (x + 100, y)], LW['line'], col)
    else:
        line([(x, y), (x + 100, y)], LW['line'], col)
    C.marker(x + 50, y, sh, col, r=13, z=3.2, open_=op)
    text(s, x + 130, y, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('Final design, each cell held in one bit state: 0.5 of the threshold, clock 0.060 through the top gate, no noise.',
     300, ly + 150, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
text('Read end 10.60 ps. Gate level 0.1 = 27.3 mV on 5 nm of hBN (parallel plates).', 300, ly + 210, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
C.finish('F4')
