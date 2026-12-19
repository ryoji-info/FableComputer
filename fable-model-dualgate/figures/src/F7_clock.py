# F7 - The clock: pump windows of successive levels staggered by a third of a slot; a bit handed from level to level and
# restored at each; every input driven in every slot.
# Sources: ha_engine.py window() lines 134-144 (on 0.8 slot, 4-unit raised-cosine edges), SLOT 58.58 units = 14.49 ps,
# ha_run.py line 42 (window offset = level x slot/3) and line 88 / RUNLOG R1 (read: one carrier period ending 8 units before
# the window closes), report section 1 point 11 and section 20 (an undriven pumped cell fills with a full-size signal of
# random sign: every input must be driven in every slot). The bit pattern shown is an example (a chain of followers).
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc5_common as C
from fc5_common import COL, FS, LW, text, line, arrow, rect

Wd, Hd = 2400, 2070
C.new_scene(Wd, Hd)
UNIT = 1.0 / 58.58              # one model time unit as a fraction of a slot
EDGE = 4.0 * UNIT
ON = 0.8
READ1 = ON - 8.0 * UNIT         # read interval ends here (fraction of a slot after the window opens)
READ0 = READ1 - 4.0428 * UNIT   # one carrier period earlier

tx0, tx1, tmax = 470, 2330, 4.2
pps = (tx1 - tx0) / tmax        # px per slot


def X(t):
    return tx0 + t * pps


def window_shape(t0, ytop, h, n=10):
    pts = []
    for k in range(n + 1):           # rising edge
        u = k / n
        pts.append((X(t0 + EDGE * u), ytop + h - h * 0.5 * (1 - math.cos(math.pi * u))))
    for k in range(n + 1):           # falling edge
        u = k / n
        pts.append((X(t0 + ON - EDGE + EDGE * u), ytop + h - h * 0.5 * (1 + math.cos(math.pi * u))))
    return pts


def win(t0, ytop, h, val, label=True):
    pts = window_shape(t0, ytop, h)
    if val is None:
        C.poly(pts, '#D9D9D9', z=0.5)
    else:
        C.poly(pts, COL['true'] if val else COL['false'], z=0.5)
    line(pts, LW['line'], COL['pump'], z=1.0, closed=True)
    if label:
        s = '?' if val is None else ('TRUE' if val else 'FALSE')
        tc = COL['ink'] if (val is None or val) else COL['white']
        text(s, X(t0 + ON / 2), ytop + h / 2 + 2, FS['label'], tc, True, 'CENTER', 'CENTER')


# ------------------------------------------------------------ (a) staggered windows, a bit handed on
C.panel_letter('a', 70, 50, 'Pump windows of successive levels, a third of a slot apart')
bits = [True, False, False, True]
rh, h = 165, 100
y0 = 230
for lev in range(5):
    yt = y0 + lev * rh
    text('level %d' % lev, tx0 - 40, yt + h / 2 - 20, FS['label'], COL['ink'], True, 'RIGHT', 'CENTER')
    text('source' if lev == 0 else 'follower', tx0 - 40, yt + h / 2 + 38, FS['small'], COL['mid'], False, 'RIGHT', 'CENTER')
    line([(tx0, yt + h), (tx1, yt + h)], LW['thin'], COL['light'], z=0.2)
    for j, b in enumerate(bits):
        t0 = j + lev / 3.0
        if t0 + ON <= tmax:
            win(t0, yt, h, b)
            rect(X(t0 + READ0), yt + h + 8, (READ1 - READ0) * pps, 12, COL['ink'], z=1.5)
            if lev < 4 and t0 + 1 / 3.0 + ON <= tmax:      # hand-over arrow to the next level
                xa = X(t0 + 1 / 3.0) + 8
                arrow((xa, yt + h + 26), (xa, yt + rh - 4), LW['line'], COL['ink'], head=22)
# stagger dimension above level 0 / 1
ys = y0 - 55
line([(X(0), ys - 15), (X(0), y0 + rh)], LW['thin'], COL['mid'], z=0.3)
line([(X(1 / 3.0), ys - 15), (X(1 / 3.0), y0 + rh)], LW['thin'], COL['mid'], z=0.3)
arrow((X(0) + 3, ys), (X(1 / 3.0) - 3, ys), LW['thin'], COL['ink'], head=18, both=True)
text('1/3 slot = 4.83 ps', X(1 / 3.0) + 20, ys, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
# window length
yw = y0 + 5 * rh + 5
# time axis
ty = y0 + 5 * rh + 40
line([(tx0, ty), (tx1, ty)], LW['thin'], COL['mid'])
for k in range(5):
    line([(X(k), ty - 12), (X(k), ty + 12)], LW['thin'], COL['mid'])
    text('%d' % k, X(k), ty + 48, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
text('time in slots (1 slot = 14.49 ps; window on for 0.8 slot = 11.6 ps)', (tx0 + tx1) / 2, ty + 112, FS['label'], COL['ink'], False, 'CENTER', 'CENTER')
# key
ky = ty + 205
rect(tx0, ky - 14, 70, 12, COL['ink'], z=1)
text('read: one carrier period, ending 2 ps before the window closes', tx0 + 95, ky - 8, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
ky2 = ky + 70
arrow((tx0 + 35, ky2 - 30), (tx0 + 35, ky2 + 26), LW['line'], COL['ink'], head=20)
text('hand-over: the next level opens while this one rings at full size', tx0 + 95, ky2, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
ky3 = ky2 + 75
C.poly([(tx0, ky3 + 22), (tx0 + 10, ky3 - 22), (tx0 + 60, ky3 - 22), (tx0 + 70, ky3 + 22)], COL['pale'], z=0.5)
line([(tx0, ky3 + 22), (tx0 + 10, ky3 - 22), (tx0 + 60, ky3 - 22), (tx0 + 70, ky3 + 22)], LW['line'], COL['pump'], z=1, closed=True)
text('pump window (magenta outline); fill = the bit the cell carries', tx0 + 95, ky3, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')

# ------------------------------------------------------------ (b) every input driven in every slot
yb0 = ky3 + 110
C.panel_letter('b', 70, yb0, 'An absent input is not a FALSE')
r1 = yb0 + 120
r2 = r1 + 150
text('driven in every slot', tx0 - 40, r1 + h / 2, FS['label'], COL['ink'], False, 'RIGHT', 'CENTER')
text('one slot not driven', tx0 - 40, r2 + h / 2, FS['label'], COL['ink'], False, 'RIGHT', 'CENTER')
for j, b in enumerate(bits):
    win(j, r1, h, b)
    win(j, r2, h, None if j == 1 else b)
text('? = a full-size signal of random sign', X(1 + ON / 2), r2 + h + 50, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
C.finish('F7')
