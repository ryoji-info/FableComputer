# F12 - The machine: energy per token.  (a) The energy of one token by part (marks) and in all (bars), on one logarithmic axis: what every version
# needs, the electronic chain of published parts, Part IV's pumped pairs in its place at three efficiencies of the pump's source, and what exists.
# (b) What would have to be true: how much better an outer part must be, and what a law forbids.  (c) Tokens per second and what bounds them.
# Data: fc8_data.json, block F12.
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc8_common as C
from fc8_common import COL, FS, LW, text, line, rect

D = C.block('F12')
Wd, Hd = 2400, 2984
C.new_scene(Wd, Hd)
SM = FS['small']
GREY, DARK, INK, BAD = COL['one'], COL['mid'], COL['ink'], COL['bad']
FRS = ('0.85', '0.40')
SH = {'0.85': 'circle', '0.40': 'triangle'}
PALE = '#F3E3DE'


def fm(v):
    """two significant digits below 1, one decimal below 100, three significant digits above"""
    if v >= 100:
        k = 10 ** (int(math.floor(math.log10(v))) - 2)
        return format(int(round(v / k) * k), ',')
    if v >= 1:
        return '%.1f' % v
    d = 1 - int(math.floor(math.log10(v)))
    return '%.*f' % (d, v)


def two(a, b, f=fm):
    a, b = f(a), f(b)
    return a if a == b else '%s / %s' % (a, b)


# ================================================================== (a) the energy
C.panel_letter('a', 60, 36, 'Energy per token, by part and in all')
y = 140
text('Digital version, held weights, taps of 4 cells, less than one wrong read per token, 32 k of context; parts and other bars with a trim.', 60, y, SM, DARK, False, 'LEFT', 'CENTER')
y += 62
C.marker(80, y, 'circle', DARK, r=14); text('0.85 ps', 108, y, SM, INK, False, 'LEFT', 'CENTER')
C.marker(340, y, 'triangle', DARK, r=14); text('0.40 ps', 368, y, SM, INK, False, 'LEFT', 'CENTER')
C.marker(600, y, 'square', DARK, r=14); text('both', 628, y, SM, INK, False, 'LEFT', 'CENTER')
C.pbar(800, y - 16, 90, 32, DARK); C.pbar(890, y - 16, 60, 32, COL['light'], edge=DARK, lw=2.5)
text('sum: dark to 0.85 ps, light to 0.40 ps', 974, y, SM, INK, False, 'LEFT', 'CENTER')
text('J', 2340, y, SM, INK, True, 'RIGHT', 'CENTER')
Y0 = y + 38
RH, HH = 47, 58          # 27 rows and 5 headings in the height that 25 rows of 50 took before the revision
A = C.Chart(900, Y0, 1060, 100, (5e-5, 1e4), (0, 1), xlog=True, name='energy')
where = dict(name='energy', x0=A.x0, w=A.w, xr=list(A.xr), xlog=True)
ch, pu, to, ex = D['chain'], D['pumped'], D['totals'], D['exists']
P = lambda src, k: tuple(src[fr][k] for fr in FRS)
GROUPS = [
    ('In every version', 'marks', None, [
        ('memory traffic', P(ch, 'memory')), ('host, arithmetic alone', P(ch, 'host')), ('adding logic', P(ch, 'adders'))]),
    ('Electronic chain of published parts', 'marks', None, [
        ('oscillators, source of 0.2 %', P(ch, 'oscillators')), ('arms\u2019 clock, source of 0.2 %', P(ch, 'clock')), ('converters', P(ch, 'converters')), ('amplifiers', P(ch, 'amplifiers'))]),
    ('Part IV\u2019s pumped pairs in its place', 'marks', None, [
        ('pairs that feed the arms', P(pu, 'line_pairs')), ('pairs that read', P(pu, 'reader_pairs')), ('latches', P(pu, 'latches')),
        ('pump, 0.8 \u00d7 10^{-6} (published kind)', P(pu, 'pump_laser')), ('pump, 0.2 % (not published)', P(pu, 'pump_02')), ('pump, lossless source', P(pu, 'wave'))]),
    ('In all', 'bars', None, [
        ('perfect reader, source of 0.2 %', P({f: {'v': to['ideal'][f]} for f in FRS}, 'v')), ('published reader and source, no trim', P({f: {'v': to['no_trim'][f]} for f in FRS}, 'v')),
        ('the same, trimmed', P({f: {'v': to['held'][f]} for f in FRS}, 'v')), ('trimmed, swapped weights', P({f: {'v': to['swapped'][f]} for f in FRS}, 'v')),
        ('two bits per slot', P({f: {'v': to['two_bits'][f]} for f in FRS}, 'v')), ('one slot per activation', P({f: {'v': to['one_slot'][f]} for f in FRS}, 'v')),
        ('pumped, source of 0.8 \u00d7 10^{-6}', P(pu, 'sum_laser')), ('pumped, source of 0.2 %', P(pu, 'sum_02')), ('pumped, lossless source', P(pu, 'sum_ideal'))]),
    ('What exists', 'exists', None, [
        ('graphics card (Part III, external)', (ex['card'],) * 2), ('the same, new model (inferred)', (ex['card_new'],) * 2),
        ('NorthPole, 16 cards, scaled', (ex['northpole'],) * 2), ('NorthPole, 84 cards in 6 servers, scaled', (ex['northpole_84'],) * 2),
        ('Taalas HC1, scaled (maker\u2019s claim)', (ex['taalas'],) * 2)]),
]
y = Y0
ys = []
for title, kind, _, rows in GROUPS:
    y += HH
    ys.append((title, y - 6))
    for r in rows:
        y += RH
        ys.append((kind, y, r))
