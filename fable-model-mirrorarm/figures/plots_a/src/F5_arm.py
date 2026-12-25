# F5 - How the arm works. (a) A section along the arm (length to scale, thickness not): the clock on the two halves of the top gate in
# antiphase, and over it the odd 1-THz wave at the moment of its crest; (b) the two bits: the levels of the S gates and the density at
# rest that they leave along the arm; (c) the output of the arm for bit 0 and bit 1 as phasors, both codes, both friction times, and the
# way from one to the other when the level moves in steps.
# Data: fc7_data.json, block F5 (see its "src"): the wave from the recorded rows of the first code (strip-read arm, clock 0.260), the
# rest density worked out from the levels and the 10-nm edges, the outputs from both codes' tables of held levels (final arm).
import sys, os, math, cmath
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc7_common as C
from fc7_common import COL, FS, LW, text, line, arrow, rect

D = C.load_data()['F5']
Wd, Hd = 2400, 2480
C.new_scene(Wd, Hd)
MIN = '\u2212'
AMB = '#9A6A00'                                 # dark amber for words (bit 1)
X0, PX = 250, 2.00                              # px of the left end of the arm, px per nm
one = sum(D['lengths'].values())                # half the arm, nm


def X(nm):
    return X0 + (nm + one) * PX


XL, XR, XM = X(-one), X(one), X(0)
RC = XR + 40                                    # right column of words

# ================================================================== (a) the wave and the section
C.panel_letter('a', 60, 40, 'One arm along its length: the clock drives an odd wave')
ch = C.Chart(XL, 160, XR - XL, 270, (-one, one), (-0.80, 0.80))
C.guide(ch.x0, ch.x0 + ch.w, ch.Y(0), COL['light'])
C.axis_frame(ch.x0, ch.y0, ch.x0, ch.y0 + ch.h)
for v, s in ((0.5, '+0.5'), (0, '0'), (-0.5, MIN + '0.5')):
    line([(ch.x0 - 14, ch.Y(v)), (ch.x0, ch.Y(v))], LW['thin'], COL['ink'], z=2)
    text(s, ch.x0 - 24, ch.Y(v), FS['small'], COL['ink'], False, 'RIGHT', 'CENTER')
text('above rest', 84, ch.y0 + ch.h / 2, FS['small'], COL['ink'], False, 'CENTER', 'CENTER', rot=90)
for w in D['wave']:
    pts = [ch.P(x, y) for x, y in zip(D['x_nm'], w['wave'])]
    if w['bit']:
        line(pts, LW['thick'], COL['bit1'], z=2.6)
    else:
        C.dashed_path(pts, LW['thick'], COL['bit0'], dash=30, gap=13, z=2.7)
