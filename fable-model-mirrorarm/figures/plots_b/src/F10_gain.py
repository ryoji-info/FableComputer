# F10 - Where a chain gets its gain.
# (a) closed pumped cells: left, both codes, growth rate of a small 1-THz wave and largest gain of one slot under the two drift laws;
#     right, the best closed cell of the gain study and three cells of its independent checker (programs of their own, graphene's own law):
#     rate against the largest speed of the fluid, and what is left with the next gate attached or at shorter friction times.
# (b) a row of eight arms with seven electrical stages: wrong bits against the normalised gain of the stage (gain study and checker).
# (c) what the stage needs against what published electronics give (arithmetic).
# Data: fc7_data.json, F10.  Labels of the study: run_B, cell_W, law_G_cell (closed cells); B80, D5, F84 (checker's cells); E85 (best cell).
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc7_common as C
from fc7_common import COL, FS, LW, text, line, ptext, rect

D = C.load_data()['F10']
Wd, Hd = 2400, 3110
C.new_scene(Wd, Hd)
SM = FS['small']
C1, C2, G1 = COL['code1'], COL['code2'], COL['one']
INK, MID = COL['ink'], COL['mid']

# =================================================================== (a) left: both codes
C.panel_letter('a', 60, 36, 'Closed pumped cells: does a small 1-THz wave grow?')
XL, WL, YA = 250, 870, 392
text('Both codes, friction time 0.85 ps', 60, 122, SM, INK, True, 'LEFT', 'TOP')
C.mark(76, 212, 'circle', 1); C.mark(120, 212, 'circle', 2)
text('model\u2019s drift law', 150, 212, SM, INK, False, 'LEFT', 'CENTER')
C.mark(76, 270, 'diamond', 1); C.mark(120, 270, 'diamond', 2)
text('graphene\u2019s own drift law', 150, 270, SM, INK, False, 'LEFT', 'CENTER')
line([(60, 328), (136, 328)], 6, COL['light'], z=1.3)
text('without the pump', 150, 328, SM, INK, False, 'LEFT', 'CENTER')
text('filled: first code,', 770, 212, SM, INK, False, 'LEFT', 'CENTER')
text('open: second code', 770, 270, SM, INK, False, 'LEFT', 'CENTER')
cells = ('run_B', 'cell_W', 'law_G_cell')
rows = {(r['cell'], r['law']): r for r in D['a_codes']['rows']}
c1 = C.Chart(XL, YA, WL, 420, (0, 3), (-0.85, 0.25))
c1.frame([], [-0.8, -0.6, -0.4, -0.2, 0.0, 0.2], None, 'growth rate (1/ps)', yfmt='%.1f', ylabel_dx=160)
c1.hline(0, INK, LW['line'])
ptext('onset', c1.X(3) - 12, c1.Y(0) - 32, SM, INK, True, 'RIGHT', 'CENTER')
c2 = C.Chart(XL, YA + 510, WL, 320, (0, 3), (0, 12))
c2.frame([], [0, 4, 8, 12], None, 'gain of one slot', yfmt='%g', ylabel_dx=160)
SC = {'run_B': '1', 'cell_W': '1', 'law_G_cell': '1'}          # rates at full voltages
SG = {'run_B': '1', 'cell_W': '0.9', 'law_G_cell': '1'}        # largest voltages with a one-slot run
for i, c in enumerate(cells):
    xc = i + 0.5
    for ch, v in ((c1, D['a_codes']['free'][c]), (c2, rows[c, 'G']['first']['gains']['0'][0])):
        line([(ch.X(xc - 0.40), ch.Y(v)), (ch.X(xc + 0.40), ch.Y(v))], 6, COL['light'], z=1.3)
    for law, shape, o0 in (('M', 'circle', -0.27), ('G', 'diamond', 0.13)):
        r = rows[c, law]
        for code, key, o in ((1, 'first', 0.0), (2, 'second', 0.14)):
            if r[key] is None:
                continue
            C.mark(c1.X(xc + o0 + o), c1.Y(r[key]['rates'][SC[c]][0]), shape, code, r=16)
            C.mark(c2.X(xc + o0 + o), c2.Y(r[key]['gains'][SG[c]][0]), shape, code, r=16)
    for k, s in enumerate({'run_B': ('S gates', '6 nm away'), 'cell_W': ('S gates', '2.2 nm away'), 'law_G_cell': ('made for', 'graphene\u2019s law')}[c]):
        text(s, c2.X(xc), c2.y0 + c2.h + 18 + 54 * k, SM, INK, False, 'CENTER', 'TOP')
