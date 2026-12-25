# F8 - Counts and room against noise.
# (a) the way to the final arm: F (smaller of SUM and CARRY) at thermal noise and at twice the noise for seven sets, both codes;
# (b) gates on one read: two arms (wall read, strip read), three arms, seven arms, both friction times, both codes (smallest F of the thresholds;
#     for three arms also over the test with random bits and the two tests with a program bit);
# (c) F against the number of arms on one read: the design program's values and the two codes' points.
# Data: fc7_data.json, F8.  Labels of the study: M220 (Part VI's lengths), MC2 (first new arm), A85 = A40 (final arm), A85S (arm with strips).
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc7_common as C
from fc7_common import COL, FS, LW, text, line, ptext, rect

D = C.load_data()['F8']
Wd, Hd = 2400, 2930
C.new_scene(Wd, Hd)
SM = FS['small']
INK, MID, G1 = COL['ink'], COL['mid'], COL['one']
X0, XW, LX = 250, 1590, 1890
SH = {'1': 'circle', '2': 'triangle'}


def legend(x, y):
    for k, (sc, s) in enumerate((('1', 'thermal noise'), ('2', 'twice the noise'))):
        C.mark(x + 16, y + 66 * k, SH[sc], 1, r=16); C.mark(x + 62, y + 66 * k, SH[sc], 2, r=16)
        text(s, x + 100, y + 66 * k, SM, INK, False, 'LEFT', 'CENTER')
    text('filled: first code,', x, y + 142, SM, INK, False, 'LEFT', 'CENTER')
    text('open: second code', x, y + 198, SM, INK, False, 'LEFT', 'CENTER')


def points(ch, xc, row, d=0.13):
    for sc in ('1', '2'):
        for code, key, o in ((1, 'first', -d), (2, 'second', d)):
            q = row[key][sc]
            w = q['wrong']
            assert sum(w if isinstance(w, list) else w.values()) == 0 and q['slots'] == (2048 if row.get('n') == 3 else 1024) and q['lost'] == 0
            C.mark(ch.X(xc + o), ch.Y(q['F']), SH[sc], code, r=16)


# =================================================================== (a)
C.panel_letter('a', 60, 36, 'The way to the final arm: F of the half adder (the smaller of SUM and CARRY)')
text('Part VI\u2019s read with two ports. No wrong output in 1,024 slots in any set, in both codes, at either noise.', 170, 116, SM, MID, False, 'LEFT', 'TOP')
ca = C.Chart(X0, 310, XW, 420, (0, 7), (0, 40))
ca.frame([], [0, 10, 20, 30, 40], None, 'F = margin / spread', yfmt='%g', ylabel_dx=130)
names = {'M220': ('Part VI\u2019s', 'lengths'), 'MC2': ('first', 'new arm'), 'A85': ('final', 'arm'), 'A40': ('final', 'arm')}
order = ('M220-M-85', 'MC2-M-85', 'M220-G-85', 'MC2-G-85', 'A85-G-85', 'MC2-G-40', 'A40-G-40')
ra = {r['name']: r for r in D['a']['rows']}
for i, n in enumerate(order):
    points(ca, i + 0.5, ra[n])
    for k, s in enumerate(names[n.split('-')[0]]):
        text(s, ca.X(i + 0.5), ca.y0 + ca.h + 18 + 54 * k, SM, INK, False, 'CENTER', 'TOP')
for a, b, s in ((0, 2, 'model\u2019s drift law'), (2, 5, 'graphene\u2019s own drift law'), (5, 7, 'graphene\u2019s own law')):
    text(s, (ca.X(a) + ca.X(b)) / 2, ca.y0 - 84, SM, INK, True, 'CENTER', 'CENTER')
    text('0.40 ps' if a == 5 else '0.85 ps', (ca.X(a) + ca.X(b)) / 2, ca.y0 - 30, SM, INK, False, 'CENTER', 'CENTER')
    if a:
        line([(ca.X(a), ca.y0 - 110), (ca.X(a), ca.y0 + ca.h + 130)], LW['thin'], COL['light'], z=0.4)
legend(LX, ca.y0 + 24)

