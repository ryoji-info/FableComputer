# F3 - The ternary cell to scale.  (a) From above: two arms A85S of Part VII side by side on one clock line, kind P and kind N (in arm N the two
# halves of the top gate are exchanged); upper drawing: the top layer (halves of the top gate, read strips), lower drawing: the S gates under the
# sheets, set for the weight +1.  (b) Section along one arm; thickness enlarged against length.  (c) The weights as levels of the two arms, and
# what the cell adds to the strips for the two inputs, in steps.
# Drawn is the chosen form of the unit: the weight on the inner S gate alone, all outer S gates at one level.
# Every length and level comes from fc8_data.json (there with its source).  Full colour: parts that the model has, with the model's lengths along
# the arm and the model's width.  Pale: layout of the drawing (the space between the arms, how far a strip runs on).
# The finished scene is measured again: work\F3_scale.json.
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc8_common as C
from fc8_common import COL, FS, LW, V, text, stext, line, arrow, rect, srect, tint, dim_h, dashed_path, scale_bar, signed

Wd, Hd = 2400, 3040
C.new_scene(Wd, Hd)
half, wid, gapa = V('e_half'), float(V('width')), float(V('between_arms'))
cl1 = V('e_clock')[1]; st0, st1 = V('e_strip'); in0, in1 = V('e_inner'); so0, so1 = V('e_outer'); co0, co1 = V('e_contact')
HM = V('slit_mid') / 2.0
RUN, TOE = V('strip_run'), V('cont_out')
s = 0.72                                              # layout units per nm in (a)
OUT = 2.0
SMALL = FS['small']


def two(name):
    """'60 (46)': as modelled, in brackets as to be built"""
    return '%g (%g)' % (V(name), V(name + '_b'))


def metal(x, y, w, h, col, z, name, nmw=None, nmh=None, sc=s, edge=True):
    ob = srect(x, y, w, h, col, z, name, nmw, nmh, sc)
    if edge:
        C.outline(x, y, w, h, OUT, COL['ink'], z + 0.05)
    return ob


# y runs across the arms (to the right in the picture), x along the arms (down): the same view as Part VII's half adder from above
YP0, YN0 = 0.0, wid + gapa                            # left edges of the sheets of arm P and arm N
CELL = 2 * wid + gapa
xl = 430.0                                            # picture: left edge of the sheet of arm P
PX = lambda y: xl + y * s


def plan(ytop):
    return lambda x: ytop + (x + half) * s            # picture height of the place x along the arm


C.panel_letter('a', 60, 36, 'One cell from above: two arms on one clock line')
text('Lengths in nm: as modelled (as to be built, \u00d7 %g).' % V('factor'), 168, 122, SMALL, COL['mid'], False, 'LEFT', 'TOP')
sizes = ((YP0, 'P'), (YN0, 'N'))

# ================================================================== (a), upper drawing: the top layer
yA = 316.0
A = plan(yA)
xr = PX(CELL + RUN) + 46                              # column of the words at the right
text('The top layer', 60, yA - 40, FS['body'], COL['ink'], True, 'LEFT', 'CENTER')
for y0, kd in sizes:
    text('arm ' + kd, PX(y0 + wid / 2), yA - 40, FS['body'], COL['ink'], True, 'CENTER', 'CENTER')
# the clock line of the cell: two wires of opposite voltage in the space between the arms, in a layer above (layout of the drawing)
CLK = tint(COL['clock'], 0.25)
wp, wm = PX(wid + gapa * 0.33), PX(wid + gapa * 0.67)      # the wire + (left) and the wire - (right)
ytw, ybw = A(-half) - 14, A(half) + 14
text('clock line', PX(wid + gapa / 2), yA - 40, SMALL, COL['clock'], True, 'CENTER', 'CENTER')
for xw, sg in ((wp, 1), (wm, -1)):
    line([(xw, ytw), (xw, ybw)], 7, CLK, z=1.0, check=False)
    text('+' if sg > 0 else '\u2212', xw, ybw + 22, SMALL, COL['clock'], True, 'CENTER', 'CENTER')
