# F10 - Where the fluid is fastest: the held states of the final design (bit 0: source-side S gate at -0.20; bit 1: +0.40) over
# the carrier period that ends at the read end of slot 4, first code. (a) density above its rest value, h - h_s, along the cell;
# (b) fluid speed u along the cell with the velocity ceiling 0.429 and a second axis in units of the Fermi velocity.
# Sources (through fc6_data.json 'f10', written by extract_data.py): gain/r3/profiles_D1.npz (dh_s020m, dh_s040p, u_s020m,
# u_s040p, x_nm, t, gate_edges_nm; 32 snapshots, 100 nodes; gain/r3/figdata_README.md); largest values over the whole held run:
# gain/r3/post_r6.json R7 (umax, umax_x_nm, umax_t_in_slot, umax_when). Time unit 0.24735 ps (BRIEF3 4.2).
# Every curve is stored data. Thin lines: every 4th snapshot; the tinted band: the range over all 32 snapshots.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc6_common as C
from fc6_common import COL, FS, LW, text, line, rect

D = C.load_data()
F = D['f10']
x = D['profiles']['x_nm']
ge = D['profiles']['gate_edges_nm']
CEIL, TU = 0.429, 0.24735
Wd, Hd = 2400, 2500
C.new_scene(Wd, Hd)
TINT = {'bit0': '#BFE3DE', 'bit1': '#F6DEA8'}
STATES = (('bit0', 'bit 0: source-side S gate at \u22120.20 (\u221254.5 mV)', 'R6s-0.20'),
          ('bit1', 'bit 1: source-side S gate at +0.40 (+109.0 mV)', 'R6s+0.40'))
XS = ((300, 820), (1330, 820))


def regions(ch, top_labels):
    for xe in (ge[1], ge[2]):
        C.dashed_path([(ch.X(xe), ch.y0), (ch.X(xe), ch.y0 + ch.h)], LW['thin'], COL['mid'], dash=12, gap=10, z=0.3)
    for a, b in ((ge[0], ge[1]), (ge[2], ge[3])):
        rect(ch.X(a), ch.y0 + ch.h - 18, ch.X(b) - ch.X(a), 14, COL['s'], z=0.6)
    if top_labels:
        for (a, b), l1, l2 in (((ge[0], ge[1]), 'source-side', 'S gate'), ((ge[1], ge[2]), '', 'gap'), ((ge[2], ge[3]), 'drain-side', 'S gate')):
            if l1:
                text(l1, ch.X((a + b) / 2), ch.y0 - 84, FS['small'], COL['s'], True, 'CENTER', 'CENTER')
            text(l2, ch.X((a + b) / 2), ch.y0 - 30, FS['small'], COL['s'] if l1 else COL['mid'], True, 'CENTER', 'CENTER')


def band_and_lines(ch, arr, col, tint):
    lo = [min(r[i] for r in arr) for i in range(len(x))]
    hi = [max(r[i] for r in arr) for i in range(len(x))]
    C.poly([ch.P(xx, v) for xx, v in zip(x, hi)] + [ch.P(xx, v) for xx, v in zip(reversed(x), reversed(lo))], tint, z=0.4)
    for r in arr[::4]:
        ch.series(x, r, col, LW['thin'], z=2.0)


def xaxis(ch):
    for v in (0, 100, 200, 300):
        line([(ch.X(v), ch.y0 + ch.h), (ch.X(v), ch.y0 + ch.h + 14)], LW['thin'], COL['ink'], z=2.0)
        text('%d' % v, ch.X(v), ch.y0 + ch.h + 22, FS['small'], COL['ink'], False, 'CENTER', 'TOP')
    text('position (nm)', ch.x0 + ch.w / 2, ch.y0 + ch.h + 90, FS['small'], COL['ink'], False, 'CENTER', 'TOP')


