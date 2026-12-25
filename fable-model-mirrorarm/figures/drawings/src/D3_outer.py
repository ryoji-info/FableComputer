# D3 - What has to stand around the half adder of two arms A85S: (a) a diagram (not to scale, not a layout), (b) for each part what it has
# to do, what is published at room temperature, and whether that is enough.
# Every number comes from fc7_data.py (there with file and key): the outer components of round 3's physics check for the arm A85S as to be
# built (lengths times 0.76) at the nominal clocks 0.260 (0.85 ps) and 0.375 (0.40 ps), kinetic runs with the electrons' own heat, 2.5 ps of
# cooling, measured collision law; two arms 200 nm apart under one strip at each end.  "x | y": friction time 0.85 ps | 0.40 ps.
# The published devices are quoted as the physics reports of rounds 2 and 3 quote them (reference numbers in FIGURES.md).
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc7_common as C
from fc7_common import COL, FS, LW, text, stext, line, arrow, arrow_path, rect, tint, dashed_path, poly, S_IN, S_OUT, S_OUTL, S_OUTR
from fc7_data import V

Wd, Hd = 2400, 3020
C.new_scene(Wd, Hd)
BAR = ' | '


def pair(name, fmt='%.0f', k=1.0):
    """'104 | 151': friction time 0.85 ps | 0.40 ps"""
    return (fmt % (V(name + '_85') * k)) + BAR + (fmt % (V(name + '_40') * k))


def span(a, b, fmt='%.0f', rnd=None):
    """'22 to 33 | 33 to 49' from two numbers for each friction time"""
    f = (lambda v: rnd * round(v / rnd)) if rnd else (lambda v: v)
    return BAR.join((fmt + ' to ' + fmt) % (f(V(a + t)), f(V(b + t))) for t in ('_85', '_40'))


def lines(ls, x, y, size=FS['small'], bold0=True, lead=57, color=None, ax='LEFT', col0=None):
    for k, t in enumerate(ls):
        stext(t, x, y + k * lead, size, (col0 or COL['ink']) if (k == 0 and bold0) else (color or COL['ink']), k == 0 and bold0, ax, 'CENTER')


# ================================================================== (a) the diagram
C.panel_letter('a', 60, 36, 'The half adder and what has to stand around it (diagram, not to scale)')
text('Two numbers: friction time 0.85 ps' + BAR + '0.40 ps. Arms as to be built, with hot electrons (2.5 ps of cooling).', 168, 122, FS['small'], COL['mid'], False, 'LEFT', 'TOP')
yc = 640.0                                                     # middle line: TL above it, TR below it, as in D2 (b)
yL, yR = yc - 224, yc + 224                                    # read strips
yTL, yTR = yc - 130, yc + 130                                  # halves of the clock gate
xA, xB, wS = 660, 940, 220                                     # sheets
for x, nm in ((xA, 'arm A'), (xB, 'arm B')):
    rect(x, yc - 240, wS, 480, COL['gr'], z=0.5, name='sheet')
    text(nm, x + wS / 2, yc, FS['small'], COL['white'], True, 'CENTER', 'CENTER')
xe = 1200
for (y, h, kd) in ((yL, 32, 'strip'), (yTL, 116, 't1'), (yTR, 116, 't1'), (yR, 32, 'strip')):
    rect(642, y - h / 2, xe - 642, h, COL[kd], z=0.8)
    C.outline(642, y - h / 2, xe - 642, h, 2, COL['ink'], z=0.85)
text('TL', 910, yTL, FS['small'], COL['white'], True, 'CENTER', 'CENTER'); text('TR', 910, yTR, FS['small'], COL['white'], True, 'CENTER', 'CENTER')
# side contacts and ground
yg = 330.0
for (xa, w) in ((xA - 34, 34), (xA + wS, xB - xA - wS), (xB + wS, 34)):
    rect(xa, yc - 26, w, 52, COL['cont'], z=0.6)
for xf, zz in ((xA - 26, 0.62), (910, 0.4), (xB + wS + 26, 0.4)):
    rect(xf - 6, yg, 12, yc - yg - 20, COL['cont'], z=zz)