for (xa, xb, q, xw) in ((PX(wid) - 34, wp, 90, wp), (PX(YN0) + 34, wm, 90, wm), (wp, PX(YN0) + 34, -230, wp), (PX(wid) - 34, wm, -100, wm)):
    line([(xa, A(q)), (xb, A(q))], 7, CLK, z=1.1, check=False)
    C.circle(xw, A(q), 11, COL['clock'], z=1.3)
    C.circle(xa if xb == xw else xb, A(q), 11, COL['clock'], z=1.3)
for a, b, nm in ((-st1, -st0, 'read strip L'), (st0, st1, 'read strip R')):
    rect(PX(-RUN), A(a), (CELL + 2 * RUN) * s, (b - a) * s, tint(COL['strip'], 0.60), z=0.3, name=nm + ', layout')
    for y0, kd in sizes:
        metal(PX(y0), A(a), wid * s, (b - a) * s, COL['strip'], 0.5, '(a) %s over arm %s' % (nm, kd), wid, b - a)
for y0, kd in sizes:
    for a, b, h in ((-cl1, -HM, 'TL'), (HM, cl1, 'TR')):
        metal(PX(y0), A(a), wid * s, (b - a) * s, COL['t1'], 0.5, '(a) %s of arm %s' % (h, kd), wid, b - a)
        ym = A((a + b) / 2)
        text(h, PX(y0 + wid / 2) - 66, ym, FS['panel'], COL['white'], True, 'CENTER', 'CENTER')
        C.sign_mark(PX(y0 + wid / 2) + 60, ym, V('clock_%s_%s' % (kd, h)), 34, z=1.4)


def chain(P, marks, labels, x, xpart, x2=None, whole=None):
    """dimension lines along the arm at the left: marks = places along the arm; the labels stand to the left of the line"""
    for m in marks:
        line([(xpart - 6, P(m)), (x - 12, P(m))], 2.0, COL['mid'], z=1.6)
    for a, b, lab, dy in labels:
        ya, yb = P(a), P(b)
        if yb - ya > 44:
            arrow((x, ya), (x, yb), 2.5, COL['ink'], head=14, headw=10, z=1.8, both=True)
        else:
            line([(x, ya), (x, yb)], 5.0, COL['ink'], z=1.8)
        text(lab, x - 16, (ya + yb) / 2 + dy, SMALL, COL['ink'], False, 'RIGHT', 'CENTER')
    if whole:
        for m in (marks[0], marks[-1]):
            line([(x - 12, P(m)), (x2 - 12, P(m))], 2.0, COL['mid'], z=1.6)
        arrow((x2, P(marks[0])), (x2, P(marks[-1])), 2.5, COL['ink'], head=16, headw=11, z=1.8, both=True)
        text(whole, x2 - 12, P(0), SMALL, COL['ink'], False, 'CENTER', 'BOTTOM', rot=90)


chain(A, [-half, -st0, -cl1, 0.0, cl1, st0, half],
      [(-half, -st0, two('strip'), 0), (-st0, -cl1, two('slit'), 26), (-cl1, 0.0, two('clock_half'), 0), (0.0, cl1, two('clock_half'), 0), (cl1, st0, two('slit'), -26), (st0, half, two('strip'), 0)],
      312, PX(-RUN), 112, 'whole sheet ' + two('sheet_length'))


def note(ls, y, tip, x=None, col0=None, bold0=True, lead=58):
    """words in the right column with a line to the part"""
    x = x or xr
    for k, t in enumerate(ls):
        stext(t, x, y + k * lead, SMALL, (col0 or COL['ink']) if k == 0 and bold0 else COL['mid'], k == 0 and bold0, 'LEFT', 'CENTER')
    if tip:
        line([(x - 14, y), (x - 40, y), tip], LW['thin'] - 0.5, COL['ink'], z=3.0)
        C.circle(tip[0], tip[1], 6, COL['ink'], z=3.1)


note(['Read strips, one pair', 'for the whole row'], A(-355), (PX(CELL + 50), A(-355)))
note(['Top gate in two halves:', 'the clock. The input sets', 'the sign of its burst.', 'Drawn for the input +1;', 'in arm N the halves are', 'exchanged.'], A(-355) + 156, (PX(CELL) - 30, A(-160)), col0=COL['clock'])

