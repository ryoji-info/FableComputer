# F4 - NOT: a link half a carrier period longer turns TRUE into FALSE. The NOT is a property of the link, not a cell.
# Sources: ha_run.py line 45 (delay = deg/360 carrier periods), ha_jobs.py line 51 (270 deg; NOT link 450 deg),
# RUNLOG.txt R3 (links at 270 deg pass the bit, sigma = +1; NOT = 450 deg), ha_engine.py _link (a link reads the drain of one
# cell, scales it by its loss, delays it and adds it at the source clamp of the next; it does not load the cell it reads).
# Panel (a): the shared 3D cell (fc5_common.cell3d), two cells kept apart (the study's layout shares an S gate between
# neighbours; the cell model does not contain this). Links are flat arrows: the model has no wiring. Wave shapes are schematic.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc5_common as C
from fc5_common import COL, FS, LW, text, line, arrow, wave, rect

Wd, Hd = 2400, 3090
C.new_scene(Wd, Hd, samples3d=True)
C.light3d()

# ------------------------------------------------------------ (a) the hardware in 3D, and the key of the cell symbol
C.panel_letter('a', 70, 50, 'Two cells and a link: the NOT is in the link, not in a cell')
c1 = C.cell3d(560, 420, 620, name='cell1')
c2 = C.cell3d(1840, 420, 620, name='cell2')
text('cell 1', c1['bbox'][0] + 40, c1['bbox'][1] - 10, FS['body'], COL['ink'], True, 'LEFT', 'BOTTOM')
text('cell 2', c2['bbox'][0] + 40, c2['bbox'][1] - 10, FS['body'], COL['ink'], True, 'LEFT', 'BOTTOM')
p1, p2 = c1['drn'], c2['src']
# the ordinary link: a plain flat arrow from the drain end of cell 1 to the source end of cell 2
C.arrow_path([p1, p2], LW['thick'], COL['ink'], head=30)
C.circle(p1[0], p1[1], 10, COL['ink'], z=3)
mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
text('link: 270°, 10 dB', mx, my - 80, FS['label'], COL['ink'], True, 'CENTER', 'CENTER')
# the NOT link: the same connection with half a carrier period more delay, drawn as a longer path (schematic)
ylow = 800
C.arrow_path([p1, (p1[0] + 50, p1[1]), (p1[0] + 50, ylow), (p2[0] - 50, ylow), (p2[0] - 50, p2[1]), p2], LW['line'], COL['ink'],
             head=26)
text('or the NOT link: 450°, half a carrier period (0.5 ps) more delay', 1200, ylow + 55, FS['label'], COL['ink'], True,
     'CENTER', 'CENTER')
