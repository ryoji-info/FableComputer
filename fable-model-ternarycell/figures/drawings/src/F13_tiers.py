# F13 - Tiers and the zigzag (schematic, not to scale, except the bars in (b)).  (a) A stack of tiers with the path of the data: in every tier out
# from edge S to edge E and back, twice, then up to the next tier; a piece of a unit beside it, with the electronics that every unit needs under
# its arms.  (b) What stacking cannot do: the voltage that the strips of a row give against the voltage that a half of the top gate needs.
# (c) Memory on top of the units for swapped weights.  All numbers come from fc8_data.json (there with their sources): design arithmetic (one
# program), the physics check (field calculation, published interfaces).
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import fc8_common as C
from fc8_common import COL, FS, LW, V, text, stext, line, arrow, arrow_path, rect, tint, poly
import fc8_layout as LY
from mathutils import Matrix, Vector

Wd, Hd = 2400, 2800
C.new_scene(Wd, Hd)
C.S['facets'] = True                                   # even shades on the faces of the solids, no light and no noise
SMALL = FS['small']
IN_, OUT_ = COL['clock'], COL['ink']                  # activations into a matrix; sums out of it
HEAT = '#B4501E'
BAR = ' / '


def two(name, fmt='%.0f', k=1.0):
    """'26 / 52': friction time 0.85 ps / 0.40 ps"""
    return (fmt % (V(name + '_85') * k)) + BAR + (fmt % (V(name + '_40') * k))


def _mesh(grp, vs, fs, col, name):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.materials.append(C.emit(col))
    ob = bpy.data.objects.new(name, me); C.S['scene'].collection.objects.link(ob); ob.parent = grp; ob.visible_shadow = False
    return ob


def ribbon(grp, pts, width, col, z, head=0.0, name='path'):
    """a flat arrow in a plane of constant height of the group (local coordinates), exact colour; head = length of the arrow head"""
    P = [Vector(p) for p in pts]
    vs, fs = [], []
    if head:
        d = (P[-1] - P[-2]).normalized(); n = Vector((-d.y, d.x))
        tip = P[-1].copy(); P[-1] = tip - d * head
        vs += [(q.x, q.y, z) for q in (tip, P[-1] + n * head * 0.52, P[-1] - n * head * 0.52)]; fs.append((0, 1, 2))
    for a, b in zip(P[:-1], P[1:]):
        d = (b - a).normalized(); n = Vector((-d.y, d.x)) * width / 2
        k = len(vs)
        vs += [(q.x, q.y, z) for q in (a + n, b + n, b - n, a - n)]; fs.append((k, k + 1, k + 2, k + 3))
    return _mesh(grp, vs, fs, col, name)


def riser(grp, x, y, z0, z1, width, col, head=0.0):
    """a vertical arrow (a ribbon that stands upright and faces the viewer)"""
    ax = Vector((0.7071, 0.7071, 0.0)); c = Vector((x, y, 0.0)); up = Vector((0, 0, 1))
    zt = z1 - (head if z1 > z0 else -head)
    vs = [c - ax * width / 2 + up * z0, c + ax * width / 2 + up * z0, c + ax * width / 2 + up * zt, c - ax * width / 2 + up * zt]
    fs = [(0, 1, 2, 3)]
    if head:
        vs += [c - ax * head * 0.52 + up * zt, c + ax * head * 0.52 + up * zt, c + up * z1]; fs.append((4, 5, 6))
    return _mesh(grp, vs, fs, col, 'riser')


def block(ls, x, y, bold0=True, lead=57, col0=None, color=None):
    for k, t in enumerate(ls):
        text(t, x, y + k * lead, SMALL, (col0 or COL['ink']) if k == 0 and bold0 else (color or COL['mid']), k == 0 and bold0, 'LEFT', 'CENTER')


