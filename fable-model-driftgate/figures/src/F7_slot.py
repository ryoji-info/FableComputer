# F7 - The slot: the clock burst, the gate levels with their switching edge after the burst, the read period; the drain waves
# of the two arms and the two port waves over seven slots.
# Source: gain/r3/traces_D1.npz (first code, final design, noise-free pair and a thermal pair, slots 3 to 9 of the 17-slot row;
# figdata_README.md), through fc6_data.json (every 4th stored sample = 25 per carrier period). Slot timing from
# gain/code/ha/ha_engine.py window (on 0 .. 0.8 S, raised-cosine edges of 4 units) and g3_row.py (edge E6 centred 54.0 units
# after the slot start, 6 units wide); read period = one carrier period ending at t_r = 42.864 (design3.json).
# Time unit 0.24735 ps (BRIEF3 4.2). Data figure: every curve is a stored trace, nothing is drawn by hand except the bands.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc6_common as C
from fc6_common import COL, FS, LW, text, rtext, line, arrow, rect

D = C.load_data()
T = D['traces']
TU = 0.24735                                   # ps per time unit
S, Tset, TR = T['slot'], T['Tset'], T['t_r']
TC = 1.0 / 0.247350
J0 = 3                                         # first stored slot
t = T['t']
tp = [(x - Tset - J0 * S) * TU for x in t]     # ps from the start of slot 3
Wd, Hd = 2400, 2800
C.new_scene(Wd, Hd)
bA, bB = D['bitsA'], D['bitsB']
X0, XW = 330, 1940


def colour_of(s):
    return COL['bit1'] if s > 0.1 else COL['bit0']


def trace(ch, xs, ys, cols, width=LW['thin'] + 1, z=2.5, keep=None):
    """polyline split where the colour changes; keep(x) limits the x range."""
    seg, cur_c = [], None
    for x, y, c in zip(xs, ys, cols):
        if keep and not keep(x):
            continue
        if c != cur_c and seg:
            seg.append(ch.P(x, y)); line(seg, width, cur_c, z); seg = []
        cur_c = c
        seg.append(ch.P(x, y))
    if len(seg) > 1:
        line(seg, width, cur_c, z)


def bands(ch, slots, ps0):
    """read period (grey band) and the switching edge (hatched light band) in each slot; slot lines."""
    for j in slots:
        s0 = ps0(j)
        r0, r1 = s0 + (TR - TC) * TU, s0 + TR * TU
        if ch.xr[0] <= r0 and r1 <= ch.xr[1]:
            rect(ch.X(r0), ch.y0, ch.X(r1) - ch.X(r0), ch.h, '#E4E4E4', z=0.05)
        e0, e1 = s0 + 51.0 * TU, s0 + 57.0 * TU
        e0, e1 = max(e0, ch.xr[0]), min(e1, ch.xr[1])
        if e1 > e0:
            rect(ch.X(e0), ch.y0, ch.X(e1) - ch.X(e0), ch.h, '#F3EEDD', z=0.04)
        if ch.xr[0] < s0 < ch.xr[1]:
            line([(ch.X(s0), ch.y0), (ch.X(s0), ch.y0 + ch.h)], LW['thin'], COL['mid'], z=0.2)


