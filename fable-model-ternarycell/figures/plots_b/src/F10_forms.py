# F10 - Weights held in the gates, swapped, or in between.  (a) Cells, units and area of the three forms, on logarithmic axes, with a large chip and
# a wafer as marks.  (b) The memory traffic per token and what each form leaves of it, at three lengths of context, and the bound on tokens per
# second that the traffic sets.  (c) What each form asks of the gates.  Data: fc8_data.json, block F10.
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc8_common as C
from fc8_common import COL, FS, LW, text, line, rect

D = C.block('F10')
Wd, Hd = 2400, 2340
C.new_scene(Wd, Hd)
SM = FS['small']
GREY, DARK, INK = COL['one'], COL['mid'], COL['ink']
FRS = ('0.85', '0.40')
SH = {'0.85': 'circle', '0.40': 'triangle'}
FORMS = (('held', 'held in the gates', 'one loading for good'), ('shared', 'in between', '16 requests share a loading'), ('swapped', 'swapped', 'a loading for every token'))
num = lambda v: format(int(round(v)), ',')


def two(a, b, fmt=lambda v: '%g' % v):
    """'a / b', or one number if both print alike"""
    a, b = fmt(a), fmt(b)
    return a if a == b else '%s / %s' % (a, b)


# ================================================================== (a) cells and area
C.panel_letter('a', 60, 36, 'Cells and area of the three forms')
yl = 144
C.marker(80, yl, 'circle', DARK, r=14); C.marker(120, yl, 'triangle', DARK, r=14)
text('0.85 ps, 0.40 ps, reads back to back', 152, yl, SM, INK, False, 'LEFT', 'CENTER')
C.marker(1080, yl, 'diamond', DARK, r=14)
text('one sign of the burst per nanosecond; numbers in brackets', 1112, yl, SM, INK, False, 'LEFT', 'CENTER')
Y0, RH, H = 300, 128, 3 * 128 + 6
A = C.Chart(640, Y0, 640, H, (1.5e3, 1e11), (0, 1), xlog=True, name='cells')
B = C.Chart(1420, Y0, 900, H, (1.5e-3, 2e5), (0, 1), xlog=True, name='area')
for ch, ks, lab in ((A, (4, 6, 8, 10), 'cells (256 make a unit)'), (B, (-2, 0, 2, 4), 'area, mm\u00b2')):
    for k in ks:
        v = 10.0 ** k
        line([(ch.X(v), Y0), (ch.X(v), Y0 + H)], LW['thin'], COL['grid'], z=0.2)
        line([(ch.X(v), Y0 + H), (ch.X(v), Y0 + H + 12)], LW['thin'], INK, z=2)
        C.mtext({-2: '0.01', 0: '1', 2: '100', 4: '10,000'}[k] if ch is B else C.pow10(k), ch.X(v), Y0 + H + 20, SM, INK, False, 'CENTER', 'TOP')
    line([(ch.x0, Y0 + H), (ch.x0 + ch.w, Y0 + H)], LW['thin'], INK, z=2)
    text(lab, ch.x0 + ch.w / 2, Y0 + H + 88, SM, INK, False, 'CENTER', 'TOP')
for v, w, ax_, dx in ((D['chip_mm2'], 'a chip, %g mm\u00b2' % D['chip_mm2'], 'RIGHT', 14), (D['wafer_mm2'], 'a wafer, %d cm\u00b2' % round(D['wafer_mm2'] / 100), 'RIGHT', 14)):
    x = B.X(v)
    top = Y0 - (44 if v < 1e4 else 104)
    C.dashed_path([(x, top), (x, Y0 + H)], LW['line'] - 1, COL['bad'], dash=16, gap=12, z=1.2)
    text(w, x - dx, top + 22, SM, COL['bad'], False, ax_, 'CENTER')