text('drawn as a longer path (schematic); it costs no cell', 1200, ylow + 120, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')
# where the signal is read and where it enters
text('drain end of cell 1:', p1[0] + 10, 670, FS['small'], COL['ink'], True, 'RIGHT', 'CENTER')
text('the output is read here', p1[0] + 10, 728, FS['small'], COL['mid'], False, 'RIGHT', 'CENTER')
C.leader((p1[0] - 20, 638), (p1[0] - 2, p1[1] + 4))
text('source end of cell 2:', p2[0] - 10, 670, FS['small'], COL['ink'], True, 'LEFT', 'CENTER')
text('the input enters here', p2[0] - 10, 728, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
C.leader((p2[0] + 20, 638), (p2[0] + 2, p2[1] + 4))
text(C.LINK_NOTE + ' · cells drawn apart, each with its own two S gates', 1200, ylow + 190, FS['small'], COL['mid'], False,
     'CENTER', 'CENTER')
# key of the cell symbol
yk = 1150
k3 = C.cell3d(420, yk, 380, name='key3d')
text('=', 760, yk, 80, COL['ink'], True, 'CENTER', 'CENTER')
g = C.cell_glyph(840, yk - 70, 280, 140, 'cell')
text('the cell symbol of the later figures:', 1190, yk - 35, FS['label'], COL['ink'], True, 'LEFT', 'CENTER')
text('magenta mark = the pump (2 THz); red bars = the two S gates;', 1190, yk + 30, FS['small'], COL['ink'], False, 'LEFT', 'CENTER')
text('input at the left (source end), output at the right (drain end)', 1190, yk + 88, FS['small'], COL['ink'],
     False, 'LEFT', 'CENTER')
line([(70, 1335), (2330, 1335)], LW['thin'], COL['light'], z=0.3)


# ------------------------------------------------------------ (b), (c): the two links in the cell symbol
def chain(y0, letter, title, notlink):
    C.panel_letter(letter, 70, y0, title)
    yc = y0 + 300
    wave(110, yc - 95, 250, 34, 2.5, +1, axis=True)
    text('TRUE', 235, yc - 175, FS['label'], COL['ink'], True, 'CENTER', 'CENTER')
    arrow((110, yc), (440, yc), LW['line'])
    C.cell_glyph(440, yc - 75, 280, 150, 'cell 1')
    C.cell_glyph(1640, yc - 75, 280, 150, 'cell 2')
    lw = LW['thick'] if notlink else LW['line']
    arrow((720, yc), (1640, yc), lw, COL['ink'], head=30)
    if notlink:
        text('NOT link', 1180, yc - 62, FS['body'], COL['ink'], True, 'CENTER', 'CENTER')
        text('delay 5/4 period (450°), 10 dB', 1180, yc + 62, FS['label'], COL['ink'], False, 'CENTER', 'CENTER')
        text('half a period longer; no extra cell', 1180, yc + 132, FS['label'], COL['mid'], False, 'CENTER', 'CENTER')
    else:
        text('link', 1180, yc - 62, FS['body'], COL['ink'], True, 'CENTER', 'CENTER')
        text('delay 3/4 period (270°), 10 dB', 1180, yc + 62, FS['label'], COL['ink'], False, 'CENTER', 'CENTER')
    arrow((1920, yc), (2300, yc), LW['line'])
    s = -1 if notlink else +1
    wave(2010, yc - 95, 250, 34, 2.5, s, axis=True)
    text('FALSE' if notlink else 'TRUE', 2135, yc - 175, FS['label'], COL['ink'], True, 'CENTER', 'CENTER')


chain(1380, 'b', 'An ordinary link passes the bit', False)
chain(1860, 'c', 'The NOT link turns it over', True)

# ------------------------------------------------------------ (d) what arrives at the clamp of cell 2
y0 = 2340
C.panel_letter('d', 70, y0, 'What arrives at cell 2, against the same clock')
x0, x1 = 700, 2280
per = (x1 - x0) / 3.0
ya, yb = y0 + 250, y0 + 470
amp = 62
for k in range(4):
    xg = x0 + k * per
    C.dashed((xg, y0 + 170), (xg, yb + 100), LW['thin'], COL['light'], 16, 12, z=0.5)
wave(x0, ya, x1 - x0, amp, 3.0, +1, axis=True)
wave(x0, yb, x1 - x0, amp, 3.0, -1, axis=True)
text('after the 270° link', 110, ya - 30, FS['label'], COL['ink'], False, 'LEFT', 'CENTER')
text('cell 2 reads TRUE', 110, ya + 40, FS['label'], COL['ink'], True, 'LEFT', 'CENTER')
text('after the 450° link', 110, yb - 30, FS['label'], COL['ink'], False, 'LEFT', 'CENTER')
text('cell 2 reads FALSE', 110, yb + 40, FS['label'], COL['ink'], True, 'LEFT', 'CENTER')
xc1 = x0 + per * 1.25          # crest of +sin in period 2
xc2 = x0 + per * 1.75          # crest of -sin in period 2
yy = ya - amp - 40
line([(xc1, ya - amp), (xc1, yy - 10)], LW['thin'], COL['mid'], z=1)
line([(xc2, yb - amp), (xc2, yy - 10)], LW['thin'], COL['mid'], z=1)
arrow((xc1, yy), (xc2, yy), LW['thin'], COL['ink'], head=20, both=True)
text('half a period', (xc1 + xc2) / 2, yy - 40, FS['label'], COL['ink'], False, 'CENTER', 'CENTER')
ty = yb + 110
line([(x0, ty), (x1, ty)], LW['thin'], COL['mid'])
for k in range(4):
    xg = x0 + k * per
    line([(xg, ty - 12), (xg, ty + 12)], LW['thin'], COL['mid'])
    text('%d' % k, xg, ty + 48, FS['small'], COL['ink'], False, 'CENTER', 'CENTER')
text('time (carrier periods; 1 period = 1 ps)', (x0 + x1) / 2, ty + 108, FS['label'], COL['ink'], False, 'CENTER', 'CENTER')

C.finish('F4')