def row_label(ch, s, sub=None):
    text(s, ch.x0 - 30, ch.y0 + ch.h / 2 - (22 if sub else 0), FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
    if sub:
        text(sub, ch.x0 - 30, ch.y0 + ch.h / 2 + 34, FS['small'], COL['mid'], False, 'RIGHT', 'CENTER')


def frame(ch):
    line([(ch.x0, ch.y0 + ch.h / 2), (ch.x0 + ch.w, ch.y0 + ch.h / 2)], LW['thin'], COL['light'], z=0.3)
    line([(ch.x0, ch.y0), (ch.x0, ch.y0 + ch.h)], LW['thin'], COL['ink'], z=2.0)


# ------------------------------------------------------------------ (a) one slot, stretched
C.panel_letter('a', 60, 40, 'One slot (slot with a = 1, b = 0), stretched')
JZ = 4                                          # the slot shown
pz0 = (JZ - J0) * S * TU
xr = (pz0 - 0.4, pz0 + S * TU + 0.4)
keep = lambda x: xr[0] <= x <= xr[1]
ya = 240
rows_a = [('clock', 'top gate', 150, (-0.075, 0.075)), ('levels', 'S gates', 170, (-0.3, 0.5)),
          ('yA', None, 230, (-0.5, 0.55)), ('yB', None, 230, (-0.5, 0.55))]
cha = {}
y = ya
for key, sub, h, yr in rows_a:
    cha[key] = C.Chart(X0, y, XW, h, xr, yr)
    y += h + 36
for key, ch in cha.items():
    bands(ch, [JZ, JZ + 1], lambda j: (j - J0) * S * TU)
    frame(ch)
ch = cha['clock']; row_label(ch, 'clock', 'top gate')
trace(ch, tp, T['clock'], [COL['clock']] * len(tp), keep=keep)
ch = cha['levels']; row_label(ch, 'bit levels', 'source-side')
trace(ch, tp, T['sA_nf'], [COL['ink']] * len(tp), width=LW['line'], keep=keep)
C.dashed_path([ch.P(x, v) for x, v in zip(tp, T['sB_nf']) if keep(x)], LW['line'], COL['mid'], z=2.6)
text('arm A: +0.40 (bit 1), then \u22120.20', ch.X(pz0 + 0.3), ch.Y(0.40) - 30, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('arm B (dashed): \u22120.20 (bit 0)', ch.X(pz0 + 0.3), ch.Y(-0.20) - 30, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
for key, lab, arr in (('yA', 'drain wave', 'yA_nf'), ('yB', 'drain wave', 'yB_nf')):
    ch = cha[key]
    row_label(ch, 'arm %s' % key[1], lab)
    trace(ch, tp, T[arr], [colour_of(s) for s in T['s%s_nf' % key[1]]], keep=keep)
# timing marks under (a)
ch = cha['yB']
yb_ax = ch.y0 + ch.h + 10
for v in range(0, 16, 2):
    if keep(pz0 + v):
        line([(ch.X(pz0 + v), yb_ax), (ch.X(pz0 + v), yb_ax + 14)], LW['thin'], COL['ink'])
        text('%d' % v, ch.X(pz0 + v), yb_ax + 22, FS['small'], COL['ink'], False, 'CENTER', 'TOP')
text('time after the slot start (ps)', X0 + XW / 2, yb_ax + 90, FS['label'], COL['ink'], False, 'CENTER', 'TOP')
# annotations of the timing (above the clock row)
ch = cha['clock']
ann_y = ch.y0 - 46
w_on = 46.864 * TU
arrow((ch.X(pz0) + 4, ann_y), (ch.X(pz0 + w_on) - 4, ann_y), LW['thin'], COL['clock'], head=18, both=True)
text('clock window: %.2f ps (0.8 of the %.2f-ps slot)' % (w_on, S * TU), ch.X(pz0 + w_on / 2), ann_y - 34, FS['small'], COL['clock'], True, 'CENTER', 'CENTER')
xr0 = ch.X(pz0 + TR * TU)
ex = ch.X(pz0 + 54.0 * TU)
text('switching edge', ex, ann_y - 34, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
text('%.1f ps wide' % (6 * TU), ex, ann_y + 12, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')
# legend line under the time axis of (a)
ly = yb_ax + 170
rect(X0, ly - 22, 60, 44, '#E4E4E4', z=0.05)
text('read period: one carrier period (1 ps) ending %.2f ps after the slot start' % (TR * TU), X0 + 80, ly, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
rect(X0, ly + 50, 60, 44, '#F3EEDD', z=0.05)
text('switching edge of the bit level, after the window has closed', X0 + 80, ly + 72, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')

# ------------------------------------------------------------------ (b) seven slots
yb = ly + 170
C.panel_letter('b', 60, yb, 'Seven slots: the two arms and the two ports (no noise; grey: thermal noise)')
xr = (0.0, 7 * S * TU)
rows_b = [('bits', 70, None), ('yA', 150, (-0.5, 0.55)), ('yB', 150, (-0.5, 0.55)),
          ('diff', 170, (-0.62, 0.62)), ('sum', 200, (-0.95, 1.0))]
chb = {}
y = yb + 130
for key, h, yr in rows_b:
    chb[key] = C.Chart(X0, y, XW, h, xr, yr or (0, 1))
    y += h + 30
for key in ('yA', 'yB', 'diff', 'sum'):
    ch = chb[key]
    bands(ch, range(J0, J0 + 7), lambda j: (j - J0) * S * TU)
    frame(ch)
ch = chb['bits']
text('a, b', ch.x0 - 30, ch.y0 + ch.h / 2, FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
for j in range(J0, J0 + 7):
    xc = ch.X((j - J0 + 0.5) * S * TU)
    C.bit_chip(xc - 58, ch.y0 + ch.h / 2, bA[j], w=96, h=56)
    C.bit_chip(xc + 58, ch.y0 + ch.h / 2, bB[j], w=96, h=56)
ch = chb['yA']; row_label(ch, 'arm A'); trace(ch, tp, T['yA_nf'], [colour_of(s) for s in T['sA_nf']], width=LW['thin'])
ch = chb['yB']; row_label(ch, 'arm B'); trace(ch, tp, T['yB_nf'], [colour_of(s) for s in T['sB_nf']], width=LW['thin'])
ch = chb['diff']; row_label(ch, 'difference', 'port: SUM')
trace(ch, tp, T['diff_th'], ['#C8C8C8'] * len(tp), width=LW['thin'], z=2.2)
trace(ch, tp, T['diff_nf'], [COL['ink']] * len(tp), width=LW['thin'], z=2.5)
ch = chb['sum']; row_label(ch, 'sum port:', 'CARRY, OR')
trace(ch, tp, T['sum_th'], ['#C8C8C8'] * len(tp), width=LW['thin'], z=2.2)
trace(ch, tp, T['sum_nf'], [COL['ink']] * len(tp), width=LW['thin'], z=2.5)
yax = ch.y0 + ch.h + 10
for v in range(0, 101, 10):
    line([(ch.X(v), yax), (ch.X(v), yax + 14)], LW['thin'], COL['ink'])
    text('%d' % v, ch.X(v), yax + 22, FS['small'], COL['ink'], False, 'CENTER', 'TOP')
text('time from the start of slot 3 of the 17-slot row (ps)', X0 + XW / 2, yax + 90, FS['label'], COL['ink'], False, 'CENTER', 'TOP')
text('Drain waves in amber while the bit of that arm is 1, in teal while it is 0. Vertical scales: density in units of the rest',
     X0 - 270, yax + 200, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
text('density; arm waves \u00b10.5, ports \u00b10.6 and \u00b11.0. First code, final design, stored traces; ports are ideal sums.',
     X0 - 270, yax + 260, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
C.finish('F7')