where = lambda ch: dict(name=ch.name, x0=ch.x0, w=ch.w, xr=list(ch.xr), xlog=True)
for i, (key, w1, w2) in enumerate(FORMS):
    y = Y0 + 34 + i * RH
    text(w1, 60, y, SM, INK, True, 'LEFT', 'CENTER')
    text(w2, 60, y + 54, SM, DARK, False, 'LEFT', 'CENTER')
    if i:
        line([(60, y - 40), (Wd - 60, y - 40)], LW['thin'], COL['light'], z=0.4)
    q = D['forms'][key]
    if key == 'held':
        v = q['0.85']['back']['cells']
        C.marker(A.X(v), y, 'square', DARK, r=16, z=3)
        C.note_mark('cells held', 'all', v, A.X(v), y, 'x', where(A))
        C.ptext('25.6 billion cells,', A.X(v) - 34, y, SM, INK, True, 'RIGHT', 'CENTER', pad=2)
        C.ptext('100 million units', A.X(v) - 34, y + 54, SM, INK, False, 'RIGHT', 'CENTER', pad=2)
        assert v == 25598361600 and round(q['0.85']['back']['units'] / 1e6) == 100
    else:
        for fr in FRS:
            v = q[fr]['back']['cells']
            C.marker(A.X(v), y, SH[fr], DARK, r=16, z=3)
            C.note_mark('cells %s %s' % (key, fr), 'back to back', v, A.X(v), y, 'x', where(A))
        v = q['0.85']['ns']['cells']
        assert v == q['0.40']['ns']['cells']
        C.marker(A.X(v), y, 'diamond', DARK, r=16, z=3)
        C.note_mark('cells %s ns' % key, 'one sign per ns', v, A.X(v), y, 'x', where(A))
        C.ptext('%s units (%s)' % (two(q['0.85']['back']['units'], q['0.40']['back']['units'], num), num(q['0.85']['ns']['units'])), A.X(v) + 34, y, SM, INK, True, 'LEFT', 'CENTER', pad=2)
        C.ptext('%s cells (%s)' % (two(q['0.85']['back']['cells'], q['0.40']['back']['cells'], num), num(v)), A.x0 + 4, y + 54, SM, INK, False, 'LEFT', 'CENTER', pad=2)
    # the area
    xw = B.X(D['wafer_mm2'])
    for part in ('cells_mm2', 'heat_mm2', 'sources_mm2'):
        vs = [q[fr]['back'][part] for fr in FRS]
        if part == 'cells_mm2' and key == 'held':
            C.marker(B.X(vs[0]), y, 'square', DARK, r=16, z=3)
            C.note_mark('area held', 'cells', vs[0], B.X(vs[0]), y, 'x', where(B))
            C.ptext('cells: %d cm\u00b2' % round(vs[0] / 100), B.x0 + 8, y, SM, INK, True, 'LEFT', 'CENTER', pad=2)
            continue
        for fr, v in zip(FRS, vs):
            if part == 'cells_mm2':
                C.marker(B.X(v), y, SH[fr], DARK, r=15, z=3)
            C.note_mark('area %s %s %s' % (key, part, fr), 'back to back', v, B.X(v), y, 'x', where(B))
        if part == 'cells_mm2':
            v = q['0.85']['ns'][part]
            C.marker(B.X(v), y, 'diamond', DARK, r=15, z=3)
            C.note_mark('area %s ns' % key, 'one sign per ns', v, B.X(v), y, 'x', where(B))
            C.ptext(two(vs[0], vs[1], lambda v_: '%.3f' % v_), B.X(vs[0]) - 14, y + 54, SM, INK, True, 'LEFT', 'CENTER', pad=2)
        elif part == 'heat_mm2':
            C.hrange(B.X(vs[0]), B.X(vs[1]), y, INK, width=8, cap=17)
            C.ptext(two(vs[0], vs[1], num), B.X(vs[1]) + 16, y + 54, SM, INK, False, 'RIGHT', 'CENTER', pad=2)
        else:
            C.hrange(B.X(vs[0]), B.X(vs[1]), y, GREY, width=8, cap=17)
            # with its unit the number is longer than the gap between the two marks: it begins right of the chip's line, and the wafer's line pauses behind it
            C.ptext(two(vs[0] / 100, vs[1] / 100, num) + ' cm\u00b2', B.X(D['chip_mm2']) + 14, y + 54, SM, DARK, False, 'LEFT', 'CENTER', pad=2, gz=1.3)