# ------------------------------------------------------------------ (a) density above its rest value
C.panel_letter('a', 60, 40, 'Density above its rest value along the cell, over one carrier period')
cha = []
for (key, sub, tag), (x0, w) in zip(STATES, XS):
    ch = C.Chart(x0, 330, w, 460, (0, ge[3]), (-0.45, 0.45))
    text(sub, x0, 150, FS['small'], COL[key], True, 'LEFT', 'CENTER')
    ch.frame([], [-0.4, -0.2, 0, 0.2, 0.4], None, 'density shift' if x0 < 500 else None, yfmt='%.1f', ylabel_dx=170)
    regions(ch, True)
    band_and_lines(ch, F['dh_' + key], COL[key], TINT[key])
    xaxis(ch)
    cha.append(ch)

# ------------------------------------------------------------------ (b) fluid speed
yb = 1000
C.panel_letter('b', 60, yb, 'Fluid speed along the cell (the drift included) against the velocity ceiling')
for (key, sub, tag), (x0, w) in zip(STATES, XS):
    ch = C.Chart(x0, yb + 290, w, 520, (0, ge[3]), (-0.25, 0.47))
    text(sub, x0, yb + 110, FS['small'], COL[key], True, 'LEFT', 'CENTER')
    ch.frame([], [-0.2, 0, 0.2, 0.4], None, 'fluid speed u' if x0 < 500 else None, yfmt='%.1f', ylabel_dx=170)
    regions(ch, True)
    line([ch.P(0, CEIL), ch.P(ge[3], CEIL)], LW['thick'], COL['ink'], z=1.2)
    rect(ch.X(ge[3]) - 290, ch.Y(CEIL) + 8, 284, 54, COL['white'], z=4.0)     # the gate-edge line does not run through the label
    text('velocity ceiling 0.429', ch.X(ge[3]) - 10, ch.Y(CEIL) + 34, FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
    arr = F['u_' + key]
    band_and_lines(ch, arr, COL[key], TINT[key])
    # largest value in these snapshots
    best = max(((v, i) for r in arr for i, v in enumerate(r)))
    um, iu = best
    C.marker(ch.X(x[iu]), ch.Y(um), 'circle', COL['ink'], r=13, z=3.4)
    rm = F['run_max'][tag]
    lines_ = ['largest here: %.3f at %.0f nm' % (um, x[iu]),
              'whole run: %.3f at %.0f nm,' % (rm['umax'], rm['x_nm']),
              '%.1f ps after the slot start (%s)' % (rm['t_in_slot'] * TU, rm['when'])]
    C.multiline(lines_, ch.x0, ch.y0 + ch.h + 170, FS['small'], COL['ink'])
    xaxis(ch)
    if x0 > 1000:   # second axis in units of the Fermi velocity
        x1 = ch.x0 + ch.w
        line([(x1, ch.y0), (x1, ch.y0 + ch.h)], LW['thin'], COL['ink'], z=2.0)
        for v in (-0.5, 0, 0.5, 1.0):
            line([(x1, ch.Y(v * CEIL)), (x1 + 14, ch.Y(v * CEIL))], LW['thin'], COL['ink'], z=2.0)
            text('%g' % v, x1 + 24, ch.Y(v * CEIL), FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
        text('u / Fermi velocity', x1 + 150, ch.y0 + ch.h / 2, FS['label'], COL['ink'], False, 'CENTER', 'CENTER', rot=90)
C.multiline(['In-model, first code; held states of the final design (0.5 of the threshold, clock 0.060 through the top gate, no noise).',
             '32 snapshots over the carrier period ending at the read end of slot 4 (10.60 ps after the slot start): thin lines every 4th,',
             'the tinted band the range of all 32; black dot: the largest speed in them. Source end at 0 nm, drain end at 357.4 nm.',
             'Density in units of the rest density; speed in the model unit (the velocity ceiling is 0.429 of it).'],
            90, Hd - 290, FS['small'], COL['mid'], False, 'LEFT', 1.25)
C.finish('F10')