# ================================================================== (a) the stack
NT, NH = V('tiers'), V('tiers_head')
C.panel_letter('a', 60, 36, 'Tiers of units, and the way of the data (weights held)')
text('%d tiers, one block of the language model in each, and %d for the output head; four are drawn. (a) and (c): not to scale.' % (NT, NH), 168, 122, SMALL, COL['mid'], False, 'LEFT', 'TOP')
SIDE, EL = 800.0, 25.0
base = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))                       # x (east) -> right, y (north) -> into the picture, z -> up
R3 = Matrix.Rotation(math.radians(EL), 3, 'X') @ Matrix.Rotation(math.radians(-45.0), 3, 'Y') @ base
grp = C.empty('stack')
XS = 1100.0
grp.matrix_world = Matrix.Translation((XS, -925.0, -3000.0)) @ R3.to_4x4()
DZ = 296.0
Lc = lambda u, v: ((u - 0.5) * SIDE, (v - 0.5) * SIDE)                  # u from west to east, v from south to north, 0 to 1
P = lambda u, v, z: C.to_px(grp, (*Lc(u, v), z))
B2 = math.sqrt(V('step_back_cells') / float(V('step_back_cells') + V('step_out_cells')))      # side of the part that carries the way back: its share of the cells
CA, CB = '#A9BADF', '#D5CBEC'                                           # the matrices out (blue) and back (violet), pale
a = 1 - (1 - B2) * 0.42                                                 # middle line of the L-shaped part of the way out
c = B2 * 0.50
w, h = 19.0, 56.0
for i in range(4):
    z = (i - 1.5) * DZ
    C.box((0, 0, z - 13), (SIDE, SIDE, 26), C.pbr('#8FA3B8', 0.5, 0.1), grp, 'electronics of a tier')
    C.box((0, 0, z + 7), (SIDE, SIDE, 14), C.pbr(CA, 0.5, 0.1), grp, 'arms of a tier, out')
    cx, cy = Lc(1 - B2 / 2, B2 / 2)
    # (one unit further out at the edges E and S, so that its side faces do not lie in the same plane as those of the part under it)
    C.box((cx + 0.5, cy - 0.5, z + 8), (B2 * SIDE + 1, B2 * SIDE + 1, 14), C.pbr(CB, 0.5, 0.1), grp, 'arms of a tier, back')
    ng = 14                                                             # the grid stands for the units (a tier has far more)
    for k in range(ng + 1):
        q = (k / ng - 0.5) * SIDE
        C.box((q, 0, z + 15.4), (1.6, SIDE, 0.8), C.emit('#FFFFFF'), grp, 'grid'); C.box((0, q, z + 15.4), (SIDE, 1.6, 0.8), C.emit('#FFFFFF'), grp, 'grid')
    zp = z + 18.0
    ribbon(grp, [Lc(1 - a, -0.055), Lc(1 - a, a - 0.03)], w, IN_, zp, h)                 # steps 1 and 3: in at S along the clock lines ...
    ribbon(grp, [Lc(1 - a + 0.03, a + 0.02), Lc(1.075, a + 0.02)], w, OUT_, zp, h)       # ... sums out along the rows to E
    ribbon(grp, [Lc(1.055, c), Lc(1 - c + 0.03, c)], w, IN_, zp, h)                      # steps 2 and 4: in at E ...
    ribbon(grp, [Lc(1 - c - 0.02, c - 0.03), Lc(1 - c - 0.02, -0.075)], w, OUT_, zp, h)  # ... sums out to S
    if i < 3:                                                           # after step 4: up to the next tier at the edge S
        x, y = Lc(0.40, -0.06)
        riser(grp, x, y, zp + 6, zp + DZ - 14, w, OUT_, h)
# the cooled side under the stack
zc = -1.5 * DZ - 136
C.box((0, 0, zc), (SIDE, SIDE, 36), C.pbr('#C9CED6', 0.5, 0.2), grp, 'cooled side')
for (u, v) in ((0.30, 0.0), (0.62, 0.0), (0.90, 0.0), (1.0, 0.10), (1.0, 0.38), (1.0, 0.70)):
    x, y = Lc(u + (0.012 if v else 0.0), v - (0.0 if v else 0.012))
    riser(grp, x, y, -1.5 * DZ - 28, zc + 20, 26, HEAT, 48)
# between two steps the data pass the host: dashed along the edges of the top tier
zt = 1.5 * DZ + 18
HOST = COL['mid']
for pts in ([(1.075, a + 0.02), (1.135, a + 0.02), (1.135, c), (1.065, c)], [(1 - c - 0.02, -0.075), (1 - c - 0.02, -0.135), (1 - a, -0.135), (1 - a, -0.065)]):
    C.dashed_path([P(u, v, zt) for u, v in pts], 5, HOST, 20, 13, z=6.5)