u = [rows['cell_W', 'M'][k]['rates']['1'][1] for k in ('first', 'second')]
assert all(q > 0.36 for q in u)
ptext('speed %.2f; %.2f (limit 0.36)' % tuple(u), c1.X(1.5), c1.Y(0.185), SM, MID, False, 'CENTER', 'CENTER')

# =================================================================== (a) right: one family of programs each
XR, WR = 1510, 820
line([(1215, 130), (1215, YA + 960)], LW['thin'], COL['light'], z=0.4)
text('Gain study and its checker (own programs, not the', 1255, 122, SM, INK, True, 'LEFT', 'TOP')
text('two codes): best cells found for graphene\u2019s law', 1255, 178, SM, INK, True, 'LEFT', 'TOP')
c3 = C.Chart(XR, YA, WR, 420, (0.338, 0.388), (-0.06, 0.12))
c3.frame([0.34, 0.35, 0.36, 0.37, 0.38], [-0.05, 0.0, 0.05, 0.10], None, 'growth rate (1/ps)', xfmt='%.2f', yfmt='%.2f', ylabel_dx=190)
c3.hline(0, INK, LW['line'])
c3.vline(0.36, INK, LW['line'])
text('largest speed of the fluid (Fermi velocity 0.429)', c3.x0 + c3.w / 2 - 20, c3.y0 + c3.h + 76, SM, INK, False, 'CENTER', 'TOP')
ptext('speed limit', c3.X(0.36) - 14, c3.y0 + 24, SM, INK, True, 'RIGHT', 'CENTER')
ptext('onset', c3.x0 + 14, c3.Y(0) - 32, SM, INK, True, 'LEFT', 'CENTER')
ptext('voltages', c3.X(0.388) - 6, c3.Y(-0.024), SM, MID, False, 'RIGHT', 'CENTER')
ptext('\u00d7 0.95, 1, 1.05', c3.X(0.388) - 6, c3.Y(-0.024) + 54, SM, MID, False, 'RIGHT', 'CENTER')
CK = D['a_checker']['cells']
SH = {'B80': 'triangle', 'D5': 'square', 'F84': 'diamond'}
FINE = {'B80': '126', 'D5': '168', 'F84': '168'}
for c in ('B80', 'D5', 'F84'):
    fd = CK[c]['finite_differences'][FINE[c]]
    pts = [fd[s] for s in ('0.95', '1', '1.05')]
    c3.series([p[1] for p in pts], [p[0] for p in pts], G1, LW['thin'], z=2.2)
    for p in pts:
        C.mark(c3.X(p[1]), c3.Y(p[0]), SH[c], 0, r=13)
    el = CK[c]['elements'][{'B80': 'elements 8-9-2, degree 5 (5152 steps)', 'D5': 'elements 8-12-2, degree 5 (7312 steps)',
                            'F84': 'elements 12-14-3, degree 5 (13072 steps)'}[c]]
    pts = [el[s] for s in ('0.95', '1')]
    c3.series([p[1] for p in pts], [p[0] for p in pts], G1, LW['thin'], dash=True, z=2.2)
    for p in pts:
        C.mark(c3.X(p[1]), c3.Y(p[0]), SH[c], -1, r=13, z=3.22)      # a little above the gain study's open marks: one of them lies half under the open square