# =================================================================== (b)
yb = 950
C.panel_letter('b', 60, yb, 'Several arms on one read: smallest F of all thresholds')
text('Final arm, graphene\u2019s own law. No wrong output or level in 1,024 slots (three arms: 2,048) in any set, in both codes, at either noise.', 170, yb + 80, SM, MID, False, 'LEFT', 'TOP')
cb = C.Chart(X0, yb + 232, XW, 420, (0, 8), (0, 40))
cb.frame([], [0, 10, 20, 30, 40], None, 'F = margin / spread', yfmt='%g', ylabel_dx=130)
lab = {'two arms, wall read': ('two arms,', 'wall read'), 'two arms, strip read': ('two arms,', 'strip read'), 'three arms': ('three', 'arms,', 'wall read'), 'seven arms': ('seven', 'arms,', 'wall read')}
i = 0
for tau in (0.85, 0.40):
    text('friction time %.2f ps' % tau, (cb.X(i) + cb.X(i + 4)) / 2, cb.y0 - 34, SM, INK, True, 'CENTER', 'CENTER')
    for w in ('two arms, wall read', 'two arms, strip read', 'three arms', 'seven arms'):
        r = [q for q in D['b']['rows'] if q['what'] == w and q['tau'] == tau][0]
        assert all(r[c][s]['wrong_level'] == 0 for c in ('first', 'second') for s in ('1', '2'))
        points(cb, i + 0.5, r, 0.14)
        for k, s in enumerate(lab[w]):
            text(s, cb.X(i + 0.5), cb.y0 + cb.h + 18 + 54 * k, SM, INK, False, 'CENTER', 'TOP')
        i += 1
line([(cb.X(4), cb.y0 - 60), (cb.X(4), cb.y0 + cb.h + 130)], LW['thin'], COL['light'], z=0.4)
legend(LX, cb.y0 + 24)

# =================================================================== (c)
yc = 1800
C.panel_letter('c', 60, yc, 'How far one read goes: F against the number of arms')
n_of = {2: 'two arms, wall read', 3: 'three arms', 7: 'seven arms'}
W2 = 760
for k, tau in enumerate(('0.85', '0.40')):
    cc = C.Chart(X0 + k * 940, yc + 180, W2, 520, (1, 16), (0, 40))
    cc.frame([2, 3, 5, 7, 9, 11, 15], [0, 10, 20, 30, 40], 'arms on one read', 'F = margin / spread' if k == 0 else None, yfmt='%g', ylabel_dx=130)
    text('friction time %s ps' % tau, cc.x0, cc.y0 - 36, SM, INK, True, 'LEFT', 'CENTER')
    q = D['c'][tau]
    for sc, ln, fn in (('1', 'line1', 'F1'), ('2', 'line2', 'F2')):
        cc.series(q['n'], q[ln], G1, LW['line'], z=2.0)
        for x, y in zip(q['n'], q[fn]):
            C.mark(cc.X(x), cc.Y(y), 'square', 0, r=9, z=2.4)
        for n, w in n_of.items():
            r = [z for z in D['b']['rows'] if z['what'] == w and abs(z['tau'] - float(tau)) < 1e-9][0]
            for code, key, o in ((1, 'first', -0.32), (2, 'second', 0.32)):
                C.mark(cc.X(n + o), cc.Y(r[key][sc]['F']), SH[sc], code, r=15, z=3.4)
    cc.hline(7, INK, LW['line'], dash=True)
    ptext('thermal noise', cc.X(8.3), cc.Y(q['line1'][5]) - 62, SM, INK, False, 'LEFT', 'CENTER')
    ptext('twice the noise', cc.X(8.3), cc.Y(q['line2'][5]) - 58 if k == 0 else cc.Y(2.4), SM, INK, False, 'LEFT', 'CENTER')
    ptext('F = 7', cc.X(1.15), cc.Y(7) + 36, SM, INK, True, 'LEFT', 'CENTER')
ly = yc + 180 + 520 + 176
line([(60, ly), (150, ly)], LW['line'], G1); C.mark(105, ly, 'square', 0, r=10)
text('design program (one program): squares from its rows of n arms, line from the noise of one arm', 176, ly, SM, INK, False, 'LEFT', 'CENTER')
C.mark(76, ly + 62, 'circle', 1, r=15); C.mark(120, ly + 62, 'circle', 2, r=15)
text('the two codes at two, three and seven arms, as in (b)', 176, ly + 62, SM, INK, False, 'LEFT', 'CENTER')
C.dashed_path([(60, ly + 124), (150, ly + 124)], LW['line'], INK, dash=16, gap=12)
text('F = 7: about one wrong decision in 4 \u00d7 10\u00b9\u00b9 for a Gaussian (inferred)', 176, ly + 124, SM, INK, False, 'LEFT', 'CENTER')
a, b = D['c']['0.85']['largest_n_F7'], D['c']['0.40']['largest_n_F7']
text('Design program, exact settings: F is 7 or more up to %d arms at thermal noise, %d at twice the noise (0.85 ps); %d and %d (0.40 ps).' % (*a, *b),
     60, ly + 198, SM, MID, False, 'LEFT', 'CENTER')
C.finish('F8')
