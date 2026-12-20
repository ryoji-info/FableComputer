# F6 - The half adder of Part VI as a circuit: two arm cells, one clock through both top gates, bit a and bit b on the two
# source-side S gates, the same drift bias, two ideal ports (difference -> SUM, sum -> CARRY and OR), optional output cells,
# and the truth table.
# Sources: BRIEF4 Section 2 (circuit, ports Z_D = Z_A - Z_B, Z_P = Z_A + Z_B), BRIEF5 Sections 2-3 (final design, OR on the sum
# port), BRIEF5 R3 (output cells: unshifted cell, same bias, no clock, ideal links); bit levels and the drain-side gate at 0 from
# gain/r2/runs/grid/gridC.json rows G09_*_nf (lv0 = [-0.2, 0], lv1 = [0.4, 0]); mV by parallel plates, 0.2725 V per unit
# (BRIEF3 4.6). Port values in (b): fc6_data.json 'first' (stored noise-free phasors, first code), arithmetic only.
# Diagram, not a layout: the ports are the sum and the difference of two drain phasors; no wiring is designed.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc6_common as C
from fc6_common import COL, FS, LW, text, rtext, line, arrow, arrow_path, rect, wave

D = C.load_data()
Wd, Hd = 2400, 2120
C.new_scene(Wd, Hd)

# ------------------------------------------------------------------ (a) the circuit
C.panel_letter('a', 60, 40, 'The half adder: two cells and two ideal ports (diagram, not a layout)')
CW, CH = 360, 170
AX, AY = 700, 260
BX, BY = 700, 790
A = C.cell_glyph(AX, AY, CW, CH, 'arm A', 'cell on 5/5/5')
B = C.cell_glyph(BX, BY, CW, CH, 'arm B', 'cell on 5/5/5')

# clock source and its two feeds to the top gates
cx0, cy0 = 70, 610
rect(cx0, cy0 - 95, 330, 190, COL['white'], z=0.4, r=16)
C.line(C.rect_pts(cx0, cy0 - 95, 330, 190, 16), LW['line'], COL['clock'], z=1.0, closed=True)
wave(cx0 + 30, cy0 - 20, 270, 32, 4.0, +1, COL['clock'], LW['line'], env=lambda u: C.win_env(u, 0.0, 1.0, 0.18))
text('clock, 1 THz', cx0 + 165, cy0 + 48, FS['small'], COL['clock'], True, 'CENTER', 'CENTER')
xs = 520
for cell in (A, B):
    tx, ty = cell['top']
    arrow_path([(cx0 + 330, cy0), (xs, cy0), (xs, ty - 80), (tx, ty - 80), (tx, ty - 34)], LW['line'], COL['clock'], head=24)
C.circle(xs, cy0, 9, COL['clock'], z=3)
text('to both top gates', xs + 20, AY - 80 - 36, FS['small'], COL['clock'], False, 'LEFT', 'CENTER')
text('(the same clock)', xs + 20, BY - 80 - 36, FS['small'], COL['clock'], False, 'LEFT', 'CENTER')

