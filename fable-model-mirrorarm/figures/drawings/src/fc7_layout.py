# fc7_layout.py - the half adder of two arms A85S as one list of rectangles in nm, used by D2 (exploded view and view from above) and D3.
# x runs along the arms (left end at -385, right end at +385), y across them; arm A at y = -786 ... -100, arm B at y = +100 ... +786.
# Every rectangle says whether the model has it ("model": lengths along the arm, width of the sheet) or whether it is layout of the
# drawing only ("layout": the space between the arms, leads, pads, contact fingers, ground line).  Lengths come from fc7_data.py.
from fc7_data import V

W, G = float(V('width')), float(V('between_arms'))
Y0, Y1 = G / 2.0, G / 2.0 + W                 # inner and outer edge of the sheet of arm B (arm A: the same with the other sign)
RUN = V('run_on')                             # gates run on beyond the edge of the sheet (as in D1)
CUT_IN = 12.0                                 # S gates end 12 nm beyond the inner edge (cut between the arms, as in D1)
half = V('e_half')
HM = V('slit_mid') / 2.0
st0, st1 = V('e_strip'); cl1 = V('e_clock')[1]; in0, in1 = V('e_inner'); so0, so1 = V('e_outer'); co0, co1 = V('e_contact')

# free lengths of the layout (nm)
PAD0, PAD1 = Y1 + 114.0, Y1 + 274.0           # pads of the read strips and end of the clock lines, at the outer side of arm B
SP0, SP1 = Y1 + 334.0, Y1 + 504.0             # pads of the S gates, further out
TOE = 40.0                                    # metal of a side contact next to the sheet
FIN = 60.0                                    # width of a contact finger
GX0, GX1 = -780.0, -640.0                     # ground line that joins the three fingers


def rects():
    """list of dicts: level ('back', 'S', 'sheet', 'top'), x0, x1, y0, y1, kind ('bg', 's', 'gr', 'cont', 't1', 'strip'), model (True / False), name, arm"""
    R = []

    def add(level, x0, x1, y0, y1, kind, model, name, arm=None):
        R.append(dict(level=level, x0=min(x0, x1), x1=max(x0, x1), y0=min(y0, y1), y1=max(y0, y1), kind=kind, model=model, name=name, arm=arm))
    # back gate: one plate under both arms
    add('back', -half - 45, half + 45, -Y1 - 45, Y1 + 45, 'bg', True, 'back gate')
    for arm, sg in (('A', -1), ('B', 1)):
        # S gates: under the sheet as in the model; overhang, leads and pads are layout
        for nm, a, b in (('SoL', -so1, -so0), ('Si', in0, in1), ('SoR', so0, so1)):
            add('S', a, b, sg * Y0, sg * Y1, 's', True, nm, arm)
            add('S', a, b, sg * (Y0 - CUT_IN), sg * Y0, 's', False, nm + ' overhang', arm)
            add('S', a, b, sg * Y1, sg * (Y1 + RUN), 's', False, nm + ' overhang', arm)
        for nm, a, b, pa, pb in (('SoL', -so1, -so0, -so1 - 95, -so0), ('Si', co1 + 20, in1, co1 - 20, in1), ('SoR', so0, so1, so0, so1 + 95)):
            add('S', a, b, sg * (Y1 + RUN), sg * SP0, 's', False, nm + ' lead', arm)
            add('S', pa, pb, sg * SP0, sg * SP1, 's', False, nm + ' pad', arm)
        # sheet and its side contacts
        add('sheet', -half, half, sg * Y0, sg * Y1, 'gr', True, 'sheet', arm)
        add('sheet', co0, co1, sg * Y1, sg * (Y1 + TOE), 'cont', True, 'side contact, outer edge', arm)
        add('sheet', co0, co1, sg * (Y0 - TOE), sg * Y0, 'cont', True, 'side contact, inner edge', arm)
        add('sheet', GX1, co1, sg * (Y1 + TOE), sg * (Y1 + TOE + FIN), 'cont', False, 'contact finger', arm)
    add('sheet', co0, co1, -(Y0 - TOE), Y0 - TOE, 'cont', False, 'contact finger, middle')
    add('sheet', GX1, co0, -FIN / 2, FIN / 2, 'cont', False, 'contact finger, middle')
    add('sheet', GX0, GX1, -(Y1 + TOE + FIN), Y1 + TOE + FIN, 'cont', False, 'ground line')
    # top level: the two read strips and the two halves of the clock gate run across both arms and on to pads at the outer side of arm B
    for nm, a, b, kind in (('strip L', -st1, -st0, 'strip'), ('TL', -cl1, -HM, 't1'), ('TR', HM, cl1, 't1'), ('strip R', st0, st1, 'strip')):
        for arm, sg in (('A', -1), ('B', 1)):
            add('top', a, b, sg * Y0, sg * Y1, kind, True, nm, arm)
        add('top', a, b, -Y0, Y0, kind, False, nm + ' between the arms')
        add('top', a, b, -Y1 - RUN, -Y1, kind, False, nm + ' overhang')
        if kind == 't1':
            add('top', a, b, Y1, PAD1, kind, False, nm + ' line and pad')
        else:
            add('top', a, b, Y1, PAD0, kind, False, nm + ' line')
            add('top', *((-st1 - 215, -st0) if a < 0 else (st0, st1 + 215)), PAD0, PAD1, kind, False, nm + ' pad')
    return R


if __name__ == '__main__':
    r = rects()
    print(len(r), 'rectangles; x from', min(q['x0'] for q in r), 'to', max(q['x1'] for q in r), '; y from', min(q['y0'] for q in r), 'to', max(q['y1'] for q in r))
    # no two rectangles of one level may overlap
    n = 0
    for i, a in enumerate(r):
        for b in r[i + 1:]:
            if a['level'] == b['level'] and a['x0'] < b['x1'] - 1e-9 and b['x0'] < a['x1'] - 1e-9 and a['y0'] < b['y1'] - 1e-9 and b['y0'] < a['y1'] - 1e-9:
                n += 1; print('OVERLAP', a['name'], a['arm'], '|', b['name'], b['arm'])
    print(n, 'overlaps inside a level')
