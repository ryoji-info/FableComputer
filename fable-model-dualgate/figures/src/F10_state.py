# F10 - Programmable state: (a) the program bit of the gate G = MAJ(a, b, P); (b) the accumulator a <- a XOR b with a
# register cell under a continuous pump. Cell symbols as in F8 (key in F4(a)).
# Circuits verified in the study's job maker ha_jobs.py (see FIGURES.md, section F10):
#   (a) pg_row / PG_C: cells a, b, P (level 0), G (level 1), followers (levels 2, 3); links 10 dB, 270 deg (ha_run default);
#       mode 'alt': P TRUE in even slots, FALSE in odd slots; (a, b) = S4[(j // 2) % 4]. Depth 0.140695.
#   (b) ac_row / AC_LK and the 'r11x' block: cells L (register, CONTINUOUS pump at 0.155505, job key cw = [0]), b, T, F
#       (level 0), AND = MAJ(L, b, F), OR = MAJ(L, b, T), F2 (level 1), XOR = MAJ(OR, NOT AND, F2) and C1 (level 2), S1 (level 3);
#       links L -> AND and L -> OR 8.5 dB, write link XOR -> L 4 dB at 270 deg, AND -> XOR 450 deg (NOT), all others 10 dB;
#       gated cells at 0.140695; the 24-slot sequence of b and the start value from the noise-free row.
# The strips are logic and arithmetic on the job file's sequences (fc5_data.PG_STRIP, ACC_B, ACC_AFTER), not runs.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc5_common as C
import fc5_data as D
from fc5_common import COL, FS, LW, text, line, arrow, rect

Wd, Hd = 2400, 2880
C.new_scene(Wd, Hd)
GW, GH = 240, 150


def cell(x, y, lab, sub=None, pumped=True):
    return C.cell_glyph(x, y, GW, GH, lab, sub, size=FS['label'], pumped=pumped)


def port(c, k):
    return (c['x'], c['y'] + GH / 2 + k * 36)


def link(src, dst, xch, color=COL['ink'], width=LW['line'], start=None):
    s = start or src['out']
    C.arrow_path([s, (xch, s[1]), (xch, dst[1]), dst], width, color, head=22)


def dot(p):
    C.circle(p[0], p[1], 10, COL['ink'], z=3)


def chip(x, y, val, w, h=56, size=FS['small'], short=False):
    c = COL['true'] if val else COL['false']
    rect(x - w / 2, y - h / 2, w, h, c, z=1.0, r=10)
    s = ('T' if val else 'F') if short else ('TRUE' if val else 'FALSE')
    text(s, x, y + 1, size, COL['ink'] if val else COL['white'], True, 'CENTER', 'CENTER', z=6)


