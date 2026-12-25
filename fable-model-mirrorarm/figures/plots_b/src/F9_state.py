# F9 - Stored state: the S gates as a register, written back by an ideal stage.
# (a) the loop as a diagram (not to scale) and the times of one slot (to scale);
# (b) the accumulator a <- a XOR b over its 24 counted slots: one stored row of each code with the same inputs, thermal noise, 0.85 ps;
# (c) one word of the serial adder in each code (lowest bit first), thermal noise, 0.85 ps.
# Data: fc7_data.json, F9 (stored loop rows of both codes; extract_data.py checks the logic of every slot that is shown).
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc7_common as C
from fc7_common import COL, FS, LW, text, line, ptext, rect

D = C.load_data()['F9']
Wd, Hd = 2400, 2920
C.new_scene(Wd, Hd)
SM = FS['small']
INK, MID = COL['ink'], COL['mid']

# =================================================================== (a) the loop
C.panel_letter('a', 60, 36, 'The loop: the S gates of an arm hold the bit, an ideal stage writes it anew in every slot')
text('Drawn with read strips. The runs of (b) and (c): arms without strips, the wave at their ends is read.', 170, 112, SM, MID, False, 'LEFT', 'TOP')
Y0, Y1, YM = 246, 606, 426
XB, XA, AW = 430, 660, 170                     # left ends of the input arm b and of the register arm a
for x, s in ((XB, 'b'), (XA, 'a')):
    rect(x, Y0, AW, Y1 - Y0, COL['gr'], z=1.0)
rect(400, YM - 16, 460, 32, COL['cont'], z=0.8)                       # side contacts
for y in (Y0 + 44, Y1 - 44 - 86):
    rect(400, y, 460, 86, COL['t1'], z=1.3)                           # the two halves of the clock gate
for y in (Y0, Y1 - 32):
    rect(400, y, 460, 32, COL['strip'], z=1.3)                        # the two read strips
for x, s in ((XB, 'B'), (XA, 'A')):                                    # capital letters for the arms, small ones for the bits they hold
    text(s, x + AW / 2, YM, FS['title'], COL['white'], True, 'CENTER', 'CENTER')
for y, s in ((Y0 + 16, 'read strip'), (Y0 + 87, 'gate half'), (YM, 'side contacts'), (Y1 - 87, 'gate half'), (Y1 - 16, 'read strip')):
    text(s, 384, y, SM, INK, False, 'RIGHT', 'CENTER')
# the stage
rect(1034, 178, 1076, 488, COL['pale'], z=0.3, r=24)
line(C.rect_pts(1034, 178, 1076, 488, 24), LW['line'], INK, z=0.5, closed=True, check=False)
text('ideal stage: no delay, no limit of bandwidth;', 1200, 222, SM, INK, True, 'LEFT', 'CENTER')
text('its noise is a random number', 1200, 278, SM, INK, True, 'LEFT', 'CENTER')
MX = 1110
for y0, sgn, dy in ((Y0 + 16, '\u2212', -1), (Y1 - 16, '+', 1)):
    C.arrow_path([(860, y0), (MX, y0), (MX, YM + dy * 48)], LW['thick'], COL['strip'], head=28, z=2.0)
    text(sgn, MX + 34, YM + dy * 88, FS['title'], INK, True, 'CENTER', 'CENTER')
C.circle(MX, YM, 44, COL['white'], z=2.2)
C.ring(MX, YM, 44, LW['line'], INK, z=2.4)
for a in (1, -1):
    line([(MX - 29, YM - 29 * a), (MX + 29, YM + 29 * a)], LW['line'], INK, z=2.5, check=False)
C.arrow_path([(866, Y0 + 87), (922, Y0 + 87), (922, YM), (MX - 48, YM)], LW['line'], COL['clock'], head=26, z=2.0)
text('clock', 946, YM + 38, SM, COL['clock'], True, 'CENTER', 'CENTER')
C.arrow((MX + 46, YM), (1268, YM), LW['line'], INK, head=26, z=2.0)
text('read', 1212, YM - 34, SM, INK, False, 'CENTER', 'CENTER')
# thresholds
bx, by, bw, bh = 1272, YM - 116, 290, 232
rect(bx, by, bw, bh, COL['white'], z=0.8); line(C.rect_pts(bx, by, bw, bh), LW['thin'], INK, z=1.0, closed=True, check=False)
for k, lv in enumerate((2, 1, 0)):
    y = by + 40 + 76 * k
    C.circle(bx + 160, y, 13, INK, z=1.6)
    text('%d' % lv, bx + 60, y, SM, INK, False, 'CENTER', 'CENTER')
for k in range(2):
    C.dashed_path([(bx + 96, by + 78 + 76 * k), (bx + bw - 14, by + 78 + 76 * k)], LW['line'], INK, dash=16, gap=10, z=1.5)