YE = y + 37
A.h = YE - Y0
for k in range(-4, 5):
    v = 10.0 ** k
    line([(A.X(v), Y0 + 20), (A.X(v), YE)], LW['thin'], COL['grid'], z=0.2)
    line([(A.X(v), YE), (A.X(v), YE + 12)], LW['thin'], INK, z=2)
    if k % 2 == 0:
        C.mtext({-4: '10^{-4}', -2: '0.01', 0: '1', 2: '100', 4: '10,000'}[k], A.X(v), YE + 18, SM, INK, False, 'CENTER', 'TOP')
line([(A.x0, Y0 + 20), (A.x0, YE)], LW['thin'], INK, z=2)
line([(A.x0, YE), (A.x0 + A.w, YE)], LW['thin'], INK, z=2)
text('J per token', 60, YE + 42, SM, INK, False, 'LEFT', 'CENTER')
xc = A.X(ex['card'])
C.dashed_path([(xc, Y0 + 20), (xc, YE)], LW['line'] - 1, BAD, dash=18, gap=12, z=1.2)
C.ptext('graphics card, 1.95 J', xc + 18, Y0 + HH - 6, SM, BAD, False, 'LEFT', 'CENTER', pad=4)
for item in ys:
    if len(item) == 2:
        text(item[0], 60, item[1], SM, INK, True, 'LEFT', 'CENTER')
        continue
    kind, y, (lab, (a, b)) = item
    C.mtext(lab, 100, y, SM, INK, False, 'LEFT', 'CENTER')
    pumped = lab.startswith('pump') or lab.startswith('pairs') or lab == 'latches'
    if kind == 'marks':
        if fm(a) == fm(b):
            C.marker(A.X(a), y, 'square', DARK, r=14, z=3)
            C.note_mark('part: ' + lab, 'both', a, A.X(a), y, 'x', where)
        else:
            line([(A.X(a), y), (A.X(b), y)], LW['thin'], DARK, z=2.2)
            for fr, v in zip(FRS, (a, b)):
                C.marker(A.X(v), y, SH[fr], DARK, r=14, z=3)
                C.note_mark('part: ' + lab, fr, v, A.X(v), y, 'x', where)
        text(two(a, b), 2340, y, SM, INK, False, 'RIGHT', 'CENTER')
    elif kind == 'bars':
        C.pbar(A.x0, y - 17, A.X(a) - A.x0, 34, DARK, '/' if pumped else None, edge=DARK, lw=2.5)
        C.pbar(A.X(a), y - 17, A.X(b) - A.X(a), 34, COL['light'] if not pumped else COL['white'], edge=DARK, lw=2.5)
        for fr, v in zip(FRS, (a, b)):
            C.note_mark('sum: ' + lab, fr, v, A.X(v), y, 'x', where)
        text('%s / %s' % (format(int(round(a)), ','), format(int(round(b)), ',')) if lab == 'one slot per activation' else two(a, b), 2340, y, SM, INK, True, 'RIGHT', 'CENTER')
    else:
        C.pbar(A.x0, y - 17, A.X(a) - A.x0, 34, COL['white'], edge=INK, lw=4)
        C.note_mark('exists: ' + lab, 'all', a, A.X(a), y, 'x', where)
        text('%.1f' % a if a > 2 else '%.2f' % a if a > 0.1 else '%.3f' % a, 2340, y, SM, INK, True, 'RIGHT', 'CENTER')

