# fc5_gates.py - shared builder of F5 (AND) and F6 (OR): a majority gate with a constant reference line.
# Sources: ha_jobs.py lines 27-38 (AND = MAJ(a, b, F), OR = MAJ(a, b, T)), ha_engine.py _link (linked inputs are ADDED at the
# destination cell's source clamp), ha_run.py lines 49-62 (bits are +1 / -1 along one axis), RUNLOG.txt R3 (sign rule).
# Equal input sizes: in the headline variant all gate-input links are 10 dB (ha_jobs.py ha_row, fan_db = 0).
# Wave shapes, the sizes of the sums and the equal output sizes are schematic.
import fc5_common as C
from fc5_common import COL, FS, LW, text, line, arrow, wave, rect


def gate_diagram(x, y, ref_true, ref_label, ref_sub=None, gate_label='gate cell', out_label=None):
    """Three linked inputs into one gate cell. (x, y): top-left of a 2260 x 470 area."""
    cx, cy = x + 1080, y + 40
    g = C.cell_glyph(cx, cy, 330, 170, gate_label)
    yin = g['in'][1]
    xs = x + 330
    rows = [('a', yin - 115, None), ('b', yin, None), (ref_label, yin + 115, ref_true)]
    for (lab, yy, rv) in rows:
        if rv is None:
            text(lab, x + 40, yy, FS['body'], COL['ink'], True, 'LEFT', 'CENTER')
            arrow_path = [(xs, yy), (cx - 160, yy), (cx - 40, yin + (yy - yin) * 0.25), (cx, yin + (yy - yin) * 0.25)]
            C.arrow_path(arrow_path, LW['line'], COL['ink'], head=24)
        else:
            c = COL['true'] if rv else COL['false']
            text(lab, x + 40, yy - 4, FS['body'], COL['ink'], True, 'LEFT', 'CENTER')
            if ref_sub:
                text(ref_sub, x + 40, yy + 56, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
            arrow_path = [(xs + 300, yy), (cx - 160, yy), (cx - 40, yin + (yy - yin) * 0.25), (cx, yin + (yy - yin) * 0.25)]
            C.arrow_path(arrow_path, LW['thick'], c, head=26)
    text('links 10 dB, 270°; the three inputs', cx + 165, yin + 145, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')
    text('add at the source end of the gate cell', cx + 165, yin + 205, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')
    arrow(g['out'], (cx + 330 + 300, yin), LW['line'], COL['ink'], head=26)
    if out_label:
        text(out_label, cx + 330 + 330, yin, FS['body'], COL['ink'], True, 'LEFT', 'CENTER')
    return g


def gate_3d(y, ref_true, out_label):
    """Round 2, panel (a) of F5 and F6: the hardware in 3D with the shared cell (fc5_common.cell3d).
    Three source cells (a, b and the constant of the reference line) and one gate cell; three links meet at the source end
    of the gate cell; the output leaves its drain end. Links are plain flat arrows (the model has no wiring); the cells are
    kept apart (the study's layout shares S gates between neighbours, which the cell model does not contain).
    y: top of the panel's drawing area (about 900 units tall). Returns the bottom y."""
    xs_c = 680
    rows = [('a', y + 150, None), ('b', y + 430, None), ('ref', y + 710, ref_true)]
    srcs = []
    for lab, yc, rv in rows:
        c = C.cell3d(xs_c, yc, 440, name='src_' + lab)
        srcs.append((lab, c, rv))
        xl = c['bbox'][0] - 10
        if rv is None:
            text(lab, xl, c['bbox'][1] + 60, FS['panel'], COL['ink'], True, 'RIGHT', 'CENTER')
            text('input', xl, c['bbox'][1] + 130, FS['small'], COL['mid'], False, 'RIGHT', 'CENTER')
        else:
            C.bit_chip(xl - 95, c['bbox'][1] + 60, rv, w=190, h=64)
            text('constant,', xl, c['bbox'][1] + 140, FS['small'], COL['mid'], False, 'RIGHT', 'CENTER')
            text('reference line', xl, c['bbox'][1] + 198, FS['small'], COL['mid'], False, 'RIGHT', 'CENTER')
    g = C.cell3d(1530, y + 430, 600, name='gatecell')
    text('gate cell', g['bbox'][0] + 60, g['bbox'][1] - 15, FS['body'], COL['ink'], True, 'LEFT', 'BOTTOM')
    tip = g['src']
    for lab, c, rv in srcs:
        p = c['drn']
        col = COL['ink'] if rv is None else (COL['true'] if rv else COL['false'])
        wdt = LW['line'] if rv is None else LW['thick']
        C.circle(p[0], p[1], 9, col, z=3)
        C.arrow_path([p, (p[0] + 60, p[1]), tip], wdt, col, head=28)
    # output
    q = g['drn']
    C.circle(q[0], q[1], 9, COL['ink'], z=3)
    C.arrow_path([q, (q[0] + 230, q[1])], LW['line'], COL['ink'], head=28)
    text(out_label, q[0] + 250, q[1], FS['body'], COL['ink'], True, 'LEFT', 'CENTER')
    bx = (g['bbox'][0] + g['bbox'][2]) / 2
    text('links 10 dB, 270°; the three inputs', bx, g['bbox'][3] + 55, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')
    text('add at the source end of the gate cell', bx, g['bbox'][3] + 115, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')
    yb = y + 900
    text(C.LINK_NOTE + ' · cells drawn apart, each with its own two S gates', 1200, yb, FS['small'], COL['mid'], False,
         'CENTER', 'CENTER')
    return yb


def truth_table(x, y, ref_true, name):
    """Four input cases as waves: a, b, reference, the sum at the clamp, the output."""
    cols = [('a', 300), ('b', 300), ('reference', 340), ('sum at the clamp', 620), ('output', 520)]
    xs = [x]
    for _, w in cols:
        xs.append(xs[-1] + w)
    hy = y + 40
    for (lab, w), x0 in zip(cols, xs):
        text(lab, x0 + w / 2, hy, FS['label'], COL['ink'], True, 'CENTER', 'CENTER')
    line([(x, y + 95), (xs[-1], y + 95)], LW['thin'], COL['mid'])
    rh = 205
    cases = [(False, False), (False, True), (True, False), (True, True)]
    for i, (a, b) in enumerate(cases):
        yc = y + 95 + rh * i + rh * 0.42
        ins = [a, b, ref_true]
        tot = sum(1 if v else -1 for v in ins)
        for k, v in enumerate(ins):
            x0, w = xs[k], cols[k][1]
            wave(x0 + 45, yc, w - 90, 30, 2.0, +1 if v else -1, axis=True)
            text('TRUE' if v else 'FALSE', x0 + w / 2, yc + 72, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
        # sum: grey wave, height = |sum| units of one input
        x0, w = xs[3], cols[3][1]
        wave(x0 + 60, yc, w - 300, 26 * abs(tot), 2.0, 1 if tot > 0 else -1, COL['sum'], LW['wave'], axis=True)
        text('%s%d' % ('+' if tot > 0 else '\u2212', abs(tot)), x0 + w - 150, yc, FS['body'], COL['ink'], True, 'CENTER', 'CENTER')
        # output: full-size wave of the sum's sign
        res = tot > 0
        x0, w = xs[4], cols[4][1]
        wave(x0 + 50, yc, w - 100, 62, 2.0, +1 if res else -1, axis=True, width=LW['thick'])
        text('TRUE' if res else 'FALSE', x0 + w / 2, yc + 95, FS['label'], COL['ink'], True, 'CENTER', 'CENTER')
        if i < 3:
            line([(x, y + 95 + rh * (i + 1)), (xs[-1], y + 95 + rh * (i + 1))], LW['thin'], COL['light'], z=0.4)
        # arrows between sum and output columns
        arrow((xs[4] - 95, yc), (xs[4] + 25, yc), LW['thin'], COL['mid'], head=20)
    return xs, y + 95 + rh * 4
