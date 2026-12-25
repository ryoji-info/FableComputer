# F2 - What a real contact and graphene's own drift law did to the earlier half adders.
# (a) Part VI's cell with a contact resistance in the path of the wave: the wave for unequal bits at the clock that the rule chose
#     (markers) and at Part VI's own clocks (thin lines), and the wrong outputs of 1,024 slots; both codes.
# (b) Part V's pumped cell: the pump depth at the onset against the contact resistance, under both drift laws, both codes.
# (c) Part VI's half adder with its ideal source end under both laws: wave for unequal bits, F, drift gain of a small wave; both codes.
# Data: fc7_data.json, F2 (sources beside the numbers; written by extract_data.py). Labels of the study: N = no drift, D = with drift.
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc7_common as C
from fc7_common import COL, FS, LW, text, line, ptext

D = C.load_data()['F2']
Wd, Hd = 2400, 3120
C.new_scene(Wd, Hd)
SM = FS['small']
C1, C2 = COL['code1'], COL['code2']
X0, XW = 390, 1440
LX = 1890                                   # right column


def pair(x, y, shape, s, r=15):
    """legend entry: the markers of both codes side by side, then the words"""
    C.mark(x + 16, y, shape, 1, r=r); C.mark(x + 62, y, shape, 2, r=r)
    for i, q in enumerate(s if isinstance(s, tuple) else (s,)):
        text(q, x + 100, y + 56 * i, SM, COL['ink'], False, 'LEFT', 'CENTER')


# =================================================================== (a)
C.panel_letter('a', 60, 36, 'Part VI\u2019s cell with a contact resistance in the path of the wave')
text('Model\u2019s drift law, friction time 0.85 ps, thermal noise. Markers: at the clock that Part VI\u2019s rule chose for the contact.',
     170, 116, SM, COL['mid'], False, 'LEFT', 'TOP')
ch = C.Chart(X0, 226, XW, 490, (-12, 212), (0, 0.42))
ch.frame([], [0, 0.1, 0.2, 0.3, 0.4], None, 'wave for unequal bits', yfmt='%.1f', ylabel_dx=140)
RT = (0.0, 20.0, 57.2, 100.0, 150.0, 200.0)
for R in RT:
    line([(ch.X(R), ch.y0 + ch.h), (ch.X(R), ch.y0 + ch.h + 14)], LW['thin'], COL['ink'], z=2.0)
    text('%g' % R, ch.X(R), ch.y0 + ch.h + 22, SM, COL['ink'], False, 'CENTER', 'TOP')
text('contact resistance (\u03a9\u00b7\u00b5m)', ch.x0 + ch.w / 2, ch.y0 + ch.h + 84, SM, COL['ink'], False, 'CENTER', 'TOP')
# marks at 57.2 and 150
for R, ls in ((57.2, ('limit of a metal contact', 'with an abrupt end (0 K)')), (150.0, ('edge contact', 'as made'))):
    ch.vline(R, COL['mid'], LW['thin'])
    for i, s in enumerate(ls):
        ptext(s, ch.X(R) + 18, ch.y0 + 26 + i * 58, SM, COL['ink'], False, 'LEFT', 'CENTER')
# grey lines: Part VI's own clocks (held bits without noise, nine resistances); the two codes agree within 1 % and lie on each other
for d, dash in (('N', False), ('D', True)):
    h = D['a_held'][d]
    assert max(abs(a / b - 1) for a, b in zip(h['first'], h['second'])) < 0.0105
    ch.series(h['R'], h['first'], COL['one'], 4, dash=dash, z=2.2, pattern=(26, 14))
    ch.series(h['R'], h['second'], COL['one'], 4, dash=dash, z=2.3, pattern=(26, 14))