# bits on the source-side S gates, drift under each cell
for cell, nm in ((A, 'a'), (B, 'b')):
    gx, gy = cell['src_gate']
    by_ = gy + 120
    arrow((gx, by_ - 26), (gx, gy + 4), LW['line'], COL['ink'], head=24)
    C.bit_chip(gx - 70, by_, False, w=96, h=56, word='0')
    C.bit_chip(gx + 34, by_, True, w=96, h=56, word='1')
    text('bit %s' % nm, gx - 140, by_, FS['label'], COL['ink'], True, 'RIGHT', 'CENTER')
    # round B: three short lines, so that no text reaches the vertical lines that lead from the arms to the ports (x >= 1270)
    text('source-side S gate:', gx + 100, by_ - 50, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
    text('0 = \u221254.5 mV', gx + 100, by_ + 2, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
    text('1 = +109.0 mV', gx + 100, by_ + 54, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
# the drift bias: one note for both cells, arrow along the cell on its left
for cell in (A, B):
    y = cell['y'] + cell['h'] / 2
    arrow((cell['x'] - 150, y + 40), (cell['x'] - 14, y + 40), LW['thick'], COL['drift'], head=26)
    text('drift', cell['x'] - 82, y - 2, FS['small'], COL['drift'], True, 'CENTER', 'CENTER')

# drain outputs to the two ports
PX, PW, PH = 1430, 290, 150
DY, SY = AY + CH / 2 - 40, BY + CH / 2 - 110   # port box tops: A enters the difference port straight, B the sum port
dport = (PX, DY); sport = (PX, SY)
rect(PX, DY, PW, PH, '#F4F4F4', z=0.4, r=14); C.line(C.rect_pts(PX, DY, PW, PH, 14), LW['line'], COL['ink'], z=1.0, closed=True)
rect(PX, SY, PW, PH, '#F4F4F4', z=0.4, r=14); C.line(C.rect_pts(PX, SY, PW, PH, 14), LW['line'], COL['ink'], z=1.0, closed=True)
text('difference port', PX + PW / 2, DY + 44, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
rtext('Z_A \u2212 Z_B', PX + PW / 2, DY + 104, FS['label'], COL['ink'], False, 'CENTER', 'CENTER')
text('sum port', PX + PW / 2, SY + 44, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
rtext('Z_A + Z_B', PX + PW / 2, SY + 104, FS['label'], COL['ink'], False, 'CENTER', 'CENTER')
ax_, ay_ = A['out']; bx_, by2 = B['out']
xa, xb = 1270, 1330
# A runs straight into the difference port (upper input, y = ay_ = DY + 40) and branches at xa down to the sum port;
# B runs straight into the sum port (lower input, y = by2 = SY + 110) and branches at xb up to the difference port.
arrow((ax_, ay_), (PX - 2, ay_), LW['line'], COL['ink'], head=24)
arrow((bx_, by2), (PX - 2, by2), LW['line'], COL['ink'], head=24)
arrow_path([(xa, ay_), (xa, SY + 40), (PX - 2, SY + 40)], LW['line'], COL['ink'], head=24)
arrow_path([(xb, by2), (xb, DY + 110), (PX - 2, DY + 110)], LW['line'], COL['ink'], head=24)
C.circle(xa, ay_, 10, COL['ink'], z=3); C.circle(xb, by2, 10, COL['ink'], z=3)
for (yy, s) in ((DY + 40, '+'), (DY + 110, '\u2212'), (SY + 40, '+'), (SY + 110, '+')):
    text(s, PX - 52, yy - 30, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
rtext('Z_A', ax_ + 22, ay_ - 34, FS['label'], COL['ink'], True, 'LEFT', 'CENTER')
rtext('Z_B', bx_ + 22, by2 - 34, FS['label'], COL['ink'], True, 'LEFT', 'CENTER')

# optional output cells (dashed) and the reads
OX, OW, OH = 2010, 280, 150
for (py, lab) in ((DY, 'SUM'), (SY, 'CARRY')):
    rect(OX, py, OW, OH, '#FAFAFA', z=0.3, r=18)
    C.dashed_path(C.rect_pts(OX, py, OW, OH, 18) + [C.rect_pts(OX, py, OW, OH, 18)[0]], LW['line'], COL['mid'], z=1.0)
    text('output cell', OX + OW / 2, py + 50, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
    text('(optional)', OX + OW / 2, py + 105, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')
    arrow((PX + PW + 4, py + OH / 2), (OX - 4, py + OH / 2), LW['line'], COL['ink'], head=24)
    text('ideal link', (PX + PW + OX) / 2, py + OH / 2 - 34, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')
    arrow((OX + OW / 2, py + OH + 4), (OX + OW / 2, py + OH + 90), LW['line'], COL['ink'], head=24)
text('read SUM', OX + OW / 2, DY + OH + 130, FS['label'], COL['ink'], True, 'CENTER', 'CENTER')
text('read CARRY, OR', OX + OW / 2 - 10, SY + OH + 130, FS['label'], COL['ink'], True, 'CENTER', 'CENTER')

# notes
ny = 1250
C.multiline(['Each cell gives out its drain wave. Both cells: the same drift current (0.5 of the threshold) and the same',
             'clock (0.060 of the rest density, 16.4 mV on the top gate). Drain-side S gates held at 0.',
             'The model is of single cells: the ports are the difference and the sum of the two drain phasors,',
             'and output cells are fed through ideal links. No wiring is designed.'],
            90, ny, FS['small'], COL['ink'], False, 'LEFT', 1.3)

# ------------------------------------------------------------------ (b) truth table
yb = 1560
C.panel_letter('b', 60, yb, 'Truth table and what the ports carry (final design, first code, no noise)')
F = D['first']
ZA = [complex(*z) for z in F['ZA']]; ZB = [complex(*z) for z in F['ZB']]
bA, bB = D['bitsA'], D['bitsB']


def port_mean(a, b, fn):
    vals = [fn(ZA[k], ZB[k]) for k in range(1, 17) if bA[k] == a and bB[k] == b]
    return sum(vals) / len(vals)


cols = [(150, 'a'), (330, 'b'), (720, '|difference port|'), (1170, 'sum port: ones'), (1560, 'SUM'), (1820, 'CARRY'), (2080, 'OR')]
hy = yb + 130
for x, s in cols:
    text(s, x, hy, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
line([(70, hy + 40), (2330, hy + 40)], LW['thin'], COL['mid'])
line([(1400, hy - 36), (1400, hy + 40 + 4 * 72 + 8)], LW['thin'], COL['mid'])
for i, (a, b) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))):
    y = hy + 40 + 46 + i * 72
    C.bit_chip(150, y, a, w=100, h=54)
    C.bit_chip(330, y, b, w=100, h=54)
    zd = abs(port_mean(a, b, lambda p, q: p - q))
    text('%.3f' % zd if zd > 0.01 else '< 0.001', 720, y, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
    text('%d' % (a + b), 1170, y, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
    for x, v in ((1560, a ^ b), (1820, a & b), (2080, a | b)):
        C.bit_chip(x, y, v, w=100, h=54)
S2 = D['second']                                  # the same slots in the second code, read from the data file
d2 = [abs(complex(*p) - complex(*q)) for k, (p, q) in enumerate(zip(S2['ZA'], S2['ZB'])) if k > 0 and bA[k] != bB[k]]
text('Port size in units of the rest density at the read end (10.60 ps), first code; second code %.3f.' % (sum(d2) / len(d2)),
     90, hy + 40 + 4 * 72 + 50, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
C.finish('F6')