# ================================================================== (a), lower drawing: the S gates
yB = yA + 2 * half * s + 146
B = plan(yB)
text('Under it: the S gates, set for the weight +1', 60, yB - 40, FS['body'], COL['ink'], True, 'LEFT', 'CENTER')
word = {'H': 'high', 'L': 'low'}
hi, lo, outer = V('one_gate_levels')
lev = {'H': hi, 'L': lo}
for y0, kd in sizes:
    for a, b, nm in ((-so1, -so0, C.S_OUTL), (so0, so1, C.S_OUTR)):
        metal(PX(y0), B(a), wid * s, (b - a) * s, COL['s'], 0.5, '(a) outer S gate of arm ' + kd, wid, b - a)
        stext('%s  %s' % (nm, signed(outer)), PX(y0 + wid / 2), B((a + b) / 2) - 5, SMALL, COL['white'], False, 'CENTER', 'CENTER', base=58)
    metal(PX(y0), B(in0), wid * s, (in1 - in0) * s, COL['s'], 0.5, '(a) inner S gate of arm ' + kd, wid, in1 - in0)
    st = V('trit_+1_' + kd)
    stext(C.S_IN, PX(y0 + wid / 2) - 130, B(-140), 78, COL['white'], True, 'CENTER', 'CENTER')
    C.chip(PX(y0 + wid / 2) + 70, B(-140), '%s %s' % (word[st], signed(lev[st])), COL['plus'] if st == 'H' else COL['minus'], 230, 66, z=0.9)
    line(C.rect_pts(PX(y0 + wid / 2) + 70 - 115, B(-140) - 33, 230, 66, 12), 3.0, COL['white'], z=1.0, closed=True, check=False)      # so that the chip shows in grey, too
    text('holds the weight', PX(y0 + wid / 2), B(150), SMALL, COL['white'], True, 'CENTER', 'CENTER')
    # side contacts at the middle of both long edges, at the level of the sheet
    for ya, yb in ((y0 - TOE, y0), (y0 + wid, y0 + wid + TOE)):
        metal(PX(ya), B(co0), (yb - ya) * s, (co1 - co0) * s, COL['cont'], 1.2, '(a) side contact of arm ' + kd, None, co1 - co0)
    dashed_path([(PX(y0), B(-half)), (PX(y0 + wid), B(-half)), (PX(y0 + wid), B(half)), (PX(y0), B(half)), (PX(y0), B(-half))], 3, COL['ink'], 16, 11, z=1.3)
rect(PX(wid + TOE), B(co0 + 40), (gapa - 2 * TOE) * s, (co1 - co0 - 80) * s, tint(COL['cont'], 0.6), z=0.4, name='contact between the arms, layout')
chain(B, [-so1, -so0, in0, in1, so0, so1],
      [(-so1, -so0, two('outer_S'), 0), (-so0, in0, two('gap'), 0), (in0, in1, two('inner_S'), 0), (in1, so0, two('gap'), 0), (so0, so1, two('outer_S'), 0)], 312, PX(-TOE) + 6)
note(['Outer S gates: one level', 'for all arms and weights'], B(-340), (PX(CELL) - 60, B(-340)))
note(['Side contacts to ground,', '%s along the arm' % two('contact')], B(-340) + 150, (PX(CELL + TOE / 2), B(-40)))
note(['Inner S gate: its level', 'is the weight'], B(-340) + 300, (PX(CELL) - 60, B(120)))
note(['Dashed: the graphene', 'sheet above the gates'], B(-340) + 450, (PX(CELL), B(350)), bold0=False)
yd = B(half) + 60
for (ya, yb), lab, col in (((YP0, wid), '%g' % wid, COL['ink']), ((wid, YN0), '%g' % gapa, COL['mid']), ((YN0, CELL), '%g (width, not scaled)' % wid, COL['ink'])):
    dim_h(PX(ya), PX(yb), yd, lab, ya=B(half) + 4, above=False, color=col)
scale_bar(PX(-RUN), yd + 104, 200, s)
text('Pale parts, the clock line and the %g nm between the arms: layout of the drawing, not modelled.' % gapa, 60, yd + 166, SMALL, COL['mid'], False, 'LEFT', 'CENTER')
text('In the model the arms do not act on each other.', PX(-RUN) + 340, yd + 104, SMALL, COL['ink'], True, 'LEFT', 'CENTER')