# markers: the chosen clock; points of one resistance are set apart sideways (by 4.8 ohm um from marker to marker)
rows = D['a_sets']['rows']
for d, shape in (('N', 'circle'), ('D', 'triangle')):
    for r in [q for q in rows if q['design'] == d]:
        o0 = -2.4 if r['R'] not in (57.2, 150.0) else (-7.2 if d == 'N' else 2.4)
        for code, key, o in ((1, 'first', 0.0), (2, 'second', 4.8)):
            C.mark(ch.X(r['R'] + o0 + o), ch.Y(r[key]['wave']), shape, code, r=15, z=3.2)
share = [r for r in rows if r['design'] == 'N' and r['R'] == 150.0][0]['first']['wave'] / D['a_held']['N']['first'][0]
assert abs(share - 0.140) < 0.0006
ptext('%.0f %% of the wave' % (100 * share), ch.X(150) + 18, ch.Y(0.205), SM, COL['ink'], True, 'LEFT', 'CENTER')
ptext('without a contact', ch.X(150) + 18, ch.Y(0.205) + 58, SM, COL['ink'], True, 'LEFT', 'CENTER')
line([(ch.X(150) + 40, ch.Y(0.205) + 92), (ch.X(150) - 8, ch.Y(0.041) - 24)], LW['thin'], COL['ink'], z=3.0)
# legend
ly = 262
pair(LX, ly, 'circle', 'without drift')
pair(LX, ly + 66, 'triangle', 'with drift')
text('filled: first code,', LX, ly + 142, SM, COL['ink'], False, 'LEFT', 'CENTER')
text('open: second code', LX, ly + 198, SM, COL['ink'], False, 'LEFT', 'CENTER')
text('At Part VI\u2019s clocks', LX, ly + 284, SM, COL['ink'], False, 'LEFT', 'CENTER')
text('(both codes):', LX, ly + 340, SM, COL['ink'], False, 'LEFT', 'CENTER')
line([(LX, ly + 402), (LX + 90, ly + 402)], 4, COL['one'], z=2.2)
text('no drift, 0.140', LX + 112, ly + 402, SM, COL['ink'], False, 'LEFT', 'CENTER')
C.dashed_path([(LX, ly + 460), (LX + 90, ly + 460)], 4, COL['one'], dash=26, gap=14)
text('drift, 0.060', LX + 112, ly + 460, SM, COL['ink'], False, 'LEFT', 'CENTER')
# table of the counts, column by column under the ticks
yt = ch.y0 + ch.h + 182
text('Wrong SUM / CARRY / OR of 1,024 slots (counts)', X0 - 30, yt, SM, COL['ink'], True, 'LEFT', 'CENTER')
for i, (d, nm) in enumerate((('N', 'without drift'), ('D', 'with drift'))):
    yb = yt + 68 + i * 184
    text(nm, 60, yb, SM, COL['ink'], True, 'LEFT', 'CENTER')
    text('chosen clock', LX, yb, SM, COL['mid'], False, 'LEFT', 'CENTER')
    for R in RT:
        q = [r for r in rows if r['design'] == d and r['R'] == R]
        if not q:
            text('not run', ch.X(R), yb + 86, SM, COL['mid'], False, 'CENTER', 'CENTER')
            continue
        q = q[0]
        assert q['first']['slots'] == q['second']['slots'] == 1024 and q['first']['clock'] == q['second']['clock']
        text('%.3f' % q['first']['clock'], ch.X(R), yb, SM, COL['mid'], False, 'CENTER', 'CENTER')
        for k, key in enumerate(('first', 'second')):
            w = q[key]['wrong']
            text('%d/%d/%d' % tuple(w), ch.X(R), yb + 57 * (k + 1), SM, COL['ink'], sum(w) > 0, 'CENTER', 'CENTER')
    for k, s in enumerate(('first code', 'second code')):
        text(s, X0 - 30, yb + 57 * (k + 1), SM, COL['ink'], False, 'RIGHT', 'CENTER')