B = D['a_gain_study_best']['runs']
for k, code in (('gcell.py 105 cells', 1), ('gfast.py 126 cells', 2)):
    pts = [B[k][s] for s in ('0.95', '1')]
    c3.series([p[1] for p in pts], [p[0] for p in pts], INK, LW['thin'], dash=(code == 2), z=2.2)
    for p in pts:
        C.mark(c3.X(p[1]), c3.Y(p[0]), 'circle', code, r=13, color=INK)
# legend of the right half: filled and open are the two programs of each
lx, ly = 1255, 270
C.mark(lx + 14, ly, 'circle', 1, r=13); C.mark(lx + 52, ly, 'circle', 2, r=13, color=INK)
text('gain study\u2019s cell', lx + 78, ly, SM, INK, False, 'LEFT', 'CENTER')
for k, c in enumerate(('B80', 'D5', 'F84')):
    C.mark(lx + 494 + 40 * k, ly, SH[c], 0, r=13)
text('checker\u2019s three cells', lx + 600, ly, SM, INK, False, 'LEFT', 'CENTER')
text('filled and open: the two programs of each', lx, ly + 58, SM, MID, False, 'LEFT', 'CENTER')

c4 = C.Chart(XR, YA + 580, WR, 250, (0, 4), (-1.0, 0.16))
c4.frame([], [-0.8, -0.4, 0.0], None, 'rate (1/ps)', yfmt='%.1f', ylabel_dx=190)
c4.hline(0, INK, LW['line'])
BF = D['a_gain_study_best']['friction']
colv = [lambda c: CK[c]['finite_differences'][FINE[c]]['1'][0], lambda c: CK[c]['next_gate_attached'][2],
        lambda c: CK[c].get('friction', {}).get('0.60'), lambda c: CK[c].get('friction', {}).get('0.40')]
best = [B['gfast.py 126 cells']['1'][0], None, BF['0.60'], BF['0.40']]
names = (('as above,', '0.85 ps'), ('next gate', 'attached'), ('friction time', '0.60 ps'), ('friction time', '0.40 ps'))
for i in range(4):
    xs = [i + 0.5 + o for o in (-0.27, -0.09, 0.09, 0.27)]
    if best[i] is not None:
        C.mark(c4.X(xs[0]), c4.Y(best[i]), 'circle', 1, r=13)
    for x, c in zip(xs[1:], ('B80', 'D5', 'F84')):
        v = colv[i](c)
        if v is not None:
            C.mark(c4.X(x), c4.Y(v), SH[c], 0, r=13)
    for k, s in enumerate(names[i]):
        text(s, c4.X(i + 0.5), c4.y0 + c4.h + 18 + 54 * k, SM, INK, False, 'CENTER', 'TOP')

# =================================================================== (b) the row of eight arms
yb = 1434
C.panel_letter('b', 60, yb, 'A chain of eight wall-read arms with seven electrical stages: wrong bits at its end')
text('Full simulation, thermal noise in every arm; gain study and its checker, not the two codes. The stage is ideal but for its noise.', 170, yb + 78,
     SM, MID, False, 'LEFT', 'TOP')
cases = D['b_cases']
XA, PW, GAP, RH = 500, 178, 60, 118
gp, gn = (0.80, 0.85, 0.90, 1.00, 1.50), (0.60, 0.65, 0.70, 0.75, 0.80)
xs = {('plain', g): XA + PW * (k + 0.5) for k, g in enumerate(gp)}
xs.update({('not', g): XA + PW * (5.5 + k) + GAP for k, g in enumerate(gn)})
y0 = yb + 176
text('plain stage', XA + 2.5 * PW, y0, SM, INK, True, 'CENTER', 'CENTER')
text('stage with a NOT', XA + 7.5 * PW + GAP, y0, SM, INK, True, 'CENTER', 'CENTER')
text('gain g of the stage', 60, y0 + 62, SM, INK, False, 'LEFT', 'CENTER')
for (st, g), x in xs.items():
    text('%.2f' % g, x, y0 + 62, SM, INK, False, 'CENTER', 'CENTER')