yn = Y0 + H + 170
C.marker(80, yn, 'circle', DARK, r=14); C.marker(120, yn, 'triangle', DARK, r=14); C.marker(160, yn, 'diamond', DARK, r=14); C.marker(200, yn, 'square', DARK, r=14)
text('cells alone', 232, yn, SM, INK, False, 'LEFT', 'CENTER')
C.hrange(540, 580, yn, INK, width=8, cap=17)
text('area for the heat of the devices (100 W/cm\u00b2)', 604, yn, SM, INK, False, 'LEFT', 'CENTER')
C.hrange(1590, 1630, yn, GREY, width=8, cap=17)
text('with the sources on it, in cm\u00b2', 1654, yn, SM, INK, False, 'LEFT', 'CENTER')

# ================================================================== (b) the traffic
YB = yn + 62
C.panel_letter('b', 60, YB, 'Memory traffic per token (swapped: as on a graphics processor)')
yl = YB + 108
PAT = (('weights', 'weights', DARK, None), ('state', 'recurrent state', DARK, '/'), ('KV', 'KV cache', COL['light'], None))
x = 640
for key, w, col, pat in PAT:
    C.pbar(x, yl - 18, 56, 36, col, pat, edge=DARK)
    text(w, x + 72, yl, SM, INK, False, 'LEFT', 'CENTER')
    x += 72 + C.advance(w, SM) + 60
text('GB', 1870, yl, SM, INK, True, 'RIGHT', 'CENTER')
text('tokens/s at 3 TB/s', 2340, yl, SM, INK, True, 'RIGHT', 'CENTER')
XB, SC = 640, 1080 / 24.0
BH, BP = 40, 48
y = yl + 62
ytop = y - 26
for q in D['traffic']:
    text('context %s' % q['context'].replace('k', ' k'), 60, y, SM, INK, True, 'LEFT', 'CENTER')
    for key, w in (('swapped', 'swapped'), ('shared', 'in between'), ('held', 'held')):
        text(w, XB - 20, y, SM, INK, False, 'RIGHT', 'CENTER')
        x = XB
        wt = {'swapped': q['weights'], 'shared': q['weights'] / 16, 'held': 0.0}[key]
        assert abs(wt + q['state'] + q['KV'] - q[key]) < 2e-3 * q[key]
        for (part, _, col, pat), v in zip(PAT, (wt, q['state'], q['KV'])):
            C.pbar(x, y - BH / 2, v * SC, BH, col, pat, z=1.6, edge=DARK if (v * SC > 6) else None, lw=2.5)
            x += v * SC
        C.note_mark('traffic %s' % q['context'], key, q[key], x, y, 'x', dict(name='b', x0=XB, w=24 * SC, xr=[0, 24]))
        text('%.2f' % q[key] if q[key] < 10 else '%.1f' % q[key], 1870, y, SM, INK, False, 'RIGHT', 'CENTER')
        text(num(q['bound'][key]), 2340, y, SM, INK, key == 'held', 'RIGHT', 'CENTER')
        y += BP
    y += 20
line([(XB, ytop), (XB, y - 46)], LW['thin'], INK, z=2.4, check=False)
YBE = y - 46

# ================================================================== (c) the gates
YC = YBE + 46
C.panel_letter('c', 60, YC, 'What each form asks of the gates')
g, F = D['gates'], D['forms']
y = YC + 112
CX = (560, 1180, 1790)
for x, w in zip(CX, ('held', 'in between', 'swapped')):
    text(w, x, y, SM, INK, True, 'LEFT', 'CENTER')
