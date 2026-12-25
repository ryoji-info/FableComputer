# D1 - One arm of Part VII (A85S, the arm with the strip read) to scale, as a drawing in three views:
# (a) from above, cut away in three steps (level of the top gate, which carries the clock, and of the strips / sheet / S gates), with every length;
# (b) section along the arm, lined up under (a); (c) section across the arm, lined up beside (a) and turned by 90 degrees;
# (d) to (f) details of the sections, four times as large.  (a) to (c) have one scale in both directions, so do (d) to (f).
# Every length and height comes from fc7_data.py (there with its source).  As modelled; in brackets as to be built (times 0.76 along the arm).
# Not in the model: thickness of any metal, how the gates run on beyond the sheet, the height of the contact's metal (entries of kind L).
# The finished scene is measured again: work\D1_scale.json.
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc7_common as C
from fc7_common import COL, FS, LW, text, stext, line, arrow, rect, srect, dim_h, dim_v, leader, dashed_path, scale_bar, outline
from fc7_data import V

Wd, Hd = 2400, 3110
C.new_scene(Wd, Hd)
s = 1.7                       # layout units per nm in (a), (b), (c)
s2 = 4 * s                    # in (d), (e), (f)
half, wid = V('e_half'), V('width') / 2.0
TT, TS, TB, TC, TG = V('t_top'), V('t_S'), V('t_back'), V('t_cont'), V('t_sheet')
RUN, COUT, HM = V('run_on'), V('cont_out'), V('slit_mid') / 2.0
htop, hS, hB = V('h_top'), V('h_S'), V('h_back')
cl0, cl1 = V('e_clock'); st0, st1 = V('e_strip'); in0, in1 = V('e_inner'); so0, so1 = V('e_outer'); co0, co1 = V('e_contact')
CUT = 40.0                    # the section (c) lies 40 nm beside the middle: inside the side contacts, beside the slit of the clock gate


def two(name):
    """'60 (46)': as modelled, in brackets as to be built"""
    return '%g (%g)' % (V(name), V(name + '_b'))


OUT = 2.0                     # thin dark outline of the metals


def metal(x, y, w, h, col, z, name, nmw, nmh, sc):
    ob = srect(x, y, w, h, col, z, name, nmw, nmh, sc)
    outline(x, y, w, h, OUT, COL['ink'], z + 0.05)
    return ob


# ================================================================== (a) from above
C.panel_letter('a', 60, 36, 'One arm from above, cut away in steps')
text('Lengths in nm: as modelled (as to be built, \u00d7 %g).' % V('factor'), 168, 122, FS['small'], COL['mid'], False, 'LEFT', 'TOP')
x0 = 290.0
xm = x0 + half * s
ytop = 396.0                                  # upper end of the drawn clock gate
ys0 = ytop + RUN * s                          # upper edge of the sheet
ym = ys0 + wid * s
X = lambda nm: xm + nm * s
Y = lambda nm: ym - nm * s                    # nm upwards from the middle line of the arm
z1, z2 = wid / 3.0, -wid / 3.0                # the two steps of the cut
MARG = 14.0
rect(X(-half - MARG), Y(wid + RUN), (2 * half + 2 * MARG) * s, (2 * wid + 2 * RUN) * s, COL['hbn'], z=0.0, name='hbn')
# step 1: level of the clock gate and the strips
h1 = (wid + RUN - z1) * s
for sg, nm in ((-1, 'TL'), (1, 'TR')):
    xa = X(-cl1) if sg < 0 else X(HM)
    metal(xa, Y(wid + RUN), (cl1 - HM) * s, h1, COL['t1'], 0.5, nm, cl1 - HM, wid + RUN - z1, s)
    xb = X(-st1) if sg < 0 else X(st0)
    metal(xb, Y(wid + RUN), (st1 - st0) * s, h1, COL['strip'], 0.5, 'strip ' + nm[-1], st1 - st0, wid + RUN - z1, s)
    xc = (xa + xa + (cl1 - HM) * s) / 2
    text(nm, xc, Y(262), 78, COL['white'], True, 'CENTER', 'CENTER')
    text('top gate,', xc, Y(208), FS['small'], COL['white'], False, 'CENTER', 'CENTER')
    text('left half (clock)' if sg < 0 else 'right half (clock)', xc, Y(174), FS['small'], COL['white'], False, 'CENTER', 'CENTER')
    text('read strip', xb + (st1 - st0) * s / 2, Y((wid + RUN + z1) / 2 - 10), FS['small'], COL['ink'], True, 'CENTER', 'CENTER', rot=90)