# words on the top tier and along its edges
q = P(0.36, 0.64, zt); text('1 and 3: out', q[0], q[1] + 6, SMALL, COL['ink'], True, 'CENTER', 'CENTER')
q = P(1 - B2 + 0.16, B2 - 0.16, zt); text('2 and 4: back', q[0], q[1] + 2, SMALL, COL['ink'], True, 'CENTER', 'CENTER')
ang = math.degrees(math.atan(math.sin(math.radians(EL))))
for (u, v, s_, rot) in ((0.27, -0.17, 'edge S', -ang), (1.17, 0.73, 'edge E', ang)):
    q = P(u, v, zt - 40); text(s_, q[0], q[1] + 24, SMALL, COL['ink'], True, 'CENTER', 'CENTER', rot=rot)
# left column
xl = 60
y0 = 262
arrow((xl, y0), (xl + 92, y0), 11, IN_, head=34); block(['activations in,', 'along the clock lines'], xl + 112, y0, True, col0=IN_)
arrow((xl, y0 + 138), (xl + 92, y0 + 138), 11, OUT_, head=34); block(['sums out,', 'along the rows'], xl + 112, y0 + 138, True)
C.dashed((xl, y0 + 276), (xl + 92, y0 + 276), 6, HOST, 20, 13, z=2.0); block(['the host between two', 'steps: scales, a curve'], xl + 112, y0 + 276, True)
yq = 850
block(['Up at front edge S', 'after step 4:', '%s values from' % format(int(V('hop_values')), ','), 'tier to tier,', '%.2f MB per token' % V('hop_MB'), 'for all tiers'], xl, yq)
q = P(0.40, -0.06, -0.5 * DZ + 18 + 0.62 * DZ)
line([(xl + 330, yq), (xl + 372, yq), (q[0] - 12, q[1])], LW['thin'], COL['ink'], z=7.0)
C.circle(q[0] - 12, q[1], 6, COL['ink'], z=7.1)
yq = 1318
block(['Heat', 'leaves at one cooled', 'side: %.1f to %.1f W/cm\u00b2' % (V('heat_bonded'), V('heat_mono')), 'in each of %d tiers' % NT, 'for 40 K of warming'], xl, yq, col0=HEAT)
q = P(0.30, 0.0, zc + 70)
line([(xl + 150, yq), (xl + 330, yq), (q[0] - 14, q[1])], LW['thin'], COL['ink'], z=7.0)
C.circle(q[0] - 14, q[1], 6, COL['ink'], z=7.1)

# right column: a piece of a unit with its electronics
xr = 1760
KT = int(V('cells_per_tap'))
RECTS = LY.rects(3, KT, [[l for l in ('H', 'L', 'L', 'H', 'H', 'H', 'L', 'H')]] * 3, KT)
KIND = {'sub': '#8FA3B8', 'bg': COL['bg'], 'latch': COL['mem'], 'reader': '#C9B8E6', 's': COL['s'], 'gr': COL['gr'], 'cont': COL['cont'], 't1': COL['t1'], 'strip': COL['strip'], 'clk': COL['clock']}
g2 = C.empty('piece of a unit')
base2 = Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0)))
K2 = 0.0765
g2.matrix_world = Matrix.Translation((2045.0, -400.0, -1500.0)) @ (Matrix.Rotation(math.radians(25), 3, 'X') @ Matrix.Rotation(math.radians(-22), 3, 'Y') @ base2).to_4x4() @ Matrix.Scale(K2, 4)
Z2 = {'elec': 0.0, 'back': 1750.0, 'S': 1810.0, 'sheet': 1900.0, 'top': 1950.0, 'clock': 2100.0}
TH = {'elec': 90.0, 'back': 60.0, 'S': 70.0, 'sheet': 26.0, 'top': 110.0, 'clock': 70.0}
for q in RECTS:
    th = {'latch': 170.0, 'reader': 300.0, 'cont': 40.0}.get(q['kind'], TH[q['level']])
    zb = Z2[q['level']] + (TH['elec'] if q['kind'] in ('latch', 'reader') else 0.0)
    col = KIND[q['kind']] if (q['model'] or q['kind'] in ('sub', 'latch', 'reader')) else tint(KIND[q['kind']], 0.25 if q['kind'] == 'clk' else 0.60)
    C.box(((q['x0'] + q['x1']) / 2, (q['y0'] + q['y1']) / 2, zb + th / 2), (q['x1'] - q['x0'], q['y1'] - q['y0'], th), C.pbr(col, 0.45, 0.0 if q['kind'] == 'gr' else 0.2), g2, q['name'])
