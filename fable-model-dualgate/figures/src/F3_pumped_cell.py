# F3 - How a pumped cell decides. Pumped at twice its carrier, the cell rings in one of two phases half a period apart;
# a weak input chooses; the output is restored toward full size. The bit is the phase.
# Sources: ha_engine.py lines 116-131, 361-377 (pump 2 w0, P = +1 source end / -1 drain end), window() lines 134-144
# (on 0.8 slot, 4-unit edges), SLOT 58.58 units = 14.49 carrier periods (F0 = 0.24735), ha_run.py line 88 and RUNLOG R1
# (read: one carrier period ending 8 units before the window closes), RUNLOG R2/R3 (level = projection on the axis; sign).
# Growth and decay of the envelope, and all amplitudes, are schematic.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc5_common as C
from fc5_common import COL, FS, LW, text, line, arrow, wave, rect

Wd, Hd = 2400, 2770
C.new_scene(Wd, Hd, samples3d=True)
C.light3d()
# relative phase of pump and TRUE drive as in the code: TRUE drive sin(w0 t + 76.89 deg) at the clamp (ha_run.py line 62,
# axis 76.89 deg, stage15 report line 16) against the pump sin(2 w0 t) (ha_engine.py line 257). In the frame of the TRUE drive
# the pump is sin(2 w0 t' - 2 x 76.89 deg).
PUMPPH = -math.radians(2 * 76.8937)

