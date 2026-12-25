# F7 - One read, several arms: the read of every test slot in the plane of the phasor, for two, three and seven arms on one read.
# (a) the plane as it is: the outputs of the arms add; (b), (c), (d) the same plane turned so that the read axis runs to the right,
# in steps of one arm (both directions in the same scale), with the thresholds, and under every level the outputs it stands for.
# Data: fc7_data.json, block F7 (stored arm rows of both codes, read end 42.864; axes, thresholds and margins from the noise-free
# tuning rows; see its "src"). Nothing is drawn by hand except the truth tables, which are the definitions of the outputs.
import sys, os, math, cmath
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc7_common as C
from fc7_common import COL, FS, LW, text, line, arrow, rect

D = C.load_data()['F7']['sets']
CLOUD = '#7C8797'                               # one dot = one test slot (first code, thermal noise)
Wd, Hd = 2400, 2760
C.new_scene(Wd, Hd)
MIN = '\u2212'


def z_of(p):
    return complex(p[0], p[1])


# ================================================================== (a) the plane as it is
C.panel_letter('a', 60, 40, 'All reads in one plane')
text('friction time 0.85 ps,', 60, 760, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
text('first code', 60, 820, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
SC = 134.0                                      # px per unit (rest density)
OX, OY = 735, 205                               # the origin of the plane


def pa(z):
    return (OX + SC * z.real, OY - SC * z.imag)


one = D['2_0.85']['first']
P0, P1 = z_of(one['P0']), z_of(one['P1'])
ua = cmath.exp(1j * math.radians(one['theta']))
for n, key in ((2, '2_0.85'), (3, '3_0.85'), (7, '7_0.85')):
    c = D[key]['first']
    a, b = n * P0, n * P1
    arrow(pa(a - 0.30 * ua), pa(b + (0.62 if n == 7 else 0.46) * ua), LW['thin'], COL['mid'], head=20, z=0.6)      # the read axis: through the levels, at the frozen angle
    C.dots([pa(complex(x, y)) for x, y in zip(c['test']['re'], c['test']['im'])], 3.2, COL['ink'], z=2.0)
    q = pa(a - 0.38 * ua)
    text('%d arms' % n, q[0] - 8, q[1] - 10, FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
q = pa(7 * P1 + 0.62 * ua)
text('read axis', q[0] + 18, q[1] - 6, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
arrow(pa(0), pa(P0), LW['line'] + 1, COL['bit0'], head=24, z=3.0)
arrow(pa(0), pa(P1), LW['line'] + 1, COL['bit1'], head=24, z=3.0)
C.circle(OX, OY, 8, COL['ink'], z=3.5)
# the clock's direction
arrow((OX + 14, OY), (OX + 130, OY), LW['line'], COL['clock'], head=22, z=3.0)
text('clock, 0\u00b0', OX + 145, OY, FS['small'], COL['clock'], True, 'LEFT', 'CENTER')
q = pa(P0); text('bit 0', q[0] - 16, q[1] - 30, FS['small'], COL['bit0'], True, 'RIGHT', 'CENTER')
q = pa(P1); text('bit 1', q[0] + 22, q[1] - 30, FS['small'], '#9A6A00', True, 'LEFT', 'CENTER')
text('Each arm adds one', OX + 130, OY + 190, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
text('of the two arrows', OX + 130, OY + 250, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
text('(size and phase of', OX + 130, OY + 310, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
text('its output).', OX + 130, OY + 370, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')

# ================================================================== (b), (c), (d) turned planes
STEP = 236.0                                    # px between two neighbouring levels
SH = 132                                        # height of a turned plane


def turned(x0, y0, key, n):
    """one turned plane: x0 = px of level 0, y0 = its top edge"""
    d = D[key]; f, s = d['first'], d['second']
    P0, P1 = z_of(f['P0']), z_of(f['P1'])
    st = abs(P1 - P0); r = cmath.exp(-1j * math.radians(f['theta'])); z0 = n * P0 * r; ym = y0 + SH / 2

    def q(z):                                   # plane -> px: turned by the axis, level 0 of the first code at x0, one step = STEP px in both directions
        w = (z * r - z0) / st
        return (x0 + STEP * w.real, ym - STEP * w.imag)
    xa, xb = x0 - 0.42 * STEP, x0 + (n + 0.46) * STEP
    rect(xa, y0, xb - xa, SH, '#F4F4F2', z=0.05)
    arrow((xa, ym), (xb + 26, ym), LW['thin'], COL['mid'], head=20, z=0.6)
    C.dots([q(complex(x, y)) for x, y in zip(f['test']['re'], f['test']['im'])], 3.0, CLOUD, z=2.0, n=8)
    seen = set()
    for x, y in zip(f['noise_free']['re'], f['noise_free']['im']):
        p = q(complex(x, y)); k = (round(p[0]), round(p[1]))
        if k not in seen:
            seen.add(k); C.ring(p[0], p[1], 14, 3.2, COL['ink'], z=2.8, n=40)
    for c in f['c']:                            # thresholds of the first code: solid, across the axis
        w = (complex(c, 0) - z0) / st
        line([(x0 + STEP * w.real, ym - 46), (x0 + STEP * w.real, ym + 46)], LW['line'], COL['ink'], z=2.5)
    r2 = cmath.exp(1j * math.radians(s['theta']))
    for j, c in enumerate(s['c']):              # thresholds of the second code: dashed, across ITS axis, at the height of the levels
        S0, S1 = z_of(s['P0']), z_of(s['P1']); zm = ((n - j - 0.5) * S0 + (j + 0.5) * S1) / r2      # a point between the two levels, in its own turned frame
        e = [q((complex(c, zm.imag + k * 64.0 / STEP * st)) * r2) for k in (1, -1)]
        C.dashed(e[0], e[1], 4.0, COL['code2'], dash=16.4, gap=11.5, z=2.6)
    for j in range(n + 1):                      # levels of the second code from its single arms: open diamonds
        p = q((n - j) * z_of(s['P0']) + j * z_of(s['P1'])); g = 25
        line([(p[0], p[1] - g), (p[0] + g, p[1]), (p[0], p[1] + g), (p[0] - g, p[1])], 4.0, COL['code2'], z=2.9, closed=True)
    # the smallest margin: from the last threshold to the last level
    w = (complex(f['c'][-1], 0) - z0).real / st; w2 = w + f['m'][-1] / st
    arrow((x0 + STEP * w + 5, ym - 52), (x0 + STEP * w2, ym - 52), 3.5, COL['ink'], head=16, z=3.0, both=True)
    return xa, xb


def block(letter, title, xl, y, n, x0, rows, col=COL['ink']):
    """title, level numbers, the two planes, the truth table under the levels. xl: left edge; x0: px of level 0"""
    C.panel_letter(letter, xl, y, title)
    yy = y + 122
    text('level', x0 - 0.42 * STEP - 24, yy, FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
    for j in range(n + 1):
        text('%d' % j, x0 + j * STEP, yy, FS['label'], COL['ink'], True, 'CENTER', 'CENTER')
    yy += 40
    for fr in ('0.85', '0.40'):
        d = D['%d_%s' % (n, fr)]
        xa, xb = turned(x0, yy, '%d_%s' % (n, fr), n)
        text('friction time', xa - 24, yy + SH / 2 - 29, FS['small'], COL['mid'], False, 'RIGHT', 'CENTER')
        text('%s ps' % fr, xa - 24, yy + SH / 2 + 29, FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
        s = 'margin %.3f ; %.3f,  F %.1f ; %.1f' % (min(d['first']['m']), min(d['second']['m']), d['first']['F_test'], d['second']['F_test'])
        text(s, xa, yy + SH + 32, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
        yy += SH + 76
    yy += 22
    for name, vals in rows:
        text(name, x0 - 0.42 * STEP - 24, yy, FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
        for j, v in enumerate(vals):
            C.bit_chip(x0 + j * STEP, yy, v, w=110, h=56)
        yy += 70
    return yy


XB = 1330
yb = block('b', 'Two arms: the half adder', XB - 60, 40, 2, XB + 365,
           [('OR', (0, 1, 1)), ('CARRY', (0, 0, 1)), ('SUM', (0, 1, 0))])
YC = 925
yc = block('c', 'Three arms: majority gate, full adder, AND and OR', 60, YC, 3, 450,
           [('CARRY', (0, 0, 1, 1)), ('SUM', (0, 1, 0, 1))])
# the program bit: the same read as AND and as OR of the other two arms
xt, yt = 1560, YC + 122
text('CARRY is the majority gate (MAJ).', xt, yt, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('With p as the program bit it is', xt, yt + 62, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
hy = yt + 146
for x, s in ((xt + 55, 'a'), (xt + 185, 'b')):
    text(s, x, hy, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
text('p = 0: AND', xt + 400, hy, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
text('p = 1: OR', xt + 690, hy, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
line([(xt, hy + 36), (xt + 780, hy + 36)], LW['thin'], COL['mid'], z=1)
for i, (a_, b_) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))):
    y = hy + 82 + 70 * i
    C.bit_chip(xt + 55, y, a_, w=110, h=56); C.bit_chip(xt + 185, y, b_, w=110, h=56)
    C.bit_chip(xt + 400, y, int(a_ + b_ >= 2), w=110, h=56); C.bit_chip(xt + 690, y, int(a_ + b_ + 1 >= 2), w=110, h=56)
YD = 1665
yd = block('d', 'Seven arms: a count of seven', 60, YD, 7, 450,
           [('fours', [j >> 2 & 1 for j in range(8)]), ('twos', [j >> 1 & 1 for j in range(8)]), ('ones', [j & 1 for j in range(8)])])

# ================================================================== legend
yl = yd + 32
X1, X2, X3, X4 = 60, 420, 1130, 1760
text('first code:', X1, yl, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
C.dots([(X2 + 24 + 6.5 * math.cos(k * 2.4) * math.sqrt(k), yl + 6.5 * math.sin(k * 2.4) * math.sqrt(k)) for k in range(14)], 3.0, CLOUD, z=2.0, n=8)
text('a test slot, thermal noise', X2 + 66, yl, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
C.ring(X3 + 20, yl, 14, 3.2, COL['ink'], z=2.8, n=40)
text('level without noise', X3 + 56, yl, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
line([(X4 + 14, yl - 28), (X4 + 14, yl + 28)], LW['line'], COL['ink'], z=2.5)
text('threshold', X4 + 48, yl, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
y2 = yl + 66
text('second code:', X1, y2, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
g = 25
line([(X3 + 20, y2 - g), (X3 + 20 + g, y2), (X3 + 20, y2 + g), (X3 + 20 - g, y2)], 4.0, COL['code2'], z=2.9, closed=True)
text('level without noise', X3 + 56, y2, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
C.dashed((X4 + 14, y2 - 30), (X4 + 14, y2 + 30), 4.0, COL['code2'], dash=15, gap=10, z=2.6)
text('threshold', X4 + 48, y2, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
y3 = y2 + 66
text('both codes:', X1, y3, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
arrow((X2 - 24, y3), (X2 + 72, y3), 3.5, COL['ink'], head=16, z=3.0, both=True)
text('smallest margin, in units of the rest density', X2 + 92, y3, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('two numbers: first code ; second code', X3 + 300, y3, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
n2, n3, n7 = ([D['%d_%s' % (n, fr)][c]['slots'] for fr in ('0.85', '0.40') for c in ('first', 'second')] for n in (2, 3, 7))
assert set(n2 + n7) == {1024} and set(n3) == {2048} and all(D[k][c]['wrong_levels'] == 0 for k in D for c in ('first', 'second'))
text('Level: number of arms with bit 1. Test slots in each plane: 1,024, and 2,048 in (c); no wrong level in either code.', X1, y3 + 72, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
print('F7 bottom of the panels', yb, yc, yd, 'legend at', yl, 'height', Hd)
C.finish('F7')