for r in range(3):                                                       # connections: every latch up to its S gate, every reader up to its strips
    for q in RECTS:
        if q['kind'] in ('latch', 'reader') and q['row'] == r:
            xm, ym = (q['x0'] + q['x1']) / 2, (q['y0'] + q['y1']) / 2
            for dx in ((0,) if q['kind'] == 'latch' else (-120, 120)):
                C.box((xm + dx, ym, (Z2['elec'] + 260 + Z2['back']) / 2), (26, 26, Z2['back'] - Z2['elec'] - 260), C.emit('#6B7785'), g2, 'connection')
nl, nr, nc, na = (int(q) for q in V('unit_cells'))
yq = 560
block(['In every unit, under its arms:', '%d readers, %d sign switches,' % (V('taps_per_unit'), nl), '%d latches, a 1-THz source.' % na, '%d connections, %.2f \u00b5m apart' % (V('unit_lines'), V('unit_pitch')), '(published: %.1f and %.1f \u00b5m)' % tuple(V('pub_pitch'))], xr, yq)
q0, q1 = P(1.0, 1.0, 1.5 * DZ + 18), (xr + 6, 470)
line([(q0[0] - 46, q0[1] - 6), (xr + 20, 420)], LW['thin'], COL['mid'], z=1.0)
yq = 940
bits = V('largest_step')
block(['Out at right edge E', 'in the largest step: %s' % format(int(bits[0]), ','), 'sums of %d bits, %d lines of' % (bits[1], round(V('edge_lines'))), '1 Gbit/s at %s tokens per' % format(int(round(V('rate_held'))), ','), 'second'], xr, yq)
q = P(1.04, a + 0.02, 0.5 * DZ + 18)
line([(xr - 16, yq), (xr - 44, yq), (q[0] + 10, q[1] - 2)], LW['thin'], COL['ink'], z=7.0)
C.circle(q[0] + 10, q[1] - 2, 6, COL['ink'], z=7.1)
yq = 1304
dB = V('tier_dB')
block(['Only data can cross a tier:', 'a 1-THz line would lose %.0f' % dB[0], 'to %.0f dB on its %.0f mm.' % (dB[1], V('tier_mm')), 'With today\u2019s 1-THz sources in', 'the tiers the heat allows %.0f to' % V('heat_rate_in_85_lo'), '%.0f%s%.0f to %.0f tokens per second' % (V('heat_rate_in_85_hi'), BAR, V('heat_rate_in_40_lo'), V('heat_rate_in_40_hi'))], xr, yq)

# ================================================================== (b) what stacking cannot do
yb = 1742.0
C.panel_letter('b', 60, yb, 'The wave does not climb')
sv = 4.0                                                                 # layout units per millivolt
xb = 400.0
for k, (f, ps) in enumerate((('85', '0.85 ps'), ('40', '0.40 ps'))):
    y = yb + 142 + k * 190
    need, give, miss = V('wave_need_' + f), V('wave_give_' + f), V('wave_missing_1_' + f)
    text(ps, 60, y, SMALL, COL['ink'], True, 'LEFT', 'CENTER')
    text('needed', xb - 24, y, SMALL, COL['ink'], False, 'RIGHT', 'CENTER'); text('given', xb - 24, y + 66, SMALL, COL['ink'], False, 'RIGHT', 'CENTER')
    ob = rect(xb, y - 22, need * sv, 44, COL['t1'], z=1.0, name='needed'); C.measured('(b) needed, %s (mV)' % ps, ob, need, sv, 'x')
    ob = rect(xb, y + 44, give * sv, 44, COL['strip'], z=1.0, name='given'); C.measured('(b) given, %s (mV)' % ps, ob, give, sv, 'x')
    text('%.0f mV' % need, xb + need * sv + 16, y, SMALL, COL['ink'], False, 'LEFT', 'CENTER')
    text('%.1f mV: a factor %.0f is missing' % (give, miss), xb + give * sv + 16, y + 66, SMALL, COL['ink'], True, 'LEFT', 'CENTER')