# hidden: edge of the sheet and the upper side contact
dashed_path([(X(-half), Y(wid)), (X(half), Y(wid))], 2.5, COL['white'], 16, 11, z=0.8)
for q in (co0, co1):
    dashed_path([(X(q), Y(wid)), (X(q), Y(wid + RUN))], 2.5, COL['white'], 16, 11, z=0.8)
# step 2: the sheet
metal(X(-half), Y(z1), 2 * half * s, (z1 - z2) * s, COL['gr'], 0.5, 'sheet', 2 * half, z1 - z2, s)
text('graphene sheet', X(-half) + 30, Y(z1) + 50, FS['small'], COL['white'], True, 'LEFT', 'CENTER')
text('both ends closed', X(half) - 30, Y(z1) + 50, FS['small'], COL['white'], False, 'RIGHT', 'CENTER')
amp = 62.0
pts = [(X(-half + 2 * half * k / 90.0), Y(0) - amp * math.sin(math.pi * (-half + 2 * half * k / 90.0) / (2 * half))) for k in range(91)]
line(pts, 5, '#FFFFFF', z=1.2, check=False)
dashed_path([(X(-half), Y(0)), (X(half), Y(0))], 2, '#9A9A9A', 14, 12, z=1.0)
text('the 1-THz wave at one moment (sketch): largest at the two ends', X(0), Y(z2) - 46, FS['small'], '#D9D9D9', False, 'CENTER', 'CENTER')
# step 3: the S gates (they run on beyond the lower, outer edge)
h3 = (z2 + wid + RUN) * s
metal(X(in0), Y(z2), (in1 - in0) * s, h3, COL['s'], 0.5, 'Si', in1 - in0, z2 + wid + RUN, s)
for sg, nm in ((-1, 'SoL'), (1, 'SoR')):
    xa = X(-so1) if sg < 0 else X(so0)
    metal(xa, Y(z2), (so1 - so0) * s, h3, COL['s'], 0.5, nm, so1 - so0, z2 + wid + RUN, s)
    stext(C.S_OUTL if sg < 0 else C.S_OUTR, xa + (so1 - so0) * s / 2, Y(z2) + 46, FS['small'], COL['white'], True, 'CENTER', 'CENTER', base=62)
    text('outer S gate', xa + (so1 - so0) * s / 2, Y(-250), FS['small'], COL['white'], False, 'CENTER', 'CENTER', rot=90)
    text('gap', X(sg * (in1 + so0) / 2), Y(-250), FS['small'], COL['ink'], False, 'CENTER', 'CENTER', rot=90)
stext(C.S_IN, X(0), Y(-190), 78, COL['white'], True, 'CENTER', 'CENTER')
text('inner S gate, in one piece', X(0), Y(-244), FS['small'], COL['white'], False, 'CENTER', 'CENTER')
# edge of the sheet in step 3 (the sheet is taken off there) and the lower side contact, at the level of the sheet
dashed_path([(X(-half), Y(z2)), (X(-half), Y(-wid)), (X(half), Y(-wid)), (X(half), Y(z2))], 3, COL['ink'], 16, 11, z=1.0)
metal(X(co0), Y(-wid), (co1 - co0) * s, COUT * s, COL['cont'], 1.2, 'side contact', co1 - co0, COUT, s)
# dimensions above: whole length, strip, slit, half of the clock gate
yT1, yT2 = 262.0, 356.0
yt = Y(wid + RUN) - 4
dim_h(X(-half), X(half), yT1, 'whole sheet ' + two('sheet_length'), ya=yt)
for sg in (-1, 1):
    dim_h(X(sg * 0), X(sg * cl1), yT2, two('clock_half'), ya=yt)
    dim_h(X(sg * cl1), X(sg * st0), yT2, two('slit'), ya=yt, inside=False, lx=X(sg * cl1) - sg * 10, ax='RIGHT' if sg > 0 else 'LEFT')
    dim_h(X(sg * st0), X(sg * st1), yT2)
    text(two('strip'), X(sg * st1) + sg * 14, yT2, FS['small'], COL['ink'], False, 'LEFT' if sg > 0 else 'RIGHT', 'CENTER')