# =================================================================== (b)
yb0 = 1366
C.panel_letter('b', 60, yb0, 'Part V\u2019s pumped cell: the pump depth at which a wave starts to grow')
text('The source end keeps the density; the contact resistance stands in series with it.', 170, yb0 + 80, SM, COL['mid'], False, 'LEFT', 'TOP')
cb = C.Chart(X0, yb0 + 222, XW, 450, (0, 5), (0, 0.62))
cb.frame([], [0, 0.1, 0.2, 0.3, 0.4, 0.5], None, 'pump depth at the onset', yfmt='%.1f', ylabel_dx=140)
cols = [(0.85, 0.0), (0.85, 20.0), (0.85, 57.2), (0.85, 150.0), (0.40, 0.0)]
lab = ['0 (ideal end)', '20', '57.2', '150', '0 (ideal end)']
br = D['b']['rows']
for i, (tau, R) in enumerate(cols):
    xc = i + 0.5
    text(lab[i], cb.X(xc), cb.y0 + cb.h + 20, SM, COL['ink'], False, 'CENTER', 'TOP')
    for law, shape, o0 in (('M', 'circle', -0.30), ('G', 'diamond', 0.12)):
        r = [q for q in br if q['law'] == law and q['tau'] == tau and q['R'] == R][0]
        for code, key, o in ((1, 'first', 0.0), (2, 'second', 0.18)):
            x = cb.X(xc + o0 + o)
            v = r[key]
            col = C1 if code == 1 else C2
            if v['onset'] is not None:
                C.mark(x, cb.Y(v['onset']), shape, code, r=16)
            else:
                yl = cb.Y(v['last_pumped_state'])
                if code == 1:
                    line([(x, cb.y0 + cb.h - 3), (x, yl)], LW['thin'], col, z=1.4)
                else:
                    C.dashed_path([(x, cb.y0 + cb.h - 3), (x, yl)], LW['thin'], col, dash=14, gap=10, z=1.4)
                C.cross(x, yl, 14, col, 6)
    if R in (57.2, 150.0):
        ptext('no onset', cb.X(xc), cb.Y(0.575), SM, COL['ink'], True, 'CENTER', 'CENTER')
    elif R == 20.0:
        ptext('no onset', cb.X(xc + 0.21), cb.Y(0.575), SM, COL['ink'], True, 'CENTER', 'CENTER')
line([(cb.X(4), cb.y0 - 66), (cb.X(4), cb.y0 + cb.h + 76)], LW['thin'], COL['light'], z=0.4)
text('friction time 0.85 ps', (cb.X(0) + cb.X(4)) / 2, cb.y0 - 36, SM, COL['ink'], True, 'CENTER', 'CENTER')
text('0.40 ps', cb.X(4.5), cb.y0 - 36, SM, COL['ink'], True, 'CENTER', 'CENTER')
text('contact resistance (\u03a9\u00b7\u00b5m)', cb.x0 + cb.w / 2, cb.y0 + cb.h + 84, SM, COL['ink'], False, 'CENTER', 'TOP')
ly = cb.y0 + 8
pair(LX, ly, 'circle', 'model\u2019s drift law', 16)
pair(LX, ly + 66, 'diamond', ('graphene\u2019s own', 'drift law'), 16)
C.cross(LX + 16, ly + 206, 14, C1, 6); C.cross(LX + 62, ly + 206, 14, C2, 6)
for i, s in enumerate(('no onset: the wave', 'decays at every pump', 'depth with a computed', 'rate; no pumped state', 'was found above', 'the cross')):
    text(s, LX + 100, ly + 206 + 55 * i, SM, COL['ink'], False, 'LEFT', 'CENTER')

# =================================================================== (c)
yc = 2226
C.panel_letter('c', 60, yc, 'Part VI\u2019s half adder under the two drift laws, friction time 0.85 ps')
cr = {(r['design'], r['law']): r for r in D['c']['rows']}
h150 = D['c']['held_150']
g = D['c_gain']['gain']
for r in D['c']['rows']:
    assert r['first']['wrong'] == r['second']['wrong'] == [0, 0, 0]