rect(xA - 32, yg - 6, xB + wS + 32 - xA + 32, 12, COL['cont'], z=0.45)
arrow_path([(xA - 32, yg), (590, yg), (590, yg + 62)], 6, COL['cont'], head=1, headw=1, z=1.0)
for k, w in enumerate((60, 40, 18)):
    line([(590 - w / 2, yg + 64 + 14 * k), (590 + w / 2, yg + 64 + 14 * k)], 6, COL['cont'], z=1.0)
lines(['Side contacts to ground', '%.0f \u03a9 for each arm,' % V('contact_ohm'), '%.2f mA while a bit changes' % V('contact_current')], 62, 262)
# heat
T10 = lambda n: 10 * round(V(n) / 10)
lines(['Heat in the sheets', 'electrons at %.0f to %.0f K%s' % (T10('T_bit0_85'), T10('T_bit1_85'), BAR.rstrip()),
       '%.0f to %.0f K, lattice %.0f K;' % (T10('T_bit0_40'), T10('T_bit1_40'), V('lattice_T')),
       span('heat_bit0', 'heat_bit1', '%.1f') + ' kW/cm\u00b2', 'while the clock is on'], 62, 520)
C.leader((382, 520), (xA + 14, yc - 62))
# clock source, its line to the two halves, and the reference
xs0, xs1 = 1430, 1720
rect(xs0, yc - 82, xs1 - xs0, 164, COL['white'], z=0.6, r=16)
line(C.rect_pts(xs0, yc - 82, xs1 - xs0, 164, 16), LW['line'], COL['clock'], z=1.0, closed=True)
C.wave(xs0 + 35, yc - 28, 220, 26, 4.0, +1, COL['clock'], LW['line'], env=lambda u: C.win_env(u, 0.0, 1.0, 0.18))
text('1-THz source', (xs0 + xs1) / 2, yc + 44, FS['small'], COL['clock'], True, 'CENTER', 'CENTER')
for y, e, sg in ((yTL, yc - 34, '\u2212'), (yTR, yc + 34, '+')):
    line([(xe, y), (1330, y), (1330, e), (xs0, e)], LW['thick'], COL['clock'], z=1.0)
    text(sg, xe + 40, y - 30 if y < yc else y + 32, FS['label'], COL['clock'], True, 'CENTER', 'CENTER')