# ================================================================== (b) section along one arm
yb0 = yd + 216
sx, sz = 1.72, 6.02                                   # layout units per nm along the arm and in height
C.panel_letter('b', 60, yb0, 'Section along one arm (P), heights enlarged %.1f times' % (sz / sx))
xm = 1010.0                                           # middle of the arm in the picture
X = lambda q: xm + q * sx
TT, TS, TB = V('t_top'), V('t_S'), 11.0
htop, hS, hB = V('h_top'), V('h_S'), V('h_back')
y00 = yb0 + 232.0                                     # picture height of the upper face of the top layer
Z = lambda h: y00 + (htop + TT - h) * sz
MARG = 24.0


def layer(ua, ub, ha, hb_, col, z, name, check=True, edge=False):
    ob = rect(X(ua), Z(hb_), (ub - ua) * sx, (hb_ - ha) * sz, col, z, name=name)
    if check:
        C.measured('(b) %s, along the arm' % name, ob, ub - ua, sx, 'x'); C.measured('(b) %s, height' % name, ob, hb_ - ha, sz, 'y')
    if edge:
        C.outline(X(ua), Z(hb_), (ub - ua) * sx, (hb_ - ha) * sz, OUT, COL['ink'], z + 0.05)


layer(-half - MARG, half + MARG, hB, htop, COL['hbn'], 0.1, 'hBN from the back gate to the top layer')
layer(-half - MARG, half + MARG, hB - TB, hB, COL['bg'], 0.3, 'back gate', check=False)
for a, b, col, nm in ((-st1, -st0, COL['strip'], 'strip L'), (-cl1, -HM, COL['t1'], 'TL'), (HM, cl1, COL['t1'], 'TR'), (st0, st1, COL['strip'], 'strip R')):
    layer(a, b, htop, htop + TT, col, 0.5, nm, edge=True)
for a, b, nm in ((-so1, -so0, 'SoL'), (in0, in1, 'Si'), (so0, so1, 'SoR')):
    layer(a, b, hS - TS, hS, COL['s'], 0.6, nm)
ob = rect(X(-half), Z(0.34 / 2) - 1.0, 2 * half * sx, 0.34 * sz + 2.0, COL['gr'], 0.7, name='sheet (a line)')
C.measured('(b) sheet, along the arm', ob, 2 * half, sx, 'x')
TC = V('t_cont')
dashed_path([(X(co0), Z(TC / 2 + 0.3)), (X(co1), Z(TC / 2 + 0.3)), (X(co1), Z(-TC / 2 - 0.3)), (X(co0), Z(-TC / 2 - 0.3)), (X(co0), Z(TC / 2 + 0.3))], 4, '#8A6A1E', 16, 9, z=1.6)
for nm, q in (('TL', -160), ('TR', 160)):
    text(nm, X(q) - 50, Z(htop + TT / 2), FS['panel'], COL['white'], True, 'CENTER', 'CENTER')
    C.sign_mark(X(q) + 50, Z(htop + TT / 2), V('clock_P_' + nm), 34, z=1.4)
text('the input: a 1-THz burst, its sign set by the data', X(0), y00 - 92, SMALL, COL['clock'], True, 'CENTER', 'CENTER')
for q in (-160, 160):
    arrow((X(q), y00 - 62), (X(q), y00 - 6), LW['line'], COL['clock'], head=22)
text('back gate, fixed voltage', X(0), Z(hB - TB / 2) + 1, SMALL, COL['white'], True, 'CENTER', 'CENTER')
xq = X(half + MARG) + 60
holds = '%s holds the weight' % C.S_IN                # its line goes to the red inner gate; it stands outside the grey bar, which is another gate
lab = [('read strip', X(355), Z(htop + TT / 2)), ('graphene sheet', X(half) - 4, Z(0)), ('outer S gate (%s)' % C.S_OUTR, X(350), Z(hS - TS / 2)), (holds, X(225), Z(hS - TS / 2))]
for k, (nm, px, py) in enumerate(lab):
    yy = Z(htop + TT / 2) - 28 + k * 74
    stext(nm, xq, yy, SMALL, COL['ink'], nm == holds, 'LEFT', 'CENTER')
    line([(xq - 12, yy), (xq - 34, yy), (px, py)], LW['thin'] - 0.5, COL['ink'], z=3.0)
    C.circle(px, py, 6, COL['ink'], z=3.1)