# dimensions below: side contact, S gates
yB0, yB1 = 1772.0, 1846.0
yb = Y(-wid - RUN) + 4
dim_h(X(co0), X(co1), yB0, ya=Y(-wid - COUT) + 4)
text('side contact', X(co0) - 18, yB0, FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
text(two('contact'), X(co1) + 18, yB0, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
dim_h(X(in0), X(in1), yB1, two('inner_S'), ya=yb, above=False)
for sg in (-1, 1):
    dim_h(X(sg * in1), X(sg * so0), yB1, two('gap'), ya=yb, above=False)
    dim_h(X(sg * so0), X(sg * so1), yB1, ya=yb)
    text(two('outer_S'), X(sg * so1) + sg * 14, yB1, FS['small'], COL['ink'], False, 'LEFT' if sg > 0 else 'RIGHT', 'CENTER')
# width
dim_v(Y(wid), Y(-wid), 176, 'width of the sheet %g (not scaled)' % V('width'), xa=X(-half) - 6)
# marks of the two cuts
for sg in (-1, 1):
    xa = X(sg * half) + sg * 18
    line([(xa, Y(0)), (xa + sg * 46, Y(0))], 9, COL['ink'], z=2.0)
    text('b', xa + sg * 23, Y(0) - 34, FS['small'], COL['ink'], True, 'CENTER', 'CENTER')
line([(X(CUT), ytop - 32), (X(CUT), ytop - 4)], 9, COL['ink'], z=2.0)
text('c', X(CUT) + 22, ytop - 19, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
line([(X(CUT), Y(-wid - 8)), (X(CUT), Y(-wid - COUT + 8))], 9, COL['ink'], z=2.0)
text('c', X(CUT) - 18, Y(-wid - COUT / 2), FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
scale_bar(X(-70), Y(z1) + 50, 100, s, color=COL['white'])                 # every panel has its own scale bar


# ================================================================== the layers of a section
def stack(x_of, y_of, sc, u0, u1, tops, sheet, Sg, back, hb, tag, turned=False):
    """one section.  u runs along the cut (nm), h upwards from the sheet (nm).
    tops / Sg: list of (u0, u1, colour, name); sheet, back, hb: (u0, u1).  turned: u runs down the picture, h to the left."""
    def r(ua, ub, ha, hb_, col, z, name, check=True):
        if turned:
            xa, xb = x_of(hb_), x_of(ha); ya, yb_ = y_of(ua), y_of(ub)
        else:
            xa, xb = x_of(ua), x_of(ub); ya, yb_ = y_of(hb_), y_of(ha)
        xa, xb = min(xa, xb), max(xa, xb); ya, yb_ = min(ya, yb_), max(ya, yb_)
        ob = rect(xa, ya, xb - xa, yb_ - ya, col, z, name=name)
        if check:
            C.measured('%s %s, along the cut' % (tag, name), ob, abs(ub - ua), sc, 'y' if turned else 'x')
            C.measured('%s %s, height' % (tag, name), ob, abs(hb_ - ha), sc, 'x' if turned else 'y')
        return (xa, ya, xb - xa, yb_ - ya)
    r(hb[0], hb[1], hB, htop, COL['hbn'], 0.1, 'hBN between back gate and clock gate')
    for (ua, ub, col, name) in tops:
        q = r(ua, ub, htop, htop + TT, col, 0.4, name)
        if sc > 3:
            outline(*q, OUT, COL['ink'], 0.5)
    r(back[0], back[1], hB - TB, hB, COL['bg'], 0.4, 'back gate')
    big = sc > 3
    for (ua, ub, col, name) in Sg:            # upper face 5 nm below the sheet; in the small scale a line of 3 layout units
        r(ua, ub, hS - (TS if big else 3.0 / sc), hS, col, 0.6, name + ('' if big else ' (a line)'))
    tg = TG if big else 2.6 / sc              # the sheet is a line: 0.34 nm thick in the details, 2.6 layout units in the small scale
    r(sheet[0], sheet[1], -tg / 2, tg / 2, COL['gr'], 0.7, 'sheet (a line)')
    return r


# ================================================================== (b) along the arm
yb0 = 1926.0
C.panel_letter('b', 60, yb0, 'Along the arm, on line b')
yS = yb0 + 100 + (TT + htop) * s                       # height of the sheet in the picture
Yb = lambda h: yS - h * s
tops_b = [(-st1, -st0, COL['strip'], 'strip L'), (-cl1, -HM, COL['t1'], 'TL'), (HM, cl1, COL['t1'], 'TR'), (st0, st1, COL['strip'], 'strip R')]
Sg_b = [(-so1, -so0, COL['s'], 'SoL'), (in0, in1, COL['s'], 'Si'), (so0, so1, COL['s'], 'SoR')]
stack(X, Yb, s, 0, 0, tops_b, (-half, half), Sg_b, (-half - MARG, half + MARG), (-half - MARG, half + MARG), '(b)')
scale_bar(X(-half), Yb(hB - TB) + 32, 100, s)
# names at the right
lab = [('top gate and read strips', X(half) - 30, Yb(htop + TT / 2)), ('graphene sheet', X(half) - 4, Yb(0)), ('S gates', X(half) - 10, Yb(hS - 0.4)),
       ('back gate', X(half) - 30, Yb(hB - TB / 2))]
yl = [yS - 104, yS - 36, yS + 32, yS + 100]
for (nm, px, py), yy in zip(lab, yl):
    text(nm, 1725, yy, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
    line([(1712, yy), (1672, yy), (px, py)], LW['thin'] - 0.5, COL['ink'], z=3.0)
    C.circle(px, py, 5, COL['ink'], z=3.1)
# frames of the details
Dd = (293.0, 393.0); De = (-18.0, 90.0)
for (q, ch) in ((Dd, 'd'), (De, 'e')):
    xa, xb = X(q[0]), X(q[1])
    C.line(C.rect_pts(xa, Yb(htop + TT) - 9, xb - xa, (TT + htop - hB + TB) * s + 18), 3, COL['ink'], z=2.5, closed=True, check=False)
    text(ch, xa - 12, Yb(hB - TB) + 22, FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')

# ================================================================== (c) across the arm, turned by 90 degrees
C.panel_letter('c', 1690, 36, 'Across the arm')
text('on line c, turned by 90\u00b0', 1798, 122, FS['small'], COL['mid'], False, 'LEFT', 'TOP')
text('(%g nm beside the middle)' % CUT, 1798, 182, FS['small'], COL['mid'], False, 'LEFT', 'TOP')
xS = 1812.0                                            # the sheet in the picture; upwards = to the left (towards the plan)
Xc = lambda h: xS - h * s
stack(Xc, Y, s, 0, 0, [(-wid - RUN, wid + RUN, COL['t1'], 'TR')], (-wid, wid), [(-wid - RUN, wid + 12, COL['s'], 'Si')],
      (-wid - COUT, wid + COUT), (-wid - COUT, wid + COUT), '(c)', turned=True)
for (ua, ub) in ((-wid - COUT, -wid), (wid, wid + COUT)):
    ob = rect(Xc(TC / 2), Y(ub), TC * s, (ub - ua) * s, COL['cont'], 0.8, name='contact')
    C.measured('(c) side contact, height', ob, TC, s, 'x'); C.measured('(c) side contact, beyond the edge', ob, COUT, s, 'y')
scale_bar(Xc(htop + TT), Y(-wid - COUT) + 44, 100, s)
Df = (-391.0, -317.0)                                   # detail (f): around the lower edge of the sheet
xa, xb = Xc(htop + TT) - 9, Xc(hB - TB) + 9
C.line(C.rect_pts(xa, Y(Df[1]), xb - xa, (Df[1] - Df[0]) * s), 3, COL['ink'], z=2.5, closed=True, check=False)
text('f', xb + 14, Y(Df[1]) + 24, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
xt = 1960
labc = [(['side contact'], (Xc(0), Y(wid + 45)), Y(wid + 45)),
        (['inner edge of', 'the sheet'], (Xc(0), Y(wid)), Y(wid - 8)),
        (['outer edge'], (Xc(0), Y(-wid)), Y(-wid + 72)),
        (['top gate,', 'right half (TR)'], (Xc(htop + TT / 2), Y(170)), Y(200)),
        (['graphene sheet'], (Xc(0), Y(75)), Y(92)),
        (['inner S gate (%s)' % C.S_IN], (Xc(hS - TS / 2), Y(-5)), Y(0)),
        (['back gate'], (Xc(hB - TB / 2), Y(-85)), Y(-85)),
        (['between the layers:', '5 nm of hBN'], None, Y(-180))]
for (ls, tip, yy) in labc:
    for k, t in enumerate(ls):
        stext(t, xt, yy + k * 60, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
    if tip:
        line([(xt - 14, yy), (xt - 44, yy), tip], LW['thin'] - 0.5, COL['ink'], z=3.0)
        C.circle(tip[0], tip[1], 5, COL['ink'], z=3.1)

# ================================================================== (d) (e) (f) details, four times as large
yd = 2196.0
yT = yd + 190.0                                         # upper face of the clock gate
Yd = lambda h: yT + (htop + TT - h) * s2
xd, xe_, xf = 300.0, 1035.0, 1825.0
heads = (('d', xd, 'Right end of (b)'), ('e', xe_, 'Middle of (b)'), ('f', xf, 'Edge in (c)'))
for ch, xx, t in heads:
    text('(%s)' % ch, xx, yd, FS['title'], COL['ink'], True, 'LEFT', 'TOP')
    text(t, xx + 96, yd + 2, FS['body'], COL['ink'], True, 'LEFT', 'TOP')
# (d) the end: clock gate, slit, strip, outer S gate, closed end
XD = lambda u: xd + (u - Dd[0]) * s2
stack(XD, Yd, s2, 0, 0, [(Dd[0], cl1, COL['t1'], 'TR'), (st0, st1, COL['strip'], 'strip')], (Dd[0], half), [(so0, so1, COL['s'], 'SoR')], Dd, Dd, '(d)')
text('TR', (XD(Dd[0]) + XD(cl1)) / 2, Yd(htop + TT / 2), FS['small'], COL['white'], True, 'CENTER', 'CENTER')
text('read strip', (XD(st0) + XD(st1)) / 2, Yd(htop + TT / 2), FS['label'], COL['ink'], True, 'CENTER', 'CENTER')
dim_h(XD(cl1), XD(st0), yT - 38, two('slit'), ya=yT - 4, inside=False, lx=XD(cl1) - 8, ax='RIGHT')
dim_h(XD(st0), XD(st1), yT - 38, two('strip'), ya=yT - 4)
stext('outer S gate (%s)' % C.S_OUTR, XD(346), Yd(hB - 5.5), FS['small'], COL['white'], False, 'CENTER', 'CENTER')
line([(XD(309), Yd(hB - 3.0)), (XD(309), Yd(hS - TS / 2))], LW['thin'], COL['white'], z=3.0)
C.circle(XD(309), Yd(hS - TS / 2), 6, COL['ink'], z=3.1)
text('back gate', XD(346), Yd(hB - 14.0), FS['small'], COL['white'], True, 'CENTER', 'CENTER')
# (e) the middle: slit between the halves, the inner S gate, the side contact behind the section
XE = lambda u: xe_ + (u - De[0]) * s2
stack(XE, Yd, s2, 0, 0, [(De[0], -HM, COL['t1'], 'TL'), (HM, De[1], COL['t1'], 'TR')], De, [(De[0], De[1], COL['s'], 'Si')], De, De, '(e)')
text('TL', (XE(De[0]) + XE(-HM)) / 2, Yd(htop + TT / 2), FS['label'], COL['white'], True, 'CENTER', 'CENTER')
text('TR', (XE(HM) + XE(De[1])) / 2, Yd(htop + TT / 2), FS['label'], COL['white'], True, 'CENTER', 'CENTER')
dim_h(XE(-HM), XE(HM), yT - 38, 'slit %g' % V('slit_mid'), ya=yT - 4, inside=False, lx=XE(HM) + 10, ax='LEFT')
dashed_path([(XE(De[0]), Yd(TC / 2 + 0.3)), (XE(co1), Yd(TC / 2 + 0.3)), (XE(co1), Yd(-TC / 2 - 0.3)), (XE(De[0]), Yd(-TC / 2 - 0.3))], 4, '#8A6A1E', 16, 9, z=1.6)
stext('inner S gate (%s)' % C.S_IN, XE(38), Yd(hB - 5.5), FS['small'], COL['white'], False, 'CENTER', 'CENTER')
line([(XE(4), Yd(hB - 3.0)), (XE(4), Yd(hS - TS / 2))], LW['thin'], COL['white'], z=3.0)
C.circle(XE(4), Yd(hS - TS / 2), 6, COL['ink'], z=3.1)
text('back gate', XE(38), Yd(hB - 14.0), FS['small'], COL['white'], True, 'CENTER', 'CENTER')
# (f) the edge of the sheet with the side contact: sheet at the left, contact at the right
XF = lambda u: xf + (Df[1] - u) * s2
stack(XF, Yd, s2, 0, 0, [(-wid - RUN, Df[1], COL['t1'], 'TR')], (-wid, Df[1]), [(-wid - RUN, Df[1], COL['s'], 'Si')], Df, Df, '(f)')
ob = rect(XF(-wid), Yd(TC / 2), (-wid - Df[0]) * s2, TC * s2, COL['cont'], 0.8, name='contact')
C.measured('(f) side contact, height', ob, TC, s2, 'y')
C.outline(XF(-wid), Yd(TC / 2), (-wid - Df[0]) * s2, TC * s2, OUT, COL['ink'], 0.9)
text('TR', (XF(Df[1]) + XF(-wid - RUN)) / 2, Yd(htop + TT / 2), FS['label'], COL['white'], True, 'CENTER', 'CENTER')
stext(C.S_IN, XF(-326), Yd(hB - 5.5), FS['small'], COL['white'], False, 'CENTER', 'CENTER')
line([(XF(-320), Yd(hB - 3.0)), (XF(-320), Yd(hS - TS / 2))], LW['thin'], COL['white'], z=3.0)
C.circle(XF(-320), Yd(hS - TS / 2), 6, COL['ink'], z=3.1)
text('back gate', XF(-367.5), Yd(hB - 14.0), FS['small'], COL['white'], True, 'CENTER', 'CENTER')
text('side contact', XF(Df[0]), yT - 36, FS['small'], COL['ink'], False, 'RIGHT', 'BOTTOM')
line([(XF(-387), yT - 26), (XF(-387), Yd(0))], LW['thin'], COL['ink'], z=3.0)
C.circle(XF(-387), Yd(0), 6, COL['ink'], z=3.1)
# the layers at the left of (d)
ll = [('5 nm hBN', htop / 2.0), ('sheet', 0.0), ('5 nm hBN', hS / 2.0), ('S gate', None), ('5 nm hBN', (hS + hB) / 2.0)]
ly = [Yd(0) - 106, Yd(0) - 50, Yd(0) + 6, None, Yd(0) + 62]
for (t, h), yy in zip(ll, ly):
    if h is None:
        continue
    text(t, xd - 62, yy, FS['small'], COL['ink'], False, 'RIGHT', 'CENTER')
    line([(xd - 52, yy), (xd - 34, yy), (xd + 10, Yd(h))], LW['thin'] - 0.5, COL['ink'], z=3.0)
    C.circle(xd + 10, Yd(h), 4.5, COL['ink'], z=3.1)
ybt = Yd(hB - TB)
stext('sheet, %s and strip end here' % C.S_OUTR, XD(half), ybt + 36, FS['small'], COL['mid'], False, 'RIGHT', 'CENTER')
line([(XD(half), ybt + 8), (XD(half), Yd(htop + TT) + 2)], 2.0, COL['ink'], z=2.0)
text('dashed: side contact behind', XE(De[0]), ybt + 36, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
text('edge of the sheet', XF(-wid), ybt + 36, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')
line([(XF(-wid), ybt + 8), (XF(-wid), Yd(-TC / 2))], 2.0, COL['ink'], z=2.0)
for xx in (xd, xe_, xf):
    scale_bar(xx, ybt + 96, 10, s2)

# ================================================================== what is not in the model
yn = ybt + 150
C.multiline(['Every panel has one scale in both directions; in (b) and (c) sheet and S gates are drawn as lines. Not in the model: the thickness',
             'of the metals (drawn: %g nm, S gates %g nm, contacts %g nm) and how they run on beyond the sheet. In the model every edge is' % (TT, TS, TC),
             '%g nm wide, and at the middle the clock voltage changes its sign over %g nm: drawn sharp here, the middle as a slit.' % (V('edge_width'), V('middle_step'))],
            60, yn, FS['small'], COL['mid'], False, 'LEFT', 1.2)
C.finish('D1')
