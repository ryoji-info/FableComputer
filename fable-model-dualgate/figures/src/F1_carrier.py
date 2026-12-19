# F1 - The carrier: a ripple in the electron fluid of a graphene sheet under a metal gate, about 1 THz;
# one cell as a short resonator with a source end and a drain end.
# Sources: cc_cells.json "2/2/2" (cell 288.87 nm at 1 THz), report 19.3 (wave speed 1.14 v_F over S, 1.20 v_F over the gap),
# the Fermi velocity v_F = 1e6 m/s (manuscript Section 4.1), ha_engine.py header and _bc_mc
# (source: density clamp; drain: current q = J = 0), seed shape sin(pi x / 2L) (ha_engine.py line 220).
# Wavelength 1.14 to 1.20 um = speed / 1 THz: this paper's arithmetic. Ripple heights are exaggerated; panel (a) is schematic.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc5_common as C
from fc5_common import COL, FS, LW, text, line, arrow, wave, rect
from mathutils import Matrix

Wd, Hd = 2400, 2500
C.new_scene(Wd, Hd, samples3d=True)
C.sun((-0.55, 0.8, 0.9), 3.0, 10)

# ------------------------------------------------------------ (a) a ripple on a gated sheet
C.panel_letter('a', 70, 50, 'A ripple in the electron fluid of a graphene sheet, under a metal gate')
grp = C.empty('sheet3d')
base = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))
az, el = math.radians(-18), math.radians(30)
R = Matrix.Rotation(el, 3, 'X') @ Matrix.Rotation(az, 3, 'Y') @ base
grp.matrix_world = Matrix.Translation((1060, -780, -2000)) @ R.to_4x4()
X, D = 1900.0, 520.0
lam = X / 2.0                   # two wavelengths shown
A = 30.0
ms = C.pbr(COL['sub'], 0.7)
mg = C.pbr(COL['t1'], 0.35, 0.6)
mgr = C.pbr('#2A2A2A', 0.28, 0.0)
mh = C.pbr(COL['hbn'], 0.6)
C.box((0, 0, -60), (X, D, 60), ms, grp, 'substrate', bevel=1.5)
C.grid_surface(lambda x, y: A * math.sin(2 * math.pi * (x + X / 2) / lam), -X / 2, X / 2, -D / 2, D / 2, 240, 6, mgr, grp, 'sheet', thickness=6)
C.box((0, 0, 330), (X, D, 50), mg, grp, 'gate', bevel=1.5)
# labels
p_gate = C.to_px(grp, (X / 2 - 40, -D / 2, 330))
p_sheet = C.to_px(grp, (X / 2 - 60, -D / 2, A * math.sin(2 * math.pi * (X - 60) / lam)))
p_sub = C.to_px(grp, (X / 2 - 40, -D / 2, -45))
lx = 1990
text('metal gate', lx + 30, p_gate[1] - 20, FS['label'], COL['ink'], True, 'LEFT', 'CENTER')
C.leader((lx + 15, p_gate[1] - 20), p_gate)
text('graphene sheet', lx + 30, p_sheet[1] - 30, FS['label'], COL['ink'], True, 'LEFT', 'CENTER')
text('electron fluid', lx + 30, p_sheet[1] + 32, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
C.leader((lx + 15, p_sheet[1] - 30), p_sheet)
text('substrate', lx + 30, p_sub[1] + 95, FS['label'], COL['ink'], True, 'LEFT', 'CENTER')
C.leader((lx + 15, p_sub[1] + 95), p_sub)
# wavelength: crest to crest along the front edge
xc1 = -X / 2 + lam * 0.25
xc2 = xc1 + lam
q1 = C.to_px(grp, (xc1, -D / 2, A + 4))
q2 = C.to_px(grp, (xc2, -D / 2, A + 4))
yl = max(q1[1], q2[1]) + 210
for q in (q1, q2):
    line([(q[0], q[1] + 20), (q[0], yl + 20)], LW['thin'], COL['mid'], z=8)
arrow((q1[0] + 3, yl), (q2[0] - 3, yl), LW['thin'], COL['ink'], head=20, both=True)
text('one wavelength: about 1.1 to 1.2 \u00b5m at 1 THz (2/2/2 stack)', (q1[0] + q2[0]) / 2, yl + 50, FS['label'], COL['ink'], False, 'CENTER', 'CENTER')
text('the density ripple is drawn as height (exaggerated); the gate is lifted to show the sheet', 1200, yl + 125, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')

# ------------------------------------------------------------ (b) one cell as a short resonator
yb0 = 1420
C.panel_letter('b', 70, yb0, 'One cell: a short resonator with a source end and a drain end')
x0, x1 = 600, 1760
ym = yb0 + 470
amp = 230
# the cell body (sheet) and ends
line([(x0, ym), (x1, ym)], LW['thick'], COL['gr'], z=1)
for xx in (x0, x1):
    line([(xx, ym - amp - 40), (xx, ym + amp + 40)], LW['line'], COL['ink'], z=1.5)
# snapshots of the standing quarter-wave: density deviation = env(x) * cos(phase)
greys = ['#C9C9C9', '#A8A8A8', '#878787', '#5E5E5E']
for k, ph in enumerate((0.0, 0.25, 0.5, 0.75)):
    for sgn in (+1, -1):
        c = math.cos(ph * math.pi / 2 * 2)          # 1, 0.71, 0, ... drawn as fractions of the envelope
        frac = [1.0, 0.7, 0.35, 0.0][k] * sgn
        pts = [(x0 + (x1 - x0) * u, ym - amp * frac * math.sin(math.pi * u / 2)) for u in [i / 80 for i in range(81)]]
        if abs(frac) > 1e-9:
            line(pts, LW['line'] if k else LW['thick'], greys[3 - k] if k else COL['ink'], z=2 + k * 0.01)
text('density along the cell at moments of one period', (x0 + x1) / 2, ym - amp - 95, FS['label'], COL['ink'], False, 'CENTER', 'CENTER')
# end labels
text('source end', x0 - 30, ym - 40, FS['label'], COL['ink'], True, 'RIGHT', 'CENTER')
text('density set here', x0 - 30, ym + 25, FS['small'], COL['mid'], False, 'RIGHT', 'CENTER')
text('(input enters)', x0 - 30, ym + 85, FS['small'], COL['mid'], False, 'RIGHT', 'CENTER')
text('drain end', x1 + 30, ym - 40, FS['label'], COL['ink'], True, 'LEFT', 'CENTER')
text('no current flows out;', x1 + 30, ym + 25, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
text('largest swing', x1 + 30, ym + 85, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
text('(output read here)', x1 + 30, ym + 145, FS['small'], COL['mid'], False, 'LEFT', 'CENTER')
# length bar
yd = ym + amp + 110
arrow((x0 + 3, yd), (x1 - 3, yd), LW['thin'], COL['ink'], head=20, both=True)
text('288.87 nm (2/2/2 stack, 1 THz): about a quarter of a wavelength', (x0 + x1) / 2, yd + 52, FS['label'], COL['ink'], False, 'CENTER', 'CENTER')
text('The cell rings at the carrier, 1 THz: one period lasts 1 ps.', (x0 + x1) / 2, yd + 140, FS['label'], COL['ink'], False, 'CENTER', 'CENTER')
C.finish('F1')