line([(xb, yb + 104), (xb, yb + 142 + 190 + 104)], LW['thin'], COL['ink'], z=1.5)
C.multiline(['Needed: on each half of the top gate in the next tier.', 'Given: by the strips of a row of 16 at its usual count (%.1f),' % V('wave_rms_count'), 'to the gate halves of one cell; for a clock line of 16 cells', 'a factor %s is missing. Peak values at 1 THz.' % two('wave_missing_16'),
             'Between two tiers also stand sums, scales and a curve.', 'So every hop goes through electronics. Part IV\u2019s pumped pair', 'can hand on one sign, to about %.0f / %.0f cells (circuit model,' % tuple(V('hop_cells')), 'one program), but no sum, no scale and no curve.',
             '%s for the pair or a source that could pump it.' % V('hop_found').capitalize()], 60, yb + 470, SMALL, COL['ink'], False, 'LEFT', 1.15)

# ================================================================== (c) memory on the units, weights swapped
xc0 = 1290.0
C.panel_letter('c', xc0, yb, 'Weights swapped: memory on top')
g3 = C.empty('memory on units')
S3 = 330.0
g3.matrix_world = Matrix.Translation((xc0 + 245.0, -(yb + 430.0), -2000.0)) @ R3.to_4x4()
C.box((0, 0, -10), (S3, S3, 20), C.pbr('#8FA3B8', 0.5, 0.1), g3, 'chip')
nu, n = int(V('sw_units_85')), 0
for j in range(6):
    for i in range(5):
        if n < nu:
            C.box(((i - 2.0) * 62, (2.5 - j) * 52, 6), (26, 22, 12), C.pbr(COL['t1'], 0.45, 0.2), g3, 'unit'); n += 1
for k in range(5):
    C.box((0, 0, 176 + 25 * k), (S3, S3, 18), C.pbr(COL['mem'], 0.5, 0.1), g3, 'memory')
for (u, v) in ((0.06, -0.02), (0.36, -0.02), (0.68, -0.02), (1.02, 0.32), (1.02, 0.62), (1.02, 0.92)):
    riser(g3, (u - 0.5) * S3, (v - 0.5) * S3, 160, 22, 11, COL['ink'], 34)
xt = xc0 + 500
q = C.to_px(g3, (0.5 * S3, 0.5 * S3, 250))
block(['Memory: %.0f TB/s per stack' % V('stack_TB')[0]], xt, yb + 230)
line([(xt - 14, yb + 230), (xt - 40, yb + 230), (q[0] - 12, q[1] + 4)], LW['thin'], COL['ink'], z=7.0)
q = C.to_px(g3, (0.5 * S3, 0.40 * S3, 0))
block(['Units: %s are enough' % two('sw_units'), 'for the memory\u2019s bound of', '%.0f tokens per second' % V('rate_swapped'), 'at 3 TB/s'], xt, yb + 418)
line([(xt - 14, yb + 418), (xt - 40, yb + 418), (q[0] - 4, q[1] - 2)], LW['thin'], COL['ink'], z=7.0)
C.multiline(['Weights into one unit: %s Tbit/s with real reads' % two('stream', '%.2f', 1e-3), '(%s slots), so one stack feeds %s units; at one' % (two('sw_slots'), two('units_per_stack')),
             'slot per read %.1f Tbit/s, and %.1f units.' % (V('stream_one_slot') / 1000.0, V('units_per_stack_one_slot')), 'Their cells cover %s mm\u00b2, but the heat of' % two('sw_cells_mm2', '%.3f'), 'the devices asks for %s mm\u00b2 of chip at' % two('sw_heat_mm2'), '100 W/cm\u00b2, the 1-THz sources not counted.'],
            xc0, yb + 650, SMALL, COL['ink'], False, 'LEFT', 1.15)
C.finish('F13')
