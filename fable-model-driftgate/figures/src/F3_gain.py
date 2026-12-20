# F3 - Drift gain: a 1-THz clock enters through the top gate and leaves the drain several times larger; without and with the
# drift current. Numbers only from the reports and stored tables:
#   top gate, small signal (swing 0.002), continuous wave, cell on 5/5/5, viscous, drain answer per unit swing (round 1, Q8):
#     first code gain/MATRIX.md (G1, Q7/Q8 table): 5.4962 at J = 0, 19.4042 at 0.7 J_th;
#     second code phase/MATRIX.md (G1, Q8): 5.446 at J = 0, 19.027 at 0.7 J_th.
#   clamp, small signal (A = 0.002), 0.5 J_th, no gate shift: 11.12 (first code, round-1 map gain/runs/c3d/G1_0.5_summary.json,
#     key absZ0_over_A = 11.1246); one code, clamp drive (not the top gate).
#   final design, held unshifted cell, burst clock 0.060 through the top gate, 0.5 J_th: |Z| = 0.4780 (first code,
#     gain/r3/post_r6.json R6s+0.00) and 0.4623 (second code, phase/r3/r3.json R6 s = 0); |Z| / 0.060 = 7.97 and 7.71
#     (this paper's arithmetic); 7.97 against 11.12 = -2.9 dB: compression (the paper's Section 6.6 and Table B7).
#   dB values: 20 log10 of the ratios (this paper's arithmetic).
#   All these values are read from the stored files through fc6_data.json ('gain', written by extract_data.py from
#   gain/matrix.json, phase/matrix.json and gain/runs/c3d/G1_0.5_summary.json); none is typed in this script.
# Panel (a) is schematic: wave shapes and the number of periods are drawn freely; the drawn sizes are in the ratio of the
# first code's numbers (input swing : no drift : 0.7 J_th = 1 : 5.50 : 19.40).
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc6_common as C
from fc6_common import COL, FS, LW, text, line, arrow, rect, wave

D = C.load_data()
GN = D['gain']                                     # round B: read from the stored files by extract_data.py, no longer typed here
Q8 = {'first': (GN['first_top_J0'], GN['first_top_J07']), 'second': (GN['second_top_J0'], GN['second_top_J07'])}
CL05 = GN['first_clamp_J05']
dB = lambda r: 20 * math.log10(r)
Z06 = {'first': [r for r in D['r6_first']['rows'] if r['side'] == 'src' and abs(r['s']) < 1e-9][0]['absZ'],
       'second': [r for r in D['r6_second']['rows'] if r['side'] == 'src' and abs(r['s']) < 1e-9][0]['absZ']}
Wd, Hd = 2400, 2400
C.new_scene(Wd, Hd)