# ------------------------------------------------------------ (a) the pump and the two phases
C.panel_letter('a', 70, 50, 'Pumped at twice its carrier, the cell has two phases')
# left (round 2): the shared 3D cell (fc5_common.cell3d) with the antiphase pump marks at its two S gates
c3 = C.cell3d(430, 360, 500, name='cell3d')
yl = c3['bbox'][3] + 40
for key, sg, lab in (('sg_src', +1, 'source end'), ('sg_drn', -1, 'drain end')):
    xg = c3[key][0]
    text(lab, xg, yl, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
    # round 3: an axis under each mark, so that the opposite sign of the two ends is seen at once
    wave(xg - 85, yl + 85, 170, 24, 2.0, sg, COL['pump'], LW['line'], axis=True)
    text('pump 2 THz', xg, yl + 150, FS['small'], COL['pump'], True, 'CENTER', 'CENTER')
    line([(xg, yl - 32), c3[key]], LW['thin'], COL['pump'], z=8)
    C.circle(c3[key][0], c3[key][1], 7, COL['pump'], z=8.1)
xmid = (c3['sg_src'][0] + c3['sg_drn'][0]) / 2
text('the two ends in antiphase:', xmid, yl + 215, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
text('one is up when the other is down', xmid, yl + 275, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')

# right: pump against the two possible rings
wx0, wx1 = 1180, 2300
per = (wx1 - wx0) / 2.0          # two carrier periods
yp, yt, yf = 260, 470, 650
for k in range(5):               # every half carrier period = one pump period
    xg = wx0 + k * per / 2
    C.dashed((xg, yp - 75), (xg, yf + 80), LW['thin'], COL['light'], 14, 10, z=0.3)
wave(wx0, yp, wx1 - wx0, 45, 4.0, +1, COL['pump'], LW['line'], phase0=PUMPPH, axis=True)
wave(wx0, yt, wx1 - wx0, 60, 2.0, +1, axis=True)
wave(wx0, yf, wx1 - wx0, 60, 2.0, -1, axis=True)
text('pump, 2 THz', wx0 - 30, yp, FS['label'], COL['pump'], True, 'RIGHT', 'CENTER')
text('TRUE (phase 0)', wx0 - 30, yt, FS['label'], COL['ink'], True, 'RIGHT', 'CENTER')
text('FALSE (phase \u03c0)', wx0 - 30, yf, FS['label'], COL['ink'], True, 'RIGHT', 'CENTER')
text('The pump repeats every half carrier period, so both rings fit it alike.', 1740, yf + 135,
     FS['label'], COL['ink'], False, 'CENTER', 'CENTER')

# ------------------------------------------------------------ (b) a weak input chooses
yb0 = 900
C.panel_letter('b', 70, yb0, 'A weak input chooses the phase; the ring grows to full size')
tx0, tx1 = 560, 2300
nper = 14.49                     # one slot in carrier periods
ppx = (tx1 - tx0) / 15.0         # px per carrier period (axis 0..15 periods)
ton = 0.8 * nper                 # window closes at 11.59 periods
edge = 4.0 * 0.24735             # 4 model units = 0.99 carrier periods


def window(tp):
    if tp < 0 or tp > ton:
        return 0.0
    if tp < edge:
        return 0.5 * (1 - math.cos(math.pi * tp / edge))
    if tp > ton - edge:
        return 0.5 * (1 + math.cos(math.pi * (tp - (ton - edge)) / edge))
    return 1.0


def grow(tp):                    # schematic envelope of the ring: grows after the window opens, decays after it closes
    if tp < 0:
        return 0.0
    if tp <= ton:
        g = 0.08 + 0.92 * math.tanh(max(0.0, tp - 0.3) / 2.2)
        return g * min(1.0, tp / edge)
    return (0.08 + 0.92 * math.tanh((ton - 0.3) / 2.2)) * math.exp(-(tp - ton) / 0.9)


def trace(y, amp, sign, color, envf, cyc=1.0, width=LW['wave'], tmax=15.0, ph=0.0):
    n = int(tmax * 64 * cyc)
    pts = []
    for k in range(n + 1):
        tp = tmax * k / n
        v = sign * amp * envf(tp) * math.sin(2 * math.pi * cyc * tp + ph)
        pts.append((tx0 + tp * ppx, y - v))
    line([(tx0, y), (tx0 + tmax * ppx, y)], LW['thin'], COL['light'], z=0.4)
    line(pts, width, color, z=2)


rows = {'pump': yb0 + 200, 'in1': yb0 + 400, 'out1': yb0 + 580, 'in2': yb0 + 820, 'out2': yb0 + 1000}
# window shading behind all traces
rect(tx0, yb0 + 120, ton * ppx, 990, '#F7EAF2', z=-1)
text('pump window: 0.8 of a slot', tx0 + ton * ppx / 2, yb0 + 140, FS['small'], COL['pump'], False, 'CENTER', 'CENTER')
trace(rows['pump'], 34, +1, COL['pump'], window, cyc=2.0, width=LW['thin'] + 1, ph=PUMPPH)
trace(rows['in1'], 16, +1, COL['true'], window)
trace(rows['out1'], 82, +1, COL['true'], grow)
trace(rows['in2'], 16, -1, COL['false'], window)
trace(rows['out2'], 82, -1, COL['false'], grow)
lx = tx0 - 30
text('pump', lx, rows['pump'], FS['label'], COL['pump'], True, 'RIGHT', 'CENTER')
text('weak input TRUE', lx, rows['in1'], FS['label'], COL['ink'], False, 'RIGHT', 'CENTER')
text('cell output', lx, rows['out1'] - 30, FS['label'], COL['ink'], False, 'RIGHT', 'CENTER')
text('TRUE', lx, rows['out1'] + 35, FS['label'], COL['ink'], True, 'RIGHT', 'CENTER')
text('weak input FALSE', lx, rows['in2'], FS['label'], COL['ink'], False, 'RIGHT', 'CENTER')
text('cell output', lx, rows['out2'] - 30, FS['label'], COL['ink'], False, 'RIGHT', 'CENTER')
text('FALSE', lx, rows['out2'] + 35, FS['label'], COL['ink'], True, 'RIGHT', 'CENTER')
# read interval: one carrier period ending 8 units (1.98 periods) before the window closes
r1 = ton - 8 * 0.24735
r0 = r1 - 1.0
for yy in (rows['out1'], rows['out2']):
    rect(tx0 + r0 * ppx, yy + 100, (r1 - r0) * ppx, 12, COL['ink'], z=3)
text('read', tx0 + (r0 + r1) / 2 * ppx, rows['out2'] + 150, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
# time axis
ty = yb0 + 1190
line([(tx0, ty), (tx1, ty)], LW['thin'], COL['mid'])
for k in range(0, 16, 1):
    xg = tx0 + k * ppx
    line([(xg, ty - (12 if k % 5 == 0 else 7)), (xg, ty + (12 if k % 5 == 0 else 7))], LW['thin'], COL['mid'])
    if k % 5 == 0:
        text('%d' % k, xg, ty + 48, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
xs = tx0 + nper * ppx
line([(xs, ty - 40), (xs, ty + 12)], LW['line'], COL['ink'])
text('end of slot (14.49)', xs + 50, ty - 70, FS['small'], COL['ink'], False, 'RIGHT', 'CENTER')
text('time in carrier periods (1 period = 1 ps)', (tx0 + tx1) / 2, ty + 110, FS['label'], COL['ink'], False, 'CENTER', 'CENTER')

# ------------------------------------------------------------ (c) the bit is the phase
yc0 = 2330
C.panel_letter('c', 70, yc0 - 90, 'The bit is the phase, read against the common clock')
cx, cy, R = 480, yc0 + 200, 170
# not enough room for a full phasor plane under the time axis: keep it compact
C.dashed((cx, cy - R), (cx, cy + R), LW['thin'], COL['mid'], 14, 10)
line([(cx - R - 60, cy), (cx + R + 60, cy)], LW['thin'], COL['mid'])
C.ring(cx, cy, R, LW['thin'], COL['light'], z=0.5)
arrow((cx, cy), (cx + R, cy), LW['thick'], COL['true'], head=28)
arrow((cx, cy), (cx - R, cy), LW['thick'], COL['false'], head=28)
text('TRUE', cx + R + 80, cy, FS['label'], COL['ink'], True, 'LEFT', 'CENTER')
text('FALSE', cx - R - 80, cy, FS['label'], COL['ink'], True, 'RIGHT', 'CENTER')
C.multiline(['Each output is read as one number: its size along the amplified axis.',
             'Positive reads TRUE, negative reads FALSE; one rule for every cell.',
             'The size is restored in every cell; only the phase carries the bit.'],
            1000, cy - 110, FS['label'], COL['ink'])
C.finish('F3')