# ============================================================ (a) the program bit
C.panel_letter('a', 70, 40, 'The program bit: one gate is an AND or an OR')
ca = cell(130, 150, 'a', 'input')
cb = cell(130, 340, 'b', 'input')
cP = cell(130, 530, 'P', 'program bit')
cG = cell(760, 340, 'G', 'gate cell')
cf1 = cell(1260, 340, 'f1', 'follower')
cf2 = cell(1760, 340, 'f2', 'follower')
link(ca, port(cG, -1), 520)
link(cb, port(cG, 0), 560)
link(cP, port(cG, +1), 520, width=LW['thick'])
C.arrow_path([cG['out'], (cf1['x'], cG['out'][1])], LW['line'], COL['ink'], head=22)
C.arrow_path([cf1['out'], (cf2['x'], cf1['out'][1])], LW['line'], COL['ink'], head=22)
C.arrow_path([cf2['out'], (cf2['x'] + GW + 120, cf2['out'][1])], LW['line'], COL['ink'], head=22)
text('G = MAJ(a, b, P)', cG['x'] + GW / 2, cG['y'] + GH + 60, FS['label'], COL['ink'], True, 'CENTER', 'CENTER')
text('links 10 dB, 270°; all cells gated at 0.1407', 1500, 590, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')
text('P is driven like any input, in every slot', 1500, 650, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')
# strip: the first 8 slots of the mode in which P switches in every slot (logic, not a run)
sx0, sw = 620, 210
ys = {'slot': 770, 'P': 845, 'a': 920, 'b': 995, 'fn': 1070, 'G': 1145}
labs = {'slot': 'slot', 'P': 'program bit P', 'a': 'input a', 'b': 'input b', 'fn': 'P selects', 'G': 'G must be'}
for k, y in ys.items():
    text(labs[k], sx0 - 40, y, FS['small'], COL['ink'], k in ('fn', 'G'), 'RIGHT', 'CENTER')
for (j, P, a, b, g) in D.PG_STRIP:
    x = sx0 + sw * (j + 0.5)
    text('%d' % j, x, ys['slot'], FS['small'], COL['mid'], False, 'CENTER', 'CENTER')
    chip(x, ys['P'], P, 180)
    chip(x, ys['a'], a, 180)
    chip(x, ys['b'], b, 180)
    text('OR' if P else 'AND', x, ys['fn'], FS['label'], COL['ink'], True, 'CENTER', 'CENTER')
    chip(x, ys['G'], g, 180)
line([(sx0, ys['slot'] + 35), (sx0 + 8 * sw, ys['slot'] + 35)], LW['thin'], COL['mid'])
line([(sx0, ys['fn'] - 37), (sx0 + 8 * sw, ys['fn'] - 37)], LW['thin'], COL['light'])
text('first code, large batch: 0 wrong of 512 slots per mode and noise level (thermal, twice thermal), also in the first slot after every switch',
     1200, 1235, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
text('second code, written blind (P switching every slot): 0 wrong of 128 with thermal and 0 of 128 with twice thermal noise',
     1200, 1295, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
line([(70, 1355), (2330, 1355)], LW['thin'], COL['light'], z=0.3)

# ============================================================ (b) the accumulator
C.panel_letter('b', 70, 1390, 'The accumulator a \u2190 a XOR b with a register cell')
X0, X1, X2, X3 = 130, 760, 1300, 1840
cT = cell(X0, 1590, 'T', 'const TRUE')
cL = cell(X0, 1790, 'L', 'register cell', pumped=False)
cb2 = cell(X0, 1990, 'b', 'input')
cF = cell(X0, 2190, 'F', 'const FALSE')
cOR = cell(X1, 1680, 'OR')
cAND = cell(X1, 1990, 'AND')
cF2 = cell(X1, 2210, 'F2', 'const FALSE')
cXOR = cell(X2, 1790, 'XOR', 'SUM gate')
cC1 = cell(X2, 1990, 'C1', 'follower')
cS1 = cell(X3, 1790, 'S1', 'follower')
# the register cell's pump: always on (no window) - a double ring and words
mx, my = cL['x'] + 55, cL['y']
C.pump_mark(mx, my, 30)
C.ring(mx, my, 40, LW['thin'] + 1, COL['pump'], z=1.4)
text('always on', mx + 52, my - 27, FS['small'], COL['pump'], True, 'LEFT', 'CENTER')
# level 0 -> 1
link(cT, port(cOR, -1), 450)
yL = cL['out'][1]
C.line([cL['out'], (600, yL)], LW['line'], COL['ink'])
dot((600, yL))
link(cL, port(cOR, 0), 600, start=(600, yL))
link(cL, port(cAND, -1), 600, start=(600, yL))
text('8.5 dB', 485, yL - 35, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
link(cb2, port(cOR, +1), 660)
link(cb2, port(cAND, 0), 660)
dot((660, cb2['out'][1]))
link(cF, port(cAND, +1), 700, COL['false'], LW['thick'])
# level 1 -> 2
link(cOR, port(cXOR, -1), 1100)
yA = cAND['out'][1]
C.arrow_path([cAND['out'], (cC1['x'], yA)], LW['line'], COL['ink'], head=22)
dot((1050, yA))
C.arrow_path([(1050, yA), (1150, yA), (1150, port(cXOR, 0)[1]), port(cXOR, 0)], LW['thick'] + 2, COL['ink'], head=26)
link(cF2, port(cXOR, +1), 1220, COL['false'], LW['thick'])
text('NOT', 1135, yA - 120, FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
text('450°', 1135, yA - 62, FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
# level 2 -> 3, outputs, write link
yX = cXOR['out'][1]
C.arrow_path([cXOR['out'], (cS1['x'], yX)], LW['line'], COL['ink'], head=22)
dot((1600, yX))
yloop = 1525
C.arrow_path([(1600, yX), (1600, yloop), (80, yloop), (80, yL), (cL['x'], yL)], LW['thick'], COL['ink'], head=24)
text('write link: 4 dB, 270° (the new value goes back into the register cell)', 840, yloop - 38, FS['small'], COL['ink'], True,
     'CENTER', 'CENTER')
C.arrow_path([cS1['out'], (cS1['x'] + GW + 90, yX)], LW['line'], COL['ink'], head=22)
text('SUM', cS1['x'] + GW + 105, yX, FS['body'], COL['ink'], True, 'LEFT', 'CENTER')
C.arrow_path([cC1['out'], (cC1['x'] + GW + 90, cC1['out'][1])], LW['line'], COL['ink'], head=22)
text('CARRY (side output)', cC1['x'] + GW + 105, cC1['out'][1], FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('register cell pumped continuously at 0.1555; all other cells gated at 0.1407; other links 10 dB, 270°',
     1200, 2420, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')
# strip: the 24-slot sequence of b and the value the register must hold after each slot (arithmetic, not a run)
sx0, sw = 620, 70.5
yn, yb_, yr = 2505, 2575, 2650
text('slot', sx0 - 30, yn, FS['small'], COL['ink'], False, 'RIGHT', 'CENTER')
text('input b', sx0 - 30, yb_, FS['small'], COL['ink'], False, 'RIGHT', 'CENTER')
text('register after slot', sx0 - 30, yr, FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
for j, (bb, av) in enumerate(zip(D.ACC_B, D.ACC_AFTER)):
    x = sx0 + sw * (j + 0.5)
    if j % 2 == 0 or j == 23:        # slots counted from 0, as in panel (a) and in the job files (round 3)
        text('%d' % j, x, yn, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')
    chip(x, yb_, bb > 0, 62, short=True)
    chip(x, yr, av, 62, short=True)
text('start: register TRUE \u00b7 T = TRUE, F = FALSE \u00b7 b TRUE turns the register over, b FALSE keeps it', 1200, 2725,
     FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
text('first code, large batch: thermal noise, 0 wrong of 768 register reads and 0 of 736 updates; twice thermal, 15 of 736 updates wrong',
     1200, 2800, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
C.finish('F10')
