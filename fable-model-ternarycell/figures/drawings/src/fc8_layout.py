# fc8_layout.py - a piece of the unit (rows of cells on strip pairs, one clock line per column) as one list of rectangles in nm, used by F4.
# x runs along the arms (from row to row; in the picture down, or towards the viewer), y across them (along a row, to the right).
# Every rectangle says whether the model of the two codes has it ("model": lengths along the arm, width of the sheet) or whether it is layout
# of the drawing only: the space between arms and rows, clock lines, ground lines, tap leads, latches and readers.
# Lengths come from fc8_data.json through fc8_common.V.
from fc8_common import V

W, G, LEN = float(V('width')), float(V('between_arms')), float(V('sheet_length'))
PA, PR = W + G, LEN + G                       # pitch from arm to arm along a row, from row to row (as modelled)
half = V('e_half')
HM = V('slit_mid') / 2.0
st0, st1 = V('e_strip'); cl1 = V('e_clock')[1]; in0, in1 = V('e_inner'); so0, so1 = V('e_outer'); co0, co1 = V('e_contact')
TOE = V('cont_out')
WIRE = V('wire')                              # width of a wire of a clock line (free)
LATCH = V('latch_side')                       # side of a latch (from its published area)


def y_arm(a, arms):
    """left edge of arm a (0, 1, ...) when 'arms' arms are centred on y = 0"""
    return a * PA - (arms * PA - G) / 2.0


def x_row(r, rows):
    return (r - (rows - 1) / 2.0) * PR


def rects(rows, cells, levels, taps_of=4):
    """list of dicts: level ('elec', 'back', 'S', 'sheet', 'top', 'clock'), x0, x1, y0, y1, kind, model, name, row, arm.
    levels[row][arm] = 'H' or 'L': the level set of every arm (arm 2 c = arm P of cell c, arm 2 c + 1 = arm N)"""
    R, arms = [], 2 * cells

    def add(level, x0, x1, y0, y1, kind, model, name, row=None, arm=None, **kw):
        R.append(dict(level=level, x0=min(x0, x1), x1=max(x0, x1), y0=min(y0, y1), y1=max(y0, y1), kind=kind, model=model, name=name, row=row, arm=arm, **kw))
    ya, yb = y_arm(0, arms) - G / 2, y_arm(arms - 1, arms) + W + G / 2
    xa, xb = x_row(0, rows) - half - G / 2, x_row(rows - 1, rows) + half + G / 2
    add('elec', xa, xb, ya, yb, 'sub', False, 'tier of electronics')
    add('back', xa, xb, ya, yb, 'bg', True, 'back gate')
    for r in range(rows):
        xc = x_row(r, rows)
        for a in range(arms):
            y0 = y_arm(a, arms); y1 = y0 + W
            st = levels[r][a]
            # held weight: a latch for every arm
            add('elec', xc - LATCH / 2, xc + LATCH / 2, (y0 + y1) / 2 - LATCH / 2, (y0 + y1) / 2 + LATCH / 2, 'latch', False, 'latch', r, a, state=st)
            for nm, p, q in (('SoL', -so1, -so0), ('Si', in0, in1), ('SoR', so0, so1)):
                add('S', xc + p, xc + q, y0, y1, 's', True, nm, r, a, state=st if nm == 'Si' else None)
            add('sheet', xc - half, xc + half, y0, y1, 'gr', True, 'sheet', r, a)
            add('sheet', xc + co0, xc + co1, y0 - TOE, y0, 'cont', True, 'side contact', r, a)
            add('sheet', xc + co0, xc + co1, y1, y1 + TOE, 'cont', True, 'side contact', r, a)
            for nm, p, q, kd in (('strip L', -st1, -st0, 'strip'), ('TL', -cl1, -HM, 't1'), ('TR', HM, cl1, 't1'), ('strip R', st0, st1, 'strip')):
                add('top', xc + p, xc + q, y0, y1, kd, True, nm, r, a)
                if kd == 'strip' and a + 1 < arms and (a + 1) % (2 * taps_of):      # the strips run on inside a tap and are cut between two taps
                    add('top', xc + p, xc + q, y1, y1 + G, kd, False, nm + ' between the arms', r, a)
    for a in range(arms - 1):                                                        # ground lines in the spaces between the arms
        y1 = y_arm(a, arms) + W
        if a % 2:                                                                    # beside the clock lines: only between two cells
            add('sheet', xa, xb, y1 + G / 2 - 30, y1 + G / 2 + 30, 'cont', False, 'ground line')
    for c in range(cells):                                                           # the clock line of a column: two wires between arm P and arm N
        y1 = y_arm(2 * c, arms) + W
        for sg, u in ((+1, 0.30), (-1, 0.70)):
            add('clock', xa, xb, y1 + G * u - WIRE / 2, y1 + G * u + WIRE / 2, 'clk', False, 'clock line', None, 2 * c, sign=sg)
    n = cells // taps_of
    for r in range(rows):                                                            # one reader for every tap, under the middle of its four cells
        for t in range(n):
            y1 = y_arm((t * taps_of + taps_of // 2) * 2 - 1, arms) + W
            add('elec', x_row(r, rows) - V('reader_x') / 2, x_row(r, rows) + V('reader_x') / 2, y1 + G / 2 - V('reader_y') / 2, y1 + G / 2 + V('reader_y') / 2, 'reader', False, 'reader', r, None, tap=t)
            for sg in (-1, 1):                                                       # leads from the two strips into the space between the rows
                add('top', x_row(r, rows) + sg * half, x_row(r, rows) + sg * (half + 90), y1 + G - 25 - V('tap_lead'), y1 + G - 25, 'strip', False, 'tap lead', r, None, tap=t)
    return R


def tap_y(t, cells, taps_of=4):
    """place of tap t (0, 1, ...) along the row: the middle of its cells"""
    return y_arm((t * taps_of + taps_of // 2) * 2 - 1, 2 * cells) + W + G / 2


def overlaps(R):
    """pairs of rectangles of one level that overlap (the plates 'tier of electronics' and 'back gate' carry the others)"""
    n = []
    Q = [q for q in R if q['name'] not in ('tier of electronics', 'back gate')]
    for i, a in enumerate(Q):
        for b in Q[i + 1:]:
            if a['level'] == b['level'] and a['x0'] < b['x1'] - 1e-6 and b['x0'] < a['x1'] - 1e-6 and a['y0'] < b['y1'] - 1e-6 and b['y0'] < a['y1'] - 1e-6:
                n.append((a['name'], a['row'], a['arm'], b['name'], b['row'], b['arm']))
    return n