text('two thresholds,', bx + bw / 2, by + bh + 36, SM, INK, False, 'CENTER', 'CENTER')
text('three levels', bx + bw / 2, by + bh + 88, SM, INK, False, 'CENTER', 'CENTER')
C.arrow((bx + bw + 4, YM), (1698, YM), LW['line'], INK, head=26, z=2.0)
# decision
dx, dw, dh = 1702, 340, 190
rect(dx, YM - dh / 2, dw, dh, COL['white'], z=0.8, r=16); line(C.rect_pts(dx, YM - dh / 2, dw, dh, 16), LW['line'], INK, z=1.0, closed=True, check=False)
text('level 1 means', dx + dw / 2, YM - 34, SM, INK, False, 'CENTER', 'CENTER')
text('a XOR b = 1', dx + dw / 2, YM + 30, SM, INK, True, 'CENTER', 'CENTER')
C.arrow((dx + dw + 4, YM), (2236, YM), LW['line'], INK, head=26, z=2.0)
text('SUM', 2288, YM, SM, INK, True, 'CENTER', 'CENTER')
# back to the register, and the input
yb = 734
C.arrow_path([(dx + dw / 2, YM + dh / 2 + 4), (dx + dw / 2, yb), (XA + AW / 2, yb), (XA + AW / 2, Y1 + 10)], LW['thick'], COL['s'], head=30, z=2.0)
text('sets the S gates of the register arm A for the next slot', 1240, yb - 32, SM, INK, True, 'CENTER', 'CENTER')
C.arrow_path([(200, yb), (XB + AW / 2, yb), (XB + AW / 2, Y1 + 10)], LW['thick'], COL['s'], head=30, z=2.0)
text('input bit b', 60, yb - 34, SM, INK, True, 'LEFT', 'CENTER')
# one slot, to scale in time
T = D['times']
tx = lambda t: 330 + 1900 * t / T['slot_ps']
yt = 882
line([(tx(0), yt), (tx(T['slot_ps']), yt)], LW['thin'], INK, z=1.0)
for t in (0, T['slot_ps']):
    line([(tx(t), yt - 60), (tx(t), yt + 26)], LW['line'], INK, z=1.2)
rect(tx(0), yt - 46, tx(T['clock_off_ps_after_slot_start']) - tx(0), 40, C.tint(COL['clock'], 0.72), z=0.6)
text('clock on', tx(4.4), yt - 26, SM, INK, False, 'CENTER', 'CENTER')
rend, edge = T['read_ends_ps_after_slot_start'], T['levels_start_to_change_ps_after_slot_start']
rect(tx(rend - 1.0), yt - 46, tx(rend) - tx(rend - 1.0), 40, COL['strip'], z=0.9)                     # the read: one carrier period
text('read', tx(rend - 0.5), yt + 36, SM, INK, True, 'CENTER', 'CENTER')
rect(tx(edge), yt - 46, tx(edge + T['edge_of_the_levels_ps']) - tx(edge), 40, COL['s'], z=0.9)
text('new levels', tx(edge + 0.5 * T['edge_of_the_levels_ps']), yt + 36, SM, INK, True, 'CENTER', 'CENTER')
C.arrow((tx(rend), yt - 74), (tx(edge), yt - 74), LW['line'], INK, head=20, z=1.5, both=True)
ptext('%.2f ps' % T['time_between_read_and_edge_ps'], (tx(rend) + tx(edge)) / 2, yt - 110, SM, INK, True, 'CENTER', 'CENTER')
text('one slot,', 60, yt - 46, SM, INK, False, 'LEFT', 'CENTER')
text('14.49 ps', 60, yt + 8, SM, INK, False, 'LEFT', 'CENTER')

# =================================================================== (b) the accumulator
A = D['acc']
y = 1002
C.panel_letter('b', 60, y, 'The accumulator a \u2190 a XOR b: 24 slots with thermal noise, friction time 0.85 ps')
X0, P = 330, 78
xs = [X0 + P * (k + 0.5) for k in range(24)]


def chips(yc, bits, xx, w=62, h=54):
    for x, b in zip(xx, bits):
        C.bit_chip(x, yc, b, w=w, h=h)


text('slot', 60, y + 112, SM, MID, False, 'LEFT', 'CENTER')
for k in range(24):
    text('%d' % (k + 1), xs[k], y + 112, SM, MID, False, 'CENTER', 'CENTER')
text('input b', 60, y + 178, SM, INK, False, 'LEFT', 'CENTER')
chips(y + 178, A['b'][1:25], xs)
text('register a', 60, y + 246, SM, INK, False, 'LEFT', 'CENTER')
chips(y + 246, A['a'][1:25], xs)
ch = C.Chart(X0, y + 300, P * 24, 330, (0, 24), (-0.72, 0.98))
ch.frame([], [-0.5, 0.0, 0.5], None, None, yfmt='%.1f')
text('read v', 60, ch.Y(0.0), SM, INK, False, 'LEFT', 'CENTER')
for k in range(24):
    C.mark(xs[k] - 13, ch.Y(A['v_first'][k + 1]), 'circle', 1, r=12)
    C.mark(xs[k] + 13, ch.Y(A['v_second'][k + 1]), 'circle', 2, r=12)