# the layers at the left
for t, h, k in (('%g nm hBN' % (htop - V('h_sheet')), htop / 2.0, 0), ('sheet', 0.0, 1), ('%g nm hBN' % (V('h_sheet') - hS), hS / 2.0, 2), ('%g nm hBN' % (hS - hB), (hS + hB) / 2.0, 3)):
    yy = Z(0) - 88 + k * 57
    text(t, X(-half - MARG) - 60, yy, SMALL, COL['ink'], False, 'RIGHT', 'CENTER')
    line([(X(-half - MARG) - 48, yy), (X(-half - MARG) - 30, yy), (X(-half - MARG) + 14, Z(h))], LW['thin'] - 0.5, COL['ink'], z=3.0)
    C.circle(X(-half - MARG) + 14, Z(h), 5, COL['ink'], z=3.1)
yb1 = Z(hB - TB) + 46
scale_bar(X(-half), yb1, 100, sx)
bar = rect(X(-120), yb1 - 30, 12, 10 * sz, COL['ink'], z=2.0, name='scale bar, height')
C.measured('scale bar 10 nm (height)', bar, 10, sz, 'y')
text('10 nm of height; dashed: the side contact behind the section', X(-120) + 34, yb1, SMALL, COL['ink'], False, 'LEFT', 'CENTER')

# ================================================================== (c) the table
yc = yb1 + 74
C.panel_letter('c', 60, yc, 'The weights, and what a cell adds to the strips')
cx = [170, 480, 800, 1130, 1370]
yh = yc + 128
for x, t in zip(cx, ('weight', 'arm P', 'arm N', 'input +1', 'input \u22121')):
    text(t, x, yh, SMALL, COL['clock'] if 'input' in t else COL['ink'], True, 'CENTER', 'CENTER')
line([(60, yh + 38), (1500, yh + 38)], LW['thin'], COL['mid'])
rows = [(+1, '+1', 0), (-1, '-1', 1), (0, '0_zero-high', 2), (0, '0_zero-low', 3)]
for k, (t, key, i) in enumerate(rows):
    y = yh + 88 + k * 76
    C.trit_chip(cx[0], y, t, 110, 58)
    for x, kd in ((cx[1], 'P'), (cx[2], 'N')):
        st = V('trit_%s_%s' % (key, kd))
        C.chip(x, y, '%s %s' % (word[st], signed(lev[st])), COL['plus'] if st == 'H' else COL['minus'], 250, 58)
    r = [V('cell_reads_%s_%s' % (f, c))[i] for f in ('85', '40') for c in ('first', 'second')]
    p = int(round(r[0]))
    assert all(abs(q - p) < 1e-6 for q in r) and p == t
    for x, inp in ((cx[3], 1), (cx[4], -1)):
        C.trit_chip(x, y, p * inp, 110, 58)
line([(60, yh + 88 + 4 * 76 - 34), (1500, yh + 88 + 4 * 76 - 34)], 2.0, COL['light'])
text('levels of the inner S gate', (cx[1] + cx[2]) / 2, yh + 88 + 4 * 76, SMALL, COL['mid'], False, 'CENTER', 'CENTER')
text('product, in steps', (cx[3] + cx[4]) / 2, yh + 88 + 4 * 76, SMALL, COL['mid'], False, 'CENTER', 'CENTER')
off = max(V('cell_off_%s_%s' % (f, c)) for f in ('85', '40') for c in ('first', 'second'))
g = {k: V('one_gate_%s' % k) for k in ('85_first', '85_second', '40_first', '40_second')}
xt = 1560
r85, r40 = round(g['85_first'], 2), round(g['40_first'], 2)
assert r85 == round(g['85_second'], 2) and r40 == round(g['40_second'], 2)
ls = ['Levels are shifts of the rest density:', 'high %s (%g mV), low %s (%g mV),' % (signed(hi), V('Si_mV')[1], signed(lo), V('Si_mV')[0]), 'outer gates %s (%g mV).' % (signed(outer), V('So_mV')[1]),
      'Without noise both codes read \u22121, 0 and +1', 'to %.3f steps (weight on all three gates).' % (math.ceil(off * 1000) / 1000.0), 'On the inner gate alone, as drawn, a step', 'is %.2f / %.2f of that (0.85 / 0.40 ps).' % (r85, r40)]
for k, t in enumerate(ls):
    text(t, xt, yh + 6 + k * 62, SMALL, COL['ink'] if k < 3 else COL['mid'], False, 'LEFT', 'CENTER')
C.finish('F3')