for xa in (XA, XA + 5 * PW + GAP):
    line([(xa + 6, y0 + 98), (xa + 5 * PW - 6, y0 + 98)], LW['thin'], INK, z=1.0)
lines_ = (('gain study', 0.85, ('gain study,', '0.85 ps')), ('checker', 0.85, ('checker, 0.85 ps', '')), ('checker, unequal arms', 0.85, ('checker, arms with', 'lengths 2 % off')),
          ('gain study', 0.40, ('gain study,', '0.40 ps')), ('checker', 0.40, ('checker, 0.40 ps', '')))
left = []
for k, (prog, tau, nm) in enumerate(lines_):
    y = y0 + 150 + RH * k
    if nm[1]:
        text(nm[0], 60, y, SM, INK, False, 'LEFT', 'CENTER'); text(nm[1], 60, y + 54, SM, INK, False, 'LEFT', 'CENTER')
    else:
        text(nm[0], 60, y + 22, SM, INK, False, 'LEFT', 'CENTER')
    for (st, g), x in xs.items():
        cs = [c for c in cases if c['program'] == prog and c['tau'] == tau and c['stage'] == st and abs(c['g'] - g) < 1e-9]
        if not cs:
            continue
        cs.sort(key=lambda c: -c['noise'])
        c = cs[0]
        left += cs[1:]
        assert c['lost'] == 0
        s = '%d' % c['wrong'] if (c['slots'] == 1024 or c['wrong'] == 0) else '%d/%d' % (c['wrong'], c['slots'])
        bad = c['wrong'] > 0
        rect(x - 84, y - 32, 168, 64, INK if bad else COL['white'], z=1.0, r=10)
        if not bad:
            line(C.rect_pts(x - 84, y - 32, 168, 64, 10), LW['thin'], COL['light'], z=1.1, closed=True, check=False)
        C.cover(x - 84, y - 32, x + 84, y + 32)
        text(s, x, y, SM, COL['white'] if bad else INK, bad, 'CENTER', 'CENTER')
        text('noise %d' % c['noise'], x, y + 56, SM, MID, False, 'CENTER', 'CENTER')
assert sorted((c['stage'], c['g'], c['noise'], c['wrong']) for c in left) == [('not', 0.65, 0.0, 0), ('plain', 0.8, 0.0, 13)]
ye = y0 + 150 + RH * len(lines_)
text('Counts of 1,024 slots (checker\u2019s unequal arms: 768) unless said; noise of the stage in units of the arm\u2019s read noise. Without any noise',
     60, ye - 4, SM, MID, False, 'LEFT', 'CENTER')
text('of the stage: 13 wrong at g = 0.80 (plain), 0 at 0.65 (NOT). 64 arms with plain stages need g = 1.0 (worked out from one arm).', 60, ye + 54, SM, MID, False, 'LEFT', 'CENTER')

# =================================================================== (c) the stage against published electronics
yc = 2462
C.panel_letter('c', 60, yc, 'What the stage needs, and what published electronics give')
text('Arithmetic from published devices; no circuit was simulated.', 170, yc + 78, SM, MID, False, 'LEFT', 'TOP')
T = D['c_typed']
yt = yc + 184
DR = 44                                         # the rows under the headings stand lower by this: room for the grey line of the middle block
BHH = 34


def hbar(x, y, w0, w1, label, num, dark=INK):
    """a bar that is dark up to w0 and pale from there to w1 (px), with a label above and the numbers at its end"""
    text(label, x, y - 36, SM, INK, False, 'LEFT', 'CENTER')
    if w1 > w0:
        rect(x, y - 4, w1, BHH, COL['light'], z=1.4)
    rect(x, y - 4, w0, BHH, dark, z=1.5)
    text(num, x + max(w0, w1) + 18, y + 13, SM, INK, True, 'LEFT', 'CENTER')