text('Density above rest when', RC, ch.y0 + 2, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('the right end has its crest', RC, ch.y0 + 58, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
y = ch.y0 + 124
C.dashed((RC, y), (RC + 74, y), LW['thick'], COL['bit0'], dash=30, gap=13, z=2)
text('bit 0', RC + 90, y, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
line([(RC + 246, y), (RC + 320, y)], LW['thick'], COL['bit1'], z=2)
text('bit 1', RC + 336, y, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('first code, friction time 0.85 ps,', RC, ch.y0 + 190, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
text('strip-read arm, clock %.3f' % D['wave_clock'], RC, ch.y0 + 246, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')

# the section
YT = 520                                        # top of the top gate
H = dict(top=88, h1=42, sheet=12, h2=42, s=70, h3=42, back=66)
y_h1 = YT + H['top']; y_sh = y_h1 + H['h1']; y_h2 = y_sh + H['sheet']; y_s = y_h2 + H['h2']; y_h3 = y_s + H['s']; y_b = y_h3 + H['h3']; y_e = y_b + H['back']
rect(XL, y_h1, XR - XL, y_b - y_h1, COL['hbn'], z=0.1)
rect(XL, y_b, XR - XL, H['back'], COL['bg'], z=0.2)
strip, slit, b0, b1 = D['strip_nm'], D['slit_nm'], D['lengths']['inner_S'], D['lengths']['inner_S'] + D['lengths']['gap']
xe = one - strip - slit                         # where a gate half ends
rect(X(-xe), YT, X(-5) - X(-xe), H['top'], COL['t1'], z=0.3); rect(X(5), YT, X(xe) - X(5), H['top'], COL['t1'], z=0.3)
for a in (-one, one - strip):
    rect(X(a), YT, strip * PX, H['top'], COL['strip'], z=0.3)
    text('strip', X(a + strip / 2), YT + H['top'] / 2, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
rect(XL, y_sh, XR - XL, H['sheet'], COL['gr'], z=0.4)
for a, b, s in ((-one, -b1, 'outer'), (-b0, b0, 'inner S gate'), (b1, one, 'outer')):
    rect(X(a), y_s, (b - a) * PX, H['s'], COL['s'], z=0.3)
    text(s, X((a + b) / 2), y_s + H['s'] / 2, FS['small'], COL['white'], True, 'CENTER', 'CENTER')
text('back gate', XM, y_b + H['back'] / 2, FS['small'], COL['white'], True, 'CENTER', 'CENTER')
for sg, a in ((MIN + 'V', -xe / 2), ('+V', xe / 2)):
    C.clock_mark(X(a) - 178, YT + H['top'] / 2, 32)
    text('clock, ' + sg, X(a) - 128, YT + H['top'] / 2, FS['title'], COL['white'], True, 'LEFT', 'CENTER')
# side contacts: they touch the sheet at its two side edges, in front of and behind this section
lc = D['contact_nm']
cy, chh = y_sh + H['sheet'] / 2, 40
rect(X(-lc / 2), cy - chh / 2, lc * PX, chh, COL['cont'], z=0.6)
C.dashed_rect(X(-lc / 2), cy - chh / 2, lc * PX, chh, 3.0, COL['ink'], dash=14, gap=9, z=0.7)
rect(XL, y_sh, XR - XL, H['sheet'], COL['gr'], z=0.8)
line([(XM, YT - 28), (XM, cy - 6)], LW['thin'], COL['ink'], z=1.0); C.circle(XM, cy - chh / 2 + 7, 7, COL['ink'], z=1.1)
text('side contacts (at the edges of the sheet, 160 nm long)', XM, YT - 50, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
# closed ends
for x in (XL, XR):
    line([(x, y_h1 + 4), (x, y_b - 4)], 8.0, COL['ink'], z=1.0)
line([(XR + 6, cy), (RC - 8, cy)], LW['thin'], COL['ink'], z=1.0)
text('graphene sheet,', RC, cy - 24, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('closed at both ends', RC, cy + 32, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('Length to scale; the', RC, y_b - 34, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
text('thickness is enlarged', RC, y_b + 22, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
# lengths under the section
yd = y_e + 62
for a, b, s in ((-one, -b1, '85'), (-b1, -b0, '60'), (-b0, b0, '480 nm'), (b0, b1, '60'), (b1, one, '85')):
    arrow((X(a) + 2, y_e + 22), (X(b) - 2, y_e + 22), 2.5, COL['ink'], head=14, z=1.8, both=True)
    text(s, X((a + b) / 2), yd, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
C.scale_bar(RC, y_e + 44, 100, PX)

# ================================================================== (b) the two bits
YB = 1010
C.panel_letter('b', 60, YB, 'A bit is a set of levels on the S gates')
cb = C.Chart(XL, YB + 112, XR - XL, 290, (-one, one), (0, 2.45))
C.axis_frame(cb.x0, cb.y0, cb.x0 + cb.w, cb.y0 + cb.h)
for v in (0, 1, 2):
    line([(cb.x0 - 14, cb.Y(v)), (cb.x0, cb.Y(v))], LW['thin'], COL['ink'], z=2)
    text('%d' % v, cb.x0 - 24, cb.Y(v), FS['small'], COL['ink'], False, 'RIGHT', 'CENTER')
C.guide(cb.x0, cb.x0 + cb.w, cb.Y(1), COL['light'])
for bit, col in ((0, COL['bit0']), (1, COL['bit1'])):
    pts = [cb.P(x, y) for x, y in zip(D['x_rest'], D['rest'][bit])]
    if bit:
        line(pts, LW['thick'], col, z=2.6)
    else:
        C.dashed_path(pts, LW['thick'], col, dash=30, gap=13, z=2.7)
L0, L1 = D['levels']
sgn = lambda v: ('+%.2f' % v) if v >= 0 else MIN + '%.2f' % -v
text('bit 1: inner level ' + sgn(L1['Si']), XM, cb.Y(2) + 40, FS['small'], AMB, True, 'CENTER', 'CENTER')
text('bit 0: inner level ' + sgn(L0['Si']), XM, cb.Y(0.8) + 40, FS['small'], COL['bit0'], True, 'CENTER', 'CENTER')
for a in (-(one + b1) / 2, (one + b1) / 2):
    text(sgn(L0['SoL']), X(a), cb.Y(2) - 34, FS['small'], COL['bit0'], True, 'CENTER', 'CENTER')
    text(sgn(L1['SoL']), X(a), cb.Y(1.2) - 36, FS['small'], AMB, True, 'CENTER', 'CENTER')
text('at rest', 84, cb.y0 + cb.h / 2, FS['small'], COL['ink'], False, 'CENTER', 'CENTER', rot=90)
for k, s in enumerate(('The density at rest: 1 without', 'voltage. A level (the numbers)', 'is the shift under its gate.')):
    text(s, RC, cb.y0 + 60 + 58 * k, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')

# ================================================================== (c) the outputs
YC = 1500
C.panel_letter('c', 60, YC, 'The bit turns the output: size and phase of the wave, (right end ' + MIN + ' left end) / 2')
SC = 740.0


def cpx(p):
    return complex(p[0], p[1])


for i, (fr, ox) in enumerate((('0.85', 750), ('0.40', 1870))):
    O = D['outputs'][fr]; F, S = O['first'], O['second']; oy = YC + 232
    q = lambda z: (ox + SC * z.real, oy - SC * z.imag)
    P0, P1 = cpx(F['P0']), cpx(F['P1'])
    text('friction time %s ps' % fr, ox - 580, YC + 128, FS['label'], COL['ink'], True, 'LEFT', 'CENTER')
    text('wall-read arm, clock %.3f' % F['clock'], ox - 580, YC + 186, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
    # the read axis: through the two outputs
    u = (P1 - P0) / abs(P1 - P0)
    arrow(q(P0 - 0.03 * u), q(P1 + 0.17 * u), LW['thin'], COL['mid'], head=22, z=0.8)
    e = q(P1 + 0.17 * u); text('read axis', e[0] + 16, e[1] + 4, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
    # the way from bit 0 to bit 1 when all levels move in steps
    line([q(cpx(v)) for v in F['path']], LW['thin'], COL['ink'], z=1.2)
    for k in range(4, 40, 4):
        a = q(cpx(F['path'][k])); b = q(cpx(S['path'][k]))
        C.circle(a[0], a[1], 7, COL['ink'], z=2.0); C.ring(b[0], b[1], 14, 3.5, COL['code2'], z=2.1, n=40)
    # the two phasors
    arrow(q(0), q(P0), LW['thick'], COL['bit0'], head=34, z=3.0)
    arrow(q(0), q(P1), LW['thick'], COL['bit1'], head=34, z=3.0)
    for z in (cpx(S['P0']), cpx(S['P1'])):
        p = q(z); C.ring(p[0], p[1], 14, 3.5, COL['code2'], z=3.4, n=40)
    C.circle(ox, oy, 9, COL['ink'], z=3.5)
    arrow((ox + 14, oy), (ox + 190, oy), LW['line'], COL['clock'], head=24, z=3.0)
    text('clock, 0\u00b0', ox + 206, oy, FS['small'], COL['clock'], True, 'LEFT', 'CENTER')
    # the angle between them
    a0, a1 = math.radians(F['phases'][0]), math.radians(F['phases'][1])
    line([q(0.21 * cmath.exp(1j * (a0 + (a1 - a0) * k / 40))) for k in range(41)], LW['thin'], COL['ink'], z=2.0)
    m = q(0.285 * cmath.exp(1j * (a0 + a1) / 2)); text('%.0f\u00b0' % F['angle'], m[0], m[1], FS['label'], COL['ink'], True, 'CENTER', 'CENTER')
    # names and numbers (two digits: the same for both codes)
    nb = lambda k: ('%.2f' % F['sizes'][k], '%.0f\u00b0' % abs(F['phases'][k]))
    for k in (0, 1):
        assert nb(k) == ('%.2f' % S['sizes'][k], '%.0f\u00b0' % abs(S['phases'][k])) and '%.0f' % F['angle'] == '%.0f' % S['angle'], 'the two codes differ in two digits'
    t0 = q(P0); text('bit 0', t0[0] - 40, t0[1] - 88, FS['small'], COL['bit0'], True, 'RIGHT', 'CENTER')
    text('%s, %s%s' % (nb(0)[0], MIN, nb(0)[1]), t0[0] - 40, t0[1] - 34, FS['small'], COL['ink'], False, 'RIGHT', 'CENTER')
    t1 = q(P1); dx = 46 + 110 * abs(P1.real / P1.imag); text('bit 1', t1[0] + dx, t1[1] - 110, FS['small'], AMB, True, 'LEFT', 'CENTER')
    text('%s, %s%s' % (nb(1)[0], MIN, nb(1)[1]), t1[0] + dx, t1[1] - 56, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')

yl = Hd - 92
arrow((60, yl), (150, yl), LW['thick'], COL['ink'], head=30, z=2); C.circle(178, yl, 7, COL['ink'], z=2)
text('first code', 204, yl, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
C.ring(492, yl, 14, 3.5, COL['code2'], z=2, n=40)
text('second code', 522, yl, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('Dots and rings between the arrows: all S gates moved from bit 0 to bit 1 in ten steps.', 880, yl, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
C.finish('F5')