# ================================================================== (b) what would have to be true
YB = YE + 104
C.panel_letter('b', 60, YB, 'How much better a part must be, with a trim')
n = D['need']
F0, FW, FMAX = 640, 620, 3000.0
FX = lambda f: F0 + FW * math.log10(f) / math.log10(FMAX)
fwhere = dict(name='factor', x0=F0, w=FW, xr=[1, FMAX], xlog=True)
pc = lambda v: '%.2g' % (100 * v)
RB = [
    ('1-THz source', '0.2 \u2192 %s / %s %%' % (pc(n['0.85']['source']['card']), pc(n['0.40']['source']['card'])), [(n[fr]['source']['card_x'], n[fr]['source']['chip_x'], 1.0 / n[fr]['source']['published']) for fr in FRS]),
    ('oscillator power', '1.5 \u2192 %.2f / %.2f mW' % tuple(1e3 * n[fr]['oscillator']['card'] for fr in FRS), [(n[fr]['oscillator']['card_x'], None, None) for fr in FRS]),
    ('time per read', '%.0f / %.0f \u2192 %.0f ps' % (n['0.85']['read']['published'], n['0.40']['read']['published'], n['0.85']['read']['card']), [(n[fr]['read']['card_x'], n[fr]['read']['chip_x'], n[fr]['read']['published'] / 1.0) for fr in FRS]),
    ('all outer parts', 'together', [(n[fr]['all']['card_x'], n[fr]['all']['chip_x'], None) for fr in FRS]),
    ('pump\u2019s source, 10^{-6}', '0.8 \u2192 %s / %s' % tuple(fm(1e6 * pu[fr]['need']) for fr in FRS), [(pu[fr]['factor'], None, None) for fr in FRS]),
]
assert round(n['0.85']['read']['card']) == round(n['0.40']['read']['card']) == 22
fx = lambda f: ('%.1f' % f if f < 9.95 else fm(f) if f >= 100 else '%.0f' % f) + ' \u00d7'
y = YB + 118
yb0 = y - 34
for lab, sub, vals in RB:
    C.mtext(lab, 60, y, SM, INK, True, 'LEFT', 'CENTER')
    C.mtext(sub, 60, y + 50, SM, INK, False, 'LEFT', 'CENTER')
    for k, (fr, (card, chip, limit)) in enumerate(zip(FRS, vals)):
        yy = y + 50 * k
        if limit:
            rect(FX(limit), yy - 25, F0 + FW - FX(limit), 50, PALE, z=0.3)
            line([(FX(limit), yy - 25), (FX(limit), yy + 25)], LW['thin'], BAD, z=1.0, check=False)
            C.note_mark('limit: ' + lab, fr, limit, FX(limit), yy, 'x', fwhere)
        C.marker(F0, yy, 'square', DARK, r=10, z=3)
        C.arrow((F0, yy), (FX(card) - 12, yy), LW['thin'], DARK, head=16, z=1.4)
        C.marker(FX(card), yy, SH[fr], INK, r=14, z=3)
        C.note_mark('card: ' + lab, fr, card, FX(card), yy, 'x', fwhere)
        if card > 100:
            C.ptext(fx(card), FX(card) - 44, yy, SM, INK, True, 'RIGHT', 'CENTER', pad=6, gz=1.45)
        else:
            text(fx(card), FX(card) + 24, yy, SM, INK, True, 'LEFT', 'CENTER')
        if chip:
            C.marker(FX(chip), yy, SH[fr], BAD if limit and chip > limit else DARK, r=14, z=3, open_=True)
            C.note_mark('chip: ' + lab, fr, chip, FX(chip), yy, 'x', fwhere)
            if limit and chip < limit:
                text(fx(chip), FX(chip) - 24, yy, SM, DARK, False, 'RIGHT', 'CENTER')
            else:
                text(fx(chip), FX(chip) + 24, yy, SM, BAD if limit else DARK, False, 'LEFT', 'CENTER')
    if lab == 'oscillator power':
        assert n['0.85']['oscillator']['chip_x'] is None and n['0.40']['oscillator']['chip_x'] is None
        text('none is enough', F0 + FW, y, SM, DARK, False, 'RIGHT', 'CENTER')
        C.marker(F0 + FW - C.advance('none is enough', SM) - 28, y, 'circle', DARK, r=14, z=3, open_=True)
    y += 112
ye = y - 40
for f in (1, 10, 100, 1000):
    line([(FX(f), ye), (FX(f), ye + 12)], LW['thin'], INK, z=2)
    text(format(f, ',') + ' \u00d7', FX(f), ye + 18, SM, INK, False, 'CENTER', 'TOP')
line([(F0, ye), (F0 + FW, ye)], LW['thin'], INK, z=2)
line([(F0, yb0), (F0, ye)], LW['thin'], INK, z=0.8)
yk = ye + 118
C.marker(76, yk, 'square', DARK, r=10); text('published', 104, yk, SM, INK, False, 'LEFT', 'CENTER')
C.marker(390, yk, 'circle', INK, r=14); C.marker(430, yk, 'triangle', INK, r=14); text('to equal the graphics card, alone', 462, yk, SM, INK, False, 'LEFT', 'CENTER')
yk += 54
C.marker(76, yk, 'circle', DARK, r=14, open_=True); C.marker(116, yk, 'triangle', DARK, r=14, open_=True); text('to equal Taalas HC1, other outer parts free', 148, yk, SM, INK, False, 'LEFT', 'CENTER')
yk += 54
rect(62, yk - 20, 68, 40, PALE, z=0.6); line([(62, yk - 20), (62, yk + 20)], LW['thin'], BAD, z=1.0)
text('forbidden: above 100 %, or below one period', 148, yk, SM, BAD, False, 'LEFT', 'CENTER')