lines([pair('clock_mV') + ' mV (peak) on each half,', 'with opposite signs'], 1360, yc - 178, bold0=False)
lines(['each arm takes ' + span('power_bit0', 'power_bit1') + ' \u00b5W'], 1360, yc + 128, bold0=False)
xm, rm = 2120.0, 58.0
arrow((xs1, yc), (xm - rm - 2, yc), LW['thick'], COL['clock'], head=26, z=1.0)
text('the same clock', (xs1 + xm - rm) / 2 - 6, yc - 34, FS['small'], COL['clock'], False, 'CENTER', 'CENTER')
text('as reference', (xs1 + xm - rm) / 2 - 6, yc + 36, FS['small'], COL['clock'], False, 'CENTER', 'CENTER')
# mixer and the two strips
C.circle(xm, yc, rm, COL['white'], z=1.0); C.ring(xm, yc, rm, LW['line'], COL['ink'], z=1.1)
q = rm * 0.62
line([(xm - q, yc - q), (xm + q, yc + q)], LW['line'], COL['ink'], z=1.2); line([(xm - q, yc + q), (xm + q, yc - q)], LW['line'], COL['ink'], z=1.2)
STR = COL['strip']                                             # lines of the strips: their violet, as in Figure 9
arrow_path([(xe, yL), (xm, yL), (xm, yc - rm - 2)], LW['thick'], STR, head=26, z=1.0)
arrow_path([(xe, yR), (xm, yR), (xm, yc + rm + 2)], LW['thick'], STR, head=26, z=1.0)
text('strip L', 1236, yL - 34, FS['small'], COL['ink'], True, 'LEFT', 'CENTER'); text('strip R', 1236, yR + 36, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
text('mixer', xm + rm + 16, yc - 44, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
for yy, sg in ((yc - rm - 58, '\u2212'), (yc + rm + 58, '+')):          # the read is the difference of the two strips
    text(sg, xm + 34, yy, FS['label'], COL['ink'], True, 'CENTER', 'CENTER')


def resistor(x, ya, yb):
    """vertical resistor between ya and yb (zigzag), ends in a short bar"""
    n, a, m = 6, 14, 26
    sg = 1 if yb > ya else -1
    p = [(x, ya), (x, ya + sg * m)]
    L_ = abs(yb - ya) - 2 * m
    for k in range(n):
        p.append((x + (a if k % 2 == 0 else -a), ya + sg * (m + L_ * (k + 0.5) / n)))
    p += [(x, yb - sg * m), (x, yb)]
    line(p, 4, COL['ink'], z=1.0)
    line([(x - 22, yb), (x + 22, yb)], 6, COL['ink'], z=1.0)


resistor(1980, yL, yL - 124); resistor(1980, yR, yR + 124)
text('bias of each strip: some k\u03a9', 1950, yL - 110, FS['small'], COL['mid'], False, 'RIGHT', 'CENTER')
lines(['One more arm at bit 1 changes the wave on', 'a strip by ' + pair('level_0p2') + ' mV (load 0.2 fF, peak)', 'or ' + pair('level_0p5') + ' mV (0.5 fF)'], 1236, yR + 94, bold0=False)
# the clock that the gate half beside a strip puts on it (field calculation; in neither of the two codes)
lines(['Each strip also picks up %.3f of the clock voltage of the gate half beside it:' % V('clock_share_0p2'),
       pair('clock_on_strip_0p2') + ' mV (0.2 fF); with 0.5 fF it is %.3f: ' % V('clock_share_0p5') + pair('clock_on_strip_0p5') + ' mV. The two codes leave this out.'], 62, 1310, bold0=False, color=COL['mid'])

# the stage: amplifier, two comparators, latch (from right to left, back towards the drivers)
ys = 1200.0
xo = 2306.0
line([(xm + rm, yc), (xo, yc), (xo, ys)], LW['line'], COL['ink'], z=1.0)


def tri(xt, y, w, h, col='#F4F4F4'):
    """triangle that points to the left; its tip at xt"""
    p = [(xt, y), (xt + w, y - h / 2), (xt + w, y + h / 2)]
    poly(p, col, 0.8); line(p, LW['line'], COL['ink'], z=1.0, closed=True)


arrow((xo, ys), (2246, ys), LW['line'], COL['ink'], head=22, z=1.0)
tri(2140, ys, 104, 120)
line([(2140, ys), (2076, ys)], LW['line'], COL['ink'], z=1.0)
for y, nm in ((ys - 74, 'OR'), (ys + 74, 'CARRY')):
    line([(2076, ys), (2076, y)], LW['line'], COL['ink'], z=1.0)
    arrow((2076, y), (2026, y), LW['line'], COL['ink'], head=22, z=1.0)
    tri(1930, y, 94, 104)
    arrow((1930, y), (1812, y), LW['line'], COL['ink'], head=22, z=1.0)
C.circle(2076, ys, 9, COL['ink'], z=1.5)
rect(1640, ys - 122, 170, 244, '#F4F4F4', z=0.8, r=12); line(C.rect_pts(1640, ys - 122, 170, 244, 12), LW['line'], COL['ink'], z=1.0, closed=True)
text('latch', 1725, ys, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
for y, nm in ((ys - 78, 'OR'), (ys, 'SUM'), (ys + 78, 'CARRY')):
    arrow((1640, y), (1584, y), LW['line'], COL['ink'], head=22, z=1.0)
    text(nm, 1570, y, FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
text('amplifier', 2200, ys + 98, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
text('two comparators', 1960, ys + 166, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
yk = ys + 212
line([(1470, yk - 20), (1470, yk), (2330, yk), (2330, yk - 20)], LW['thin'], COL['ink'], z=1.0)
lines(['If a result is to set the S gates of the next arm, the stage from the mixer to the drivers has %.1f ps' % V('stage_time'),
       '(end of the read to the next edge) and needs a voltage gain of ' + span('gain_0p2', 'gain_0p5') + ' from one',
       'strip to ' + S_IN + ' (load 0.2 to 0.5 fF), more with the loss of the mixer.'], 700, yk + 42, bold0=False)

# drivers of the S gates
yd = 1040.0
for x0, bit in ((xA, 'a'), (xB, 'b')):
    for dx, nm in ((62, 'Si'), (158, 'So')):
        x = x0 + dx
        p = [(x, yd), (x - 40, yd + 74), (x + 40, yd + 74)]
        poly(p, tint(COL['s'], 0.75), 0.8); line(p, LW['line'], COL['s'], z=1.0, closed=True)
        arrow((x, yd - 2), (x, yc + 246), LW['thick'], COL['s'], head=24, z=1.0)
        line([(x, yd + 74), (x, yd + 112), (x0 + 110, yd + 112)], LW['line'], COL['ink'], z=1.0)
    line([(x0 + 110, yd + 112), (x0 + 110, yd + 134)], LW['line'], COL['ink'], z=1.0)
    text('bit ' + bit, x0 + 110, yd + 162, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
    if bit == 'a':
        stext(S_IN, x0 + 48, yd - 72, FS['small'], COL['s'], True, 'RIGHT', 'CENTER')
        stext(S_OUTL, x0 + 174, yd - 100, FS['small'], COL['s'], True, 'LEFT', 'CENTER'); stext(S_OUTR, x0 + 174, yd - 43, FS['small'], COL['s'], True, 'LEFT', 'CENTER')
lines(['Drivers of the S gates, bit 0 to 1', S_IN + ': %.0f to %.0f mV,' % tuple(V('Si_volts')), '%.2f fC, %.2f mA on average;' % (V('Si_charge'), V('Si_current')),
       S_OUTL + ', ' + S_OUTR + ': %.0f to %.0f mV,' % tuple(V('So_volts')), '%.3f fC, %.2f mA each;' % (abs(V('So_charge')), abs(V('So_current'))), 'in an edge of %.2f ps' % V('edge_ps')], 62, 930)

# ================================================================== (b) the parts, one by one
yb = 1626.0
C.panel_letter('b', 60, yb, 'What each part has to do, and what is published (at room temperature)')
cx = (62, 470, 1250, 2062)
yh = yb + 118
for x, t in zip(cx, ('Part', 'Needed (0.85 ps' + BAR + '0.40 ps)', 'Published', 'Enough?')):
    text(t, x, yh, FS['small'], COL['mid'], True, 'LEFT', 'CENTER')
line([(60, yh + 34), (2340, yh + 34)], LW['thin'], COL['ink'], z=1.0)
YES, PART, NO = 'yes', 'in part', 'no'                         # the sign: filled, half, open; the words are those of the paper's table of the parts
mW = lambda n: BAR.join('%.2f' % (V(n + t) / 1000.0) for t in ('_85', '_40'))
table = [
    (['Clock source'], ['1 THz; behind 10 \u03a9 per half it must be', 'able to give ' + mW('source10_two_arms') + ' mW (two arms)'],
     ['diode multipliers %g mW; one tunnelling' % V('pub_diode_mW'), 'diode %.2f mW, one photodiode %.2f mW' % (V('pub_rtd_uW') / 1000.0, V('pub_photo_uW') / 1000.0)], YES, ['yes for a', 'few arms']),
    (['Clock in bursts'], ['on for %.1f of every %.2f ps, with edges' % (V('clock_on'), V('slot')), 'of about %.0f ps' % V('clock_edge_ps')],
     ['none found; tunnelling diodes were', 'modulated at up to %g GHz' % V('pub_mod_GHz')], NO, ['no']),
    (['Line to TL and TR'], ['a pair of strips on the chip,', pair('clock_mV') + ' mV on each'],
     ['lines on a chip, %g to %g dB lost per mm;' % tuple(V('pub_line_dB')), 'used with graphene in hBN (%g to %g K)' % (V('pub_line_cold_K'), V('pub_line_K')[1])], YES, ['yes']),
    (['Drivers of the', 'S gates'], ['+%.0f mV on %s, \u2212%.0f mV on the two %s,' % (V('Si_step'), S_IN, abs(V('So_step')), S_OUT), 'in %.2f ps, switched by data' % V('edge_ps')],
     ['%g and %g V between two outputs at up to' % tuple(V('pub_sel_V')), '%g Gbit/s; %g V in %g ps, not set by data' % (V('pub_sel_Gbit'), V('pub_step_V'), V('pub_step_ps'))], PART, ['in part']),
    (['Mixer'], ['1 THz, on a strip %g nm long, with' % V('strip_b'), 'microwatts of clock'],
     ['Schottky diodes at %g THz: %g dB lost,' % (V('pub_mixer_THz'), V('pub_mixer_dB')), '%g to %g mW of clock, built in waveguide' % tuple(V('pub_mixer_mW'))], PART, ['in part']),
    (['Comparators,', 'amplifier, latch'], ['three levels, two thresholds, one decision', 'in every slot (%g GHz)' % V('pub_rate')],
     ['converters for this at %g to %g GS/s;' % (V('pub_conv_low'), V('pub_conv_high')), 'amplifiers to %g GHz; latch at %g Gbit/s' % (V('pub_amp_GHz'), V('pub_ff_Gbit'))], YES, ['yes for', 'the rate']),
    (['The whole stage', 'in time'], ['from the end of the read to the S gates', 'of the next arm in %.1f ps' % V('stage_time')],
     ['%g to %g ps with published gates; about' % tuple(V('pub_stage_ps')), '%g W, %g to %g pJ for each decision' % (V('stage_W'), V('stage_pJ')[0], V('stage_pJ')[1])], NO, ['no']),
]
y = yh + 34
RH = 146.0
for nm, need, pub, verdict, words in table:
    ym = y + RH / 2
    for ls, x, b in ((nm, cx[0], True), (need, cx[1], False), (pub, cx[2], False)):
        for k, t in enumerate(ls):
            stext(t, x, ym + (k - (len(ls) - 1) / 2.0) * 56, FS['small'], COL['ink'], b, 'LEFT', 'CENTER')
    col = {YES: COL['good'], PART: '#B07A00', NO: COL['bad']}[verdict]
    x, r_ = cx[3] + 22, 20
    C.ring(x, ym, r_, 6, col, z=1.2)
    if verdict == YES:
        C.circle(x, ym, r_, col, z=1.0)
    elif verdict == PART:                                      # half filled
        poly([(x + r_ * math.cos(math.radians(a)), ym + r_ * math.sin(math.radians(a))) for a in range(90, 271, 10)], col, 1.0)
    for k, t in enumerate(words):
        text(t, cx[3] + 58, ym + (k - (len(words) - 1) / 2.0) * 56, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
    y += RH
    line([(60, y), (2340, y)], 2.0, COL['light'], z=1.0)


def share(v):
    """6e-06 -> '6 of 1,000,000': one digit before the 'of'"""
    n = 1
    while v * n < 0.999:
        n *= 10
    return '%.0f of %s' % (v * n, format(n, ','))


C.multiline(['Read with a published mixer and an assumed amplifier (noise figure %g dB), a level of two arms side by side would come out wrong in' % V('amp_NF_dB'),
             share(V('wrong_off_0p2_85')) + ' to ' + share(V('wrong_off_0p5_85')) + ' reads at 0.85 ps and in ' + share(V('wrong_off_0p2_40')) + ' to ' + share(V('wrong_off_0p5_40'))
             + ' reads at 0.40 ps (load 0.2 to 0.5 fF, settings slightly off).',
             'For comparison with the energy of the stage: the two arms take ' + pair('arms_fJ', '%.1f') + ' fJ for each operation (clock and S gates).'],
            62, y + 28, FS['small'], COL['mid'], False, 'LEFT', 1.16)
C.finish('D3')