for t1, t2 in zip(A['thresholds_first'], A['thresholds_second']):
    ch.hline(t1, INK, LW['thin'], dash=True, z=1.4)
    ch.hline(t2, COL['code2'], LW['thin'], dash=True, z=1.3)
th = A['thresholds_first']
for v, s in ((0.745, 'level 2'), (0.133, 'level 1'), (-0.485, 'level 0')):
    text(s, ch.x0 + ch.w + 14, ch.Y(v), SM, MID, False, 'LEFT', 'CENTER')
yw = ch.y0 + ch.h + 56
text('SUM read', 60, yw, SM, INK, False, 'LEFT', 'CENTER')
wr = [int(l == 1) for l in A['level'][1:25]]
assert wr[:-1] == A['a'][2:25]
chips(yw, wr, xs)
yl = yw + 72
C.mark(76, yl, 'circle', 1, r=12); text('first code', 104, yl, SM, INK, False, 'LEFT', 'CENTER')
C.mark(376, yl, 'circle', 2, r=12); text('second code (same inputs)', 404, yl, SM, INK, False, 'LEFT', 'CENTER')
C.dashed_path([(1050, yl), (1130, yl)], LW['thin'], INK, dash=16, gap=12); text('thresholds', 1150, yl, SM, INK, False, 'LEFT', 'CENTER')
text('The stage writes SUM into a for the next slot.', 1470, yl, SM, INK, False, 'LEFT', 'CENTER')
n1, n2 = D['counts']['first'], D['counts']['second']
assert n1['wrong_updates'] == n2['wrong_updates'] == 0 and n1['updates'] == n2['updates']
text('Whole set: 0 wrong updates of %s in each code (0.85 and 0.40 ps, thermal noise and twice the noise, stage with and without noise).' % '{:,}'.format(n1['updates']),
     60, yl + 62, SM, MID, False, 'LEFT', 'CENTER')

# =================================================================== (c) the serial adder
y = 1896
C.panel_letter('c', 60, y, 'The serial adder: one 8-bit word, lowest bit first; a third arm holds the carry')
PW = 110
for i, (key, code, nm) in enumerate((('first', 1, 'first code'), ('second', 2, 'second code'))):
    q = D['ser'][key]
    x0 = 330 + i * 1010
    xx = [x0 + PW * (k + 0.5) for k in range(8)]
    text('%s: %d + %d = %d' % (nm, *q['numbers']), x0, y + 112, SM, INK, True, 'LEFT', 'CENTER')
    for r, k in enumerate(('a', 'b', 'c')):
        chips(y + 184 + 66 * r, q[k], xx)
    cc = C.Chart(x0, y + 366, PW * 8, 330, (0, 8), (-1.02, 1.42))
    cc.frame([], [-1.0, -0.5, 0.0, 0.5, 1.0], None, None, yfmt='%.1f')
    for t in q['thresholds']:
        cc.hline(t, INK if code == 1 else COL['code2'], LW['thin'], dash=True, z=1.4)
    for k in range(8):
        C.mark(xx[k], cc.Y(q['v'][k]), 'circle', code, r=14)
    if i == 1:
        for v, s in ((1.13, 'level 3'), (0.50, 'level 2'), (-0.11, 'level 1'), (-0.735, 'level 0')):
            text(s, x0 + PW * 8 + 14, cc.Y(v), SM, MID, False, 'LEFT', 'CENTER')
    chips(cc.y0 + cc.h + 52, q['sum'], xx)
    chips(cc.y0 + cc.h + 118, q['carry'], xx)
for r, s in enumerate(('a', 'b', 'carry c')):
    text(s, 60, y + 184 + 66 * r, SM, INK, False, 'LEFT', 'CENTER')
text('read v', 60, cc.Y(0.0), SM, INK, False, 'LEFT', 'CENTER')
text('sum bit', 60, cc.y0 + cc.h + 52, SM, INK, False, 'LEFT', 'CENTER')
text('new carry', 60, cc.y0 + cc.h + 118, SM, INK, False, 'LEFT', 'CENTER')
assert n1['wrong_bits_of_words'] == n2['wrong_bits_of_words'] == 0 and n1['words'] == n2['words']
text('Sum bit: level 1 or 3. New carry: level 2 or 3, held in c for the next bit; the last one is the ninth bit of the sum.',
     60, cc.y0 + cc.h + 196, SM, INK, False, 'LEFT', 'CENTER')
text('Whole set: 0 wrong words of %s in each code (the same cases as in (b)).' % '{:,}'.format(n1['words']),
     60, cc.y0 + cc.h + 258, SM, MID, False, 'LEFT', 'CENTER')
C.finish('F9')