# time
x = 60
text('Time from the read to the next', x, yt, SM, INK, True, 'LEFT', 'CENTER')
text('levels', x, yt + 56, SM, INK, True, 'LEFT', 'CENTER')
k = 400 / 26.0
assert abs(D['c']['time_free_ps'] - 2.01) < 1e-6 and T['published_time_ps'] == [9, 26]
hbar(x, yt + 168 + DR, 2.01 * k, 0, 'free in the slot of the arm', '2.0 ps')
hbar(x, yt + 288 + DR, 9 * k, 26 * k, 'published gates, 7 or 8 in a row', '9 to 26 ps')
# voltage gain
x = 880
text('Voltage gain from the detector to the', x, yt, SM, INK, True, 'LEFT', 'CENTER')
text('inner S gate, at g = 1', x, yt + 56, SM, INK, True, 'LEFT', 'CENTER')
# the arm and the two parts of a bar (round 2's physics check, Q6: the hot wave of the arm without strips, picked up by a loaded strip at each end;
# lower number: an ideal detector, 2/pi of the wave; upper number: a Schottky-diode mixer that loses 9.25 dB)
text('(wave of a wall-read arm)', x + C.advance('inner S gate, at g = 1 ', SM, True), yt + 56, SM, MID, False, 'LEFT', 'CENTER')
text('dark: ideal detector; whole bar: diode mixer', x, yt + 112, SM, MID, False, 'LEFT', 'CENTER')
k = 400 / 39.0
g85, g40 = T['voltage_gain']['0.85'], T['voltage_gain']['0.40']
hbar(x, yt + 168 + DR, g85[0] * k, g85[1] * k, 'needed at 0.85 ps', '%d to %d' % tuple(g85))
hbar(x, yt + 288 + DR, g40[0] * k, g40[1] * k, 'needed at 0.40 ps', '%d to %d' % tuple(g40))
# power: places on a logarithmic axis
x = 1700
import math
text('Power (logarithmic axis)', x, yt, SM, INK, True, 'LEFT', 'CENTER')
f = lambda W_: x + 50 + 540 * math.log10(W_ / 1e-6) / 7.0
p0, p1 = T['clock_power_uW']['0.85'][0] * 1e-6, T['clock_power_uW']['0.40'][1] * 1e-6
ya = yt + 262 + DR
line([(f(1e-6), ya), (f(1e1), ya)], LW['thin'], INK, z=1.2)
for v, s in ((1e-6, '1 \u00b5W'), (1e-3, '1 mW'), (1.0, '1 W')):
    line([(f(v), ya), (f(v), ya + 14)], LW['thin'], INK, z=1.2)
    text(s, f(v), ya + 20, SM, INK, False, 'CENTER', 'TOP')
rect(f(p0), ya - 40, f(p1) - f(p0), BHH, INK, z=1.5)
assert D['c']['stage_power_W'] == 1.0
C.mark(f(1.0), ya - 24, 'diamond', 1, r=18)
text('clock of one', x, ya - 198, SM, INK, False, 'LEFT', 'CENTER')
text('wall-read arm,', x, ya - 144, SM, INK, False, 'LEFT', 'CENTER')
text('%d to %d \u00b5W' % (round(p0 * 1e6), round(p1 * 1e6)), x, ya - 90, SM, INK, True, 'LEFT', 'CENTER')
text('one such stage,', f(1e1) + 30, ya - 144, SM, INK, False, 'RIGHT', 'CENTER')
text('about 1 W', f(1e1) + 30, ya - 90, SM, INK, True, 'RIGHT', 'CENTER')
assert D['c']['slot_with_stage_ps'] == [22, 38] and abs(D['c']['slot_ps'] - 14.49) < 1e-9
text('With such a stage between two arms a slot takes 22 to 38 ps in place of 14.49 ps.', 60, yt + 410, SM, MID, False, 'LEFT', 'CENTER')
C.finish('F10')