# ------------------------------------------------------------------ (a) schematic: small in, large out
C.panel_letter('a', 60, 40, 'A small clock in, a larger wave out (schematic; sizes in the ratio of the first code)')
PXU = 9.0                                         # px of wave height per unit of drain answer (swing 1 = 9 px)
env = lambda u: C.win_env(u, 0.0, 1.0, 0.2)
for row, (lab, sub, G, drift) in enumerate((('no drift current', 'J = 0', Q8['first'][0], False),
                                           ('drift current at 0.7 of the threshold', None, Q8['first'][1], True))):
    y0 = 300 + row * 470
    cell = C.cell_glyph(860, y0, 420, 190, 'cell on 5/5/5', None if not drift else 'with drift', clock=True)
    # input: the clock on the top gate
    wave(300, y0 - 70, 420, PXU * 1.0, 6.0, +1, COL['clock'], LW['line'], env=env)
    arrow((730, y0 - 70), (cell['top'][0] - 34, y0 - 70), LW['line'], COL['clock'], head=22)
    line([(cell['top'][0] - 34, y0 - 70), (cell['top'][0], y0 - 70), (cell['top'][0], y0 - 34)], LW['line'], COL['clock'], z=1.2)
    text('clock in through the top gate', 300, y0 - 140 if row == 0 else y0 - 140, FS['small'], COL['clock'], True, 'LEFT', 'CENTER')
    # output at the drain
    arrow(cell['out'], (cell['out'][0] + 110, cell['out'][1]), LW['line'], COL['ink'], head=22)
    wave(1420, cell['out'][1], 520, PXU * G, 6.0, +1, COL['ink'], LW['line'], env=env)
    text('drain wave: %.2f per unit swing' % G, 1680, cell['out'][1] + PXU * G + 52, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
    text(lab, 860, y0 + 245, FS['small'], COL['drift'] if drift else COL['mid'], True, 'LEFT', 'CENTER')
    if drift:
        arrow((880, y0 + 160), (1260, y0 + 160), LW['thick'], COL['drift'], head=26, z=3)
r1, r2 = Q8['first'][1] / Q8['first'][0], Q8['second'][1] / Q8['second'][0]
text('Small signal (swing 0.002), continuous wave, cell on 5/5/5. Ratio %.2f / %.2f = %.2f, i.e. %+.2f dB (first code;'
     % (Q8['first'][1], Q8['first'][0], r1, dB(r1)), 90, 1240, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
text('second code %.2f / %.2f = %.2f, %+.2f dB). Fed at the source end instead: %+.2f / %+.2f dB.'
     % (Q8['second'][1], Q8['second'][0], r2, dB(r2), dB(GN['first_clamp_J07'] / GN['first_clamp_J0']),
        dB(GN['second_clamp_J07'] / GN['second_clamp_J0'])), 90, 1300, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')

# ------------------------------------------------------------------ (b) the numbers
yb = 1400
C.panel_letter('b', 60, yb, 'Drain answer per unit of drive, at the carrier')
ch = C.Chart(330, yb + 150, 1500, 440, (0, 4), (0, 22))
ch.frame([], [0, 5, 10, 15, 20], None, 'drain / drive', ylabel_dx=150)
groups = [('no drift', 'top gate, small', Q8['first'][0], Q8['second'][0]),
          ('0.5 of the threshold', 'source end, small', CL05, None),
          ('0.7 of the threshold', 'top gate, small', Q8['first'][1], Q8['second'][1]),
          ('final design', 'top gate, burst 0.060', Z06['first'] / 0.060, Z06['second'] / 0.060)]
BW = 110


def plate(xc, yc, s):
    """white ground behind a centred label that a grid line would cross (above the grid, below bars and text)."""
    w = C.advance(s, FS['small'], False) + 16
    rect(xc - w / 2, yc - FS['small'] * 0.5, w, FS['small'], COL['white'], z=0.6)


for i, (g, sub, v1, v2) in enumerate(groups):
    xc = ch.X(i + 0.5)
    for k, (v, filled) in enumerate(((v1, True), (v2, False))):
        if v is None:
            plate(xc + 6 + BW / 2, ch.Y(0) - 100, 'one'); text('one', xc + 6 + BW / 2, ch.Y(0) - 100, FS['small'], COL['mid'], False, 'CENTER', 'CENTER'); text('code', xc + 6 + BW / 2, ch.Y(0) - 40, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')
            continue
        x = xc - BW - 6 + k * (BW + 12)
        rect(x, ch.Y(v), BW, ch.Y(0) - ch.Y(v), COL['code1'] if filled else COL['white'], z=1.0)
        C.line(C.rect_pts(x, ch.Y(v), BW, ch.Y(0) - ch.Y(v)), LW['thin'] + 1, COL['code1'], z=1.2, closed=True)
        plate(x + BW / 2, ch.Y(v) - 32, '%.2f' % v)
        text('%.2f' % v, x + BW / 2, ch.Y(v) - 32, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
    text(g, xc, ch.Y(0) + 40, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
    text(sub, xc, ch.Y(0) + 100, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')
lx = 1880
rect(lx, yb + 200, 60, 44, COL['code1'], z=1.0)
text('first code', lx + 80, yb + 222, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
rect(lx, yb + 280, 60, 44, COL['white'], z=1.0); C.line(C.rect_pts(lx, yb + 280, 60, 44), LW['thin'] + 1, COL['code1'], z=1.2, closed=True)
text('second code', lx + 80, yb + 302, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
# the note states the compression from the stored values (the paper's Table B7; arithmetic here)
b1 = Z06['first'] / 0.060
text('The final design runs a strong clock: its cell answers %.2f per unit of clock where a small signal at the same bias'
     % b1, 90, yb + 790, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
text('gives %.2f (first code): about %.0f dB of compression. At 0.5 of the threshold (fed at the source end, first code):'
     % (CL05, -dB(b1 / CL05)), 90, yb + 850, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
text('%.2f against %.2f without drift, %+.1f dB.' % (CL05, GN['first_clamp_J0'], dB(CL05 / GN['first_clamp_J0'])),
     90, yb + 910, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
C.finish('F3')