# ================================================================== (c) tokens per second
XC = 1400
C.panel_letter('c', XC, YB, 'Tokens per second')
s = D['speed']
y = YB + 118
text('allowed by', XC, y, SM, INK, False, 'LEFT', 'CENTER')
text('253 W', 2150, y, SM, INK, False, 'RIGHT', 'CENTER')
text('3 TB/s', 2340, y, SM, INK, False, 'RIGHT', 'CENTER')
line([(XC, y + 32), (2340, y + 32)], LW['thin'], INK, z=1)
n0 = lambda v: format(int(round(v)), ',') if v >= 0.95 else '%.1f' % v if v >= 0.095 else '%.2f' % v
n0_ = lambda v: '%.2f' % v if v < 0.3 else n0(v)
mh, ms = s['memory_held'], s['memory_swapped']
RC = [('perfect reader', P({f: {'v': s['ideal'][f]} for f in FRS}, 'v'), mh, n0), ('published, no trim', P({f: {'v': s['no_trim'][f]} for f in FRS}, 'v'), mh, n0),
      ('the same, trimmed', P({f: {'v': s['held'][f]} for f in FRS}, 'v'), mh, n0), ('trimmed, swapped', P({f: {'v': s['swapped'][f]} for f in FRS}, 'v'), ms, n0),
      ('two bits per slot', P({f: {'v': s['two_bits'][f]} for f in FRS}, 'v'), mh, n0), ('one slot per activation', P({f: {'v': s['one_slot'][f]} for f in FRS}, 'v'), mh, n0),
      ('pumped, 0.8 \u00d7 10^{-6}', P(pu, 'tps_laser'), mh, n0_), ('pumped, 0.2 %', P(pu, 'tps_02'), mh, n0), ('pumped, lossless', P(pu, 'tps_ideal'), mh, n0)]
y += 12
for lab, (a, b), m, f in RC:
    y += 54
    C.mtext(lab, XC, y, SM, INK, False, 'LEFT', 'CENTER')
    xr = 2150
    for t, bold in ((f(b), b < m), (' / ', False), (f(a), a < m)):
        if t == ' / ':
            text('/', xr - 14, y, SM, INK, False, 'RIGHT', 'CENTER'); xr -= 14 + C.advance('/', SM) + 14
        else:
            text(t, xr, y, SM, INK, bold, 'RIGHT', 'CENTER'); xr -= C.advance(t, SM, bold)
    text(n0(m), 2340, y, SM, INK, a > m or b > m, 'RIGHT', 'CENTER')
    C.note_mark('speed: ' + lab, 'power', a, 0, 0, 'text')
    C.note_mark('speed: ' + lab, 'power 0.40', b, 0, 0, 'text')
y += 42
line([(XC, y), (2340, y)], LW['thin'], INK, z=1)
y += 38
text('graphics card, measured', XC, y, SM, INK, False, 'LEFT', 'CENTER'); text('%.0f' % s['card'], 2340, y, SM, INK, True, 'RIGHT', 'CENTER')
y += 54
text('new model (whitepaper, p. 5)', XC, y, SM, INK, False, 'LEFT', 'CENTER'); text('%.0f' % s['card_new'], 2340, y, SM, INK, True, 'RIGHT', 'CENTER')
y += 54
text('with multi-token head (p. 7)', XC, y, SM, INK, False, 'LEFT', 'CENTER'); text('%.0f' % s['card_head'], 2340, y, SM, INK, True, 'RIGHT', 'CENTER')
y += 60
text('Bold: the smaller one, which bounds.', XC, y, SM, DARK, False, 'LEFT', 'CENTER')

yn = max(yk, y) + 70
line([(60, yn - 36), (Wd - 60, yn - 36)], LW['thin'], COL['light'], z=0.5)
text('Design arithmetic (one program) on published devices; published work; external (Part III).', 60, yn, SM, DARK, False, 'LEFT', 'CENTER')
yn += 54
text('Part IV\u2019s pair: external; its place in the unit: one program and arithmetic.', 60, yn, SM, DARK, False, 'LEFT', 'CENTER')
print('FC8 F12: (a) axis %d, (b) %d, ends (b) %d (c) %d, bottom %d of %d' % (YE, YB, yk, y, yn + 28, Hd))
C.finish('F12')