xl = 60
colx = (770, 1370, 1930)                       # left ends of the three columns of bars
scale = (230 / 0.4, 230 / 14.0, 200 / 6.4)    # px per unit
heads = (('wave for', 'unequal bits'), ('F, smaller of', 'SUM and CARRY'), ('drift gain of a', 'small wave (dB)'))
for x, h2 in zip(colx, heads):
    for i, s in enumerate(h2):
        text(s, x, yc + 92 + 54 * i, SM, COL['ink'], True, 'LEFT', 'TOP')
ROW, BH = 74, 27
y = yc + 214
C.swatch(1500, yc + 32, 1); text('first code', 1580, yc + 32, SM, COL['ink'], False, 'LEFT', 'CENTER')
C.swatch(1860, yc + 32, 2); text('second code', 1940, yc + 32, SM, COL['ink'], False, 'LEFT', 'CENTER')
table = [('without drift, clock 0.120', None),
         ('model\u2019s law', (cr['N', 'M'], None)), ('graphene\u2019s own law', (cr['N', 'G'], None)), ('the same, 150 \u03a9\u00b7\u00b5m', ('N', None)),
         ('with drift, clock 0.060', None),
         ('model\u2019s law', (cr['D', 'M'], g['ideal M'])), ('graphene\u2019s own law', (cr['D', 'G'], g['ideal G'])),
         ('the same, 150 \u03a9\u00b7\u00b5m', ('D', '150'))]
ytop = y + 60


def two(x, yy, k, a, b, fmt, extra=''):
    """a pair of horizontal bars (first code above, second code below) with their numbers"""
    s = scale[k]
    for v, code, dy in ((a, 1, -BH - 2), (b, 2, 2)):
        wv = max(abs(v) * s, 2)
        C.rect(x, yy + dy, wv, BH, C1 if code == 1 else C2, z=1.6)
        if code == 2 and wv > 10:
            C.rect(x + 0, yy + dy + 4, wv - 4, BH - 8, COL['white'], z=1.7)
    text((fmt % a + '; ' + fmt % b + extra).replace('-', '\u2212'), x + max(a, b, 0) * s + 18, yy, SM, COL['ink'], False, 'LEFT', 'CENTER')


for name, v in table:
    if v is None:
        text(name, xl, y + 6, SM, COL['ink'], True, 'LEFT', 'CENTER')
        y += 64
        continue
    text(name, xl + 50, y, SM, COL['ink'], False, 'LEFT', 'CENTER')
    r, gn = v
    if isinstance(r, dict):
        two(colx[0], y, 0, r['first']['wave'], r['second']['wave'], '%.3f')
        two(colx[1], y, 1, r['first']['F'], r['second']['F'], '%.1f', ' *' if r['first']['rows_lost'] else '')
        if r['first']['rows_lost']:
            assert r['first']['rows_lost'] == 1 and r['first']['slots_read'] == 1008 and r['second']['rows_lost'] == 0
    else:
        two(colx[0], y, 0, h150[r]['first'], h150[r]['second'], '%.3f')
        text('not run with noise', colx[1] + 18, y, SM, COL['mid'], False, 'LEFT', 'CENTER')
    if isinstance(gn, dict):
        two(colx[2], y, 2, gn['first'], gn['second'], '%.1f')
    elif gn == '150':
        o1 = g['150 G, one program']
        assert -0.081 < min(o1) and max(o1) < 0
        text('\u22120.1 (one program)', colx[2] + 18, y, SM, COL['mid'], False, 'LEFT', 'CENTER')
    y += ROW
for x, y1 in zip(colx, (ytop, ytop, ytop + 3 * ROW + 64)):
    line([(x, y1 - 30), (x, y - ROW + 34)], LW['thin'], COL['ink'], z=2.0)
text('Ideal source end, except where 150 \u03a9\u00b7\u00b5m stand in the path of the wave. No wrong output in 1,024 slots in any set with noise.',
     60, y + 6, SM, COL['mid'], False, 'LEFT', 'CENTER')
text('* First code: one of its 128 rows was lost, 1,008 slots read.', 60, y + 64, SM, COL['mid'], False, 'LEFT', 'CENTER')
C.finish('F2')