line([(60, y + 34), (Wd - 60, y + 34)], LW['thin'], INK, z=1)
s2, sw = F['shared'], F['swapped']
f1 = lambda v: '%.0f' % v if v >= 10 else '%.1f' % v
ROWS = [('a weight stays', 'always', '%s ns (%s)' % (two(s2['0.85']['back']['stays_ns'], s2['0.40']['back']['stays_ns'], f1), num(s2['0.85']['ns']['stays_ns'])),
         '%s ns (%s)' % (two(sw['0.85']['back']['stays_ns'], sw['0.40']['back']['stays_ns'], f1), num(sw['0.85']['ns']['stays_ns']))),
        ('stream into a unit', 'none', '%s Gbit/s (%s)' % (two(s2['0.85']['back']['Gbit_s'], s2['0.40']['back']['Gbit_s'], num), num(s2['0.85']['ns']['Gbit_s'])),
         '%s Gbit/s (%s)' % (two(sw['0.85']['back']['Gbit_s'], sw['0.40']['back']['Gbit_s'], num), num(sw['0.85']['ns']['Gbit_s'])))]
y += 8
for r in ROWS:
    y += 58
    text(r[0], 60, y, SM, INK, True, 'LEFT', 'CENTER')
    for x, w in zip(CX, r[1:]):
        text(w, x, y, SM, INK, False, 'LEFT', 'CENTER')
y += 58
line([(60, y - 29), (Wd - 60, y - 29)], LW['thin'], COL['light'], z=0.6)
text('two levels', 60, y, SM, INK, True, 'LEFT', 'CENTER')
text('%d and %d mV on the inner S gate, right within %d to %d mV; %s electrons apart' % (g['low_mV'], g['high_mV'], g['within_mV'][0], g['within_mV'][1], num(round(g['electrons'], -2))), CX[0], y, SM, INK, False, 'LEFT', 'CENTER')
y += 58
text('holder', 60, y, SM, INK, True, 'LEFT', 'CENTER')
text('a latch between two rails, %.2f \u00b5m\u00b2 under an arm of %.2f \u00b5m\u00b2' % (g['latch_um2'], g['arm_um2']), CX[0], y, SM, INK, False, 'LEFT', 'CENTER')
y += 58
text('driver', 60, y, SM, INK, True, 'LEFT', 'CENTER')
text('none', CX[0], y, SM, INK, False, 'LEFT', 'CENTER')
text('%.0f mV on %d gates in %d to %d ps: ordinary logic' % (g['step_mV'], g['nodes_per_unit'], g['driver_ps'][0], g['driver_ps'][1]), CX[1], y, SM, INK, False, 'LEFT', 'CENTER')
y += 58
line([(60, y - 29), (Wd - 60, y - 29)], LW['thin'], COL['light'], z=0.6)
text('trim', 60, y, SM, INK, True, 'LEFT', 'CENTER')
text('%.0f bits per cell, %.0f GB in all' % (g['trim_bits'], g['settings_GB']), CX[0], y, SM, INK, False, 'LEFT', 'CENTER')
text('%.0f bits per cell of the units' % g['trim_bits'], CX[1], y, SM, INK, False, 'LEFT', 'CENTER')
y += 58
text('no holder is known; without a trim a token takes %.1f / %.1f J more' % (g['no_trim_J']['0.85'], g['no_trim_J']['0.40']), CX[0], y, SM, INK, False, 'LEFT', 'CENTER')
line([(60, y + 32), (Wd - 60, y + 32)], LW['thin'], DARK, z=1)
y += 66
text('Digital version, taps of 4 cells, trimmed, less than one wrong read per token; in brackets: one sign per ns.', 60, y, SM, DARK, False, 'LEFT', 'CENTER')
y += 56
text('(a), (c): 32 k of context, 3 TB/s; (b), in between: the tokens of all 16 requests together.', 60, y, SM, DARK, False, 'LEFT', 'CENTER')
y += 56
text('Design arithmetic (one program); levels, holder, driver and trim: physics check.', 60, y, SM, DARK, False, 'LEFT', 'CENTER')
print('FC8 F10: (b) %d, (c) %d, bottom %d of %d' % (YB, YC, y + 30, Hd))
C.finish('F10')
