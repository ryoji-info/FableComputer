# fc6_common.py - shared module for the figures of "The Fable Computer, Part VI" (adapted from Part V's fc5_common.py:
# same camera, light, materials, render settings and layout check; colours of Part VI's signals; the cell on the stack 5/5/5;
# no pump anywhere: the cell glyph carries a clock mark, and chart helpers for F8 to F12 are added at the end).
# Every figure is one Blender scene, seen by one orthographic camera that looks straight down the -Z axis.
# Diagram coordinates are PIXELS of the final picture: x to the right, y DOWN from the top-left corner.
# A point (x, y) of the diagram is the world point (x, -y, z). Flat diagram parts are emission surfaces
# (exact colours, no shading); 3D models are built in a group (an empty) that is rotated to show an oblique,
# axonometric view under the same camera, lit by a white world and one sun.
#
# Usage inside a figure script:
#   import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
#   import fc6_common as C
#   C.new_scene(2400, 1500)
#   ... C.rect(...), C.text(...), C.wave(...), C.arrow(...)
#   C.finish('F4')        # checks the layout, renders out\F4.png (or work\ preview, see argv)
#
# Command line (after "--"): "preview" renders 800 px wide with few samples into work\, "final" (default) renders out\.
import bpy, bmesh, math, os, sys, json
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'out')
WORK = os.path.join(ROOT, 'work')
# Arial (the font of Part V's figures). The folder can be set with the environment variable FC6_FONT_DIR; the default is the
# standard Windows font folder (from the WINDIR variable). Without Arial, Blender's built-in font is used (layout check may differ).
_FONT_DIR = os.environ.get('FC6_FONT_DIR') or os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts')
FONT_R = os.path.join(_FONT_DIR, 'arial.ttf')
FONT_B = os.path.join(_FONT_DIR, 'arialbd.ttf')
if not (os.path.isfile(FONT_R) and os.path.isfile(FONT_B)):
    print('FC6: Arial not found in', _FONT_DIR, '- Blender\'s built-in font is used')
    FONT_R = FONT_B = None

# ------------------------------------------------------------------ colours (sRGB hex)
COL = {
    'bit1':   '#E69F00',   # bit 1 (higher density under the source-side S gate): amber
    'bit0':   '#00897B',   # bit 0 (lower density): teal
    'clock':  '#B0287A',   # the 1-THz clock: magenta
    'drift':  '#3A3A3A',   # the drift current: dark grey arrow
    'true':   '#E69F00',   # aliases kept from Part V's module
    'false':  '#00897B',
    'pump':   '#B0287A',
    'code1':  '#1E1E1E',   # first code in charts: solid lines, filled markers
    'code2':  '#2A4F9A',   # second code in charts: dashed lines, open markers
    't1':     '#2A4F9A',   # top gate T1: blue
    's':      '#CC2A2A',   # S gates: red
    'hbn':    '#BFE3C8',   # hBN: pale green
    'gr':     '#1C1C1C',   # graphene: near black
    'bg':     '#7A828E',   # back gate: grey
    'sub':    '#D3D8DF',   # substrate: light grey
    'fill':   '#ECE6D6',   # dielectric fill between the S gates (light warm grey)
    'ink':    '#1E1E1E',   # text and outlines
    'mid':    '#6E6E6E',   # secondary lines, axes
    'light':  '#BDBDBD',   # guide lines
    'pale':   '#F1F1F1',   # cell glyph fill
    'sum':    '#4D4D4D',   # the sum of the inputs at a clamp (neutral dark grey)
    'white':  '#FFFFFF',
}
TEXT_MIN = 50          # smallest font size used (units = px); Arial cap height 0.716 em -> 35.8 px >= 34 px
FS = {'small': 50, 'label': 54, 'body': 56, 'title': 60, 'panel': 66}
LW = {'thin': 3.0, 'line': 5.0, 'thick': 7.0, 'wave': 6.0}   # line widths in px

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MODE = 'preview' if 'preview' in ARGS else ('full' if 'full' in ARGS else 'final')   # full: final size, few samples, into work\
FINAL_SCALE = 0.75     # final pictures: 2400 layout units -> 1800 px
SAMPLES_FLAT, SAMPLES_3D = 48, 128
ADAPTIVE = 'noadapt' not in ARGS

S = {}   # scene state


def hex2lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(((v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c) + (1.0,)


def W(x, y, z=0.0):
    """diagram px -> world point"""
    return Vector((x, -y, z))


# ------------------------------------------------------------------ scene
def new_scene(width, height, samples3d=False):
    """Empty scene, white world, orthographic top camera covering width x height px."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    S.clear()
    S.update(W=width, H=height, texts=[], mats={}, n=0, keepout=[])
    r = sc.render
    r.engine = 'CYCLES'
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'OPTIX'
        prefs.get_devices()
        for d in prefs.devices:
            d.use = (d.type == 'OPTIX')
        sc.cycles.device = 'GPU'
    except Exception as e:
        print('FC6: GPU not set, CPU used:', e)
    final = MODE == 'final'
    full = MODE in ('final', 'full')
    sc.cycles.samples = (SAMPLES_3D if samples3d else SAMPLES_FLAT) if final else (24 if samples3d else 12)
    for a in ARGS:                         # test override: "s<number>"
        if a.startswith('s') and a[1:].isdigit():
            sc.cycles.samples = int(a[1:])
    sc.cycles.use_adaptive_sampling = ADAPTIVE
    sc.cycles.use_denoising = bool(samples3d)
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 4
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.filter_width = 0.7           # round 2: narrower pixel filter, crisp edges, much smaller PNG files (1.2 in round 1)
    for a in ARGS:                         # test override: "fw<width>"
        if a.startswith('fw'):
            sc.cycles.filter_width = float(a[2:])
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0.0
    sc.view_settings.gamma = 1.0
    sc.display_settings.display_device = 'sRGB'
    # round 2: the layout stays in units of a 2400-wide picture; finals are rendered at 75 % = 1800 px wide
    scale = FINAL_SCALE if full else 800.0 / width
    assert height <= 1.30 * width + 1e-6, 'figure taller than 1.30 x its width'
    r.resolution_x = int(round(width * scale))
    r.resolution_y = int(round(height * scale))
    r.resolution_percentage = 100
    r.film_transparent = False
    r.dither_intensity = 0.0                  # no dither noise (it made round 1's files 1.5 to 4 MB)
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.image_settings.color_depth = '8'
    r.image_settings.compression = 100
    stamps_off(sc)
    # world: white for camera rays, soft white light for everything else
    wo = bpy.data.worlds.new('World')
    sc.world = wo
    wo.use_nodes = True
    nt = wo.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    lp = nt.nodes.new('ShaderNodeLightPath')
    b_cam = nt.nodes.new('ShaderNodeBackground'); b_cam.inputs['Color'].default_value = (1, 1, 1, 1); b_cam.inputs['Strength'].default_value = 1.0
    b_amb = nt.nodes.new('ShaderNodeBackground'); b_amb.inputs['Color'].default_value = (1, 1, 1, 1); b_amb.inputs['Strength'].default_value = 0.75
    mix = nt.nodes.new('ShaderNodeMixShader')
    out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs[0])
    nt.links.new(b_amb.outputs[0], mix.inputs[1])
    nt.links.new(b_cam.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    # camera
    cd = bpy.data.cameras.new('Cam')
    cd.type = 'ORTHO'
    cd.ortho_scale = max(width, height)
    cd.clip_start = 1.0
    cd.clip_end = 20000.0
    cam = bpy.data.objects.new('Cam', cd)
    sc.collection.objects.link(cam)
    cam.location = (width / 2.0, -height / 2.0, 5000.0)
    cam.rotation_euler = (0, 0, 0)
    sc.camera = cam
    S['scene'] = sc
    return sc


def stamps_off(sc):
    r = sc.render
    for p in dir(r):
        if p.startswith('use_stamp'):
            try:
                setattr(r, p, False)
            except Exception:
                pass
    try:
        r.stamp_note_text = ''
    except Exception:
        pass
    try:
        r.use_stamp_note = False
    except Exception:
        pass


def sun(direction=(-0.45, 0.55, 1.0), strength=2.2, angle_deg=12.0):
    """Sun shining from the given direction (vector towards the light, world axes)."""
    ld = bpy.data.lights.new('Sun', 'SUN')
    ld.energy = strength
    ld.angle = math.radians(angle_deg)
    ob = bpy.data.objects.new('Sun', ld)
    S['scene'].collection.objects.link(ob)
    d = Vector(direction).normalized()
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return ob


# ------------------------------------------------------------------ materials
def emit(hexcol):
    key = 'E' + hexcol
    if key in S['mats']:
        return S['mats'][key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = hex2lin(hexcol)
    e.inputs['Strength'].default_value = 1.0
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(e.outputs[0], o.inputs['Surface'])
    S['mats'][key] = m
    return m


def pbr(hexcol, rough=0.55, metal=0.0, name=None):
    key = 'P%s_%.2f_%.2f' % (hexcol, rough, metal)
    if key in S['mats']:
        return S['mats'][key]
    m = bpy.data.materials.new(name or key)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = hex2lin(hexcol)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    S['mats'][key] = m
    return m


def _link(ob, flat=True):
    S['scene'].collection.objects.link(ob)
    if flat:
        ob.visible_shadow = False
    return ob


def _name(base):
    S['n'] += 1
    return '%s.%04d' % (base, S['n'])


# ------------------------------------------------------------------ flat primitives (px coordinates)
def poly(points, color, z=0.0, name='poly'):
    """Filled polygon (may be concave) from px points."""
    me = bpy.data.meshes.new(_name(name))
    bm = bmesh.new()
    vs = [bm.verts.new(W(x, y, z)) for (x, y) in points]
    f = bm.faces.new(vs)
    bmesh.ops.triangulate(bm, faces=[f])
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(me.name, me)
    me.materials.append(emit(color))
    return _link(ob)


def rect(x, y, w, h, color, z=0.0, r=0.0, name='rect'):
    """Filled rectangle, top-left (x, y), size w x h, optional corner radius r."""
    return poly(rect_pts(x, y, w, h, r), color, z, name)


def rect_pts(x, y, w, h, r=0.0, n=8):
    if r <= 0:
        return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    r = min(r, w / 2, h / 2)
    pts = []
    for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def line(points, width=LW['line'], color=COL['ink'], z=1.0, closed=False, name='line'):
    """Polyline of constant width (px), mitred, as a flat ribbon mesh."""
    raw = [Vector((p[0], p[1])) for p in points]
    pts = [raw[0]]
    for p in raw[1:]:
        if (p - pts[-1]).length > 1e-6:
            pts.append(p)
    if closed and (pts[-1] - pts[0]).length < 1e-6:
        pts.pop()
    n = len(pts)
    hw = width / 2.0
    left, right = [], []

    def dv(i, j):
        return (pts[j % n] - pts[i % n]).normalized()
    for i in range(n):
        if closed:
            d0 = dv(i - 1, i); d1 = dv(i, i + 1)
        else:
            d0 = dv(i - 1, i) if i > 0 else dv(0, 1)
            d1 = dv(i, i + 1) if i < n - 1 else dv(n - 2, n - 1)
        t = d0 + d1
        t = t.normalized() if t.length > 1e-9 else d1
        nrm = Vector((-t.y, t.x))
        m = 1.0 / max(0.3, nrm.dot(Vector((-d1.y, d1.x))))
        left.append(pts[i] + nrm * hw * m)
        right.append(pts[i] - nrm * hw * m)
    me = bpy.data.meshes.new(_name(name))
    verts = [W(p.x, p.y, z) for p in left] + [W(p.x, p.y, z) for p in right]
    faces = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
    if closed:
        faces.append((n - 1, 0, n, 2 * n - 1))
    me.from_pydata(verts, [], faces)
    me.materials.append(emit(color))
    ob = bpy.data.objects.new(me.name, me)
    return _link(ob)


def dashed(p0, p1, width=LW['thin'], color=COL['mid'], dash=18, gap=12, z=1.0):
    p0 = Vector(p0); p1 = Vector(p1)
    L = (p1 - p0).length
    d = (p1 - p0) / L
    s = 0.0
    obs = []
    while s < L:
        e = min(L, s + dash)
        a = p0 + d * s; b = p0 + d * e
        obs.append(line([(a.x, a.y), (b.x, b.y)], width, color, z))
        s = e + gap
    return obs


def circle(cx, cy, r, color, z=0.0, n=48):
    return poly([(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)], color, z, 'circle')


def ring(cx, cy, r, width, color, z=1.0, n=64):
    return line([(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)], width, color, z, closed=True)


def arrow(p0, p1, width=LW['line'], color=COL['ink'], head=26.0, headw=None, z=1.0, both=False):
    """Straight arrow from p0 to p1 (px); the head ends exactly at p1."""
    return arrow_path([p0, p1], width, color, head, headw, z, both)


def arrow_path(points, width=LW['line'], color=COL['ink'], head=26.0, headw=None, z=1.0, both=False):
    """Polyline arrow; head at the last point (and at the first if both)."""
    headw = headw or head * 0.8
    pts = [Vector(p) for p in points]
    obs = []

    def headtri(tip, frm):
        d = (tip - frm).normalized()
        nrm = Vector((-d.y, d.x))
        base = tip - d * head
        obs.append(poly([(tip.x, tip.y), ((base + nrm * headw / 2).x, (base + nrm * headw / 2).y),
                         ((base - nrm * headw / 2).x, (base - nrm * headw / 2).y)], color, z + 0.1, 'head'))
        return base
    q = list(pts)
    q[-1] = headtri(pts[-1], pts[-2]) + (pts[-1] - pts[-2]).normalized() * 2.0
    if both:
        q[0] = headtri(pts[0], pts[1]) + (pts[0] - pts[1]).normalized() * 2.0
    obs.append(line([(p.x, p.y) for p in q], width, color, z))
    return obs


def text(s, x, y, size=FS['label'], color=COL['ink'], bold=False, ax='LEFT', ay='CENTER', z=5.0, rot=0.0, italic=False, check=True, name='txt'):
    """Text object in the picture plane. ax: LEFT CENTER RIGHT; ay: TOP CENTER BOTTOM BASELINE (TOP_BASELINE)."""
    assert size >= TEXT_MIN - 1e-6, 'text below the minimum size: %r %s' % (s, size)
    cu = bpy.data.curves.new(_name(name), 'FONT')
    cu.body = s
    fk = 'fb' if bold else 'fr'
    if fk not in S:
        S[fk] = bpy.data.fonts.load((FONT_B if bold else FONT_R) or '<builtin>')
    cu.font = S[fk]
    cu.size = size
    cu.align_x = ax
    cu.align_y = {'BASELINE': 'TOP_BASELINE'}.get(ay, ay)
    cu.resolution_u = 6
    ob = bpy.data.objects.new(cu.name, cu)
    ob.location = W(x, y, z)
    ob.rotation_euler = (0, 0, math.radians(rot))
    cu.materials.append(emit(color))
    _link(ob)
    if check:
        S['texts'].append((ob, s))
    return ob


def multiline(lines, x, y, size=FS['label'], color=COL['ink'], bold=False, ax='LEFT', lead=1.25, z=5.0):
    """Several lines, the first line's top at y."""
    obs = []
    for i, s in enumerate(lines):
        obs.append(text(s, x, y + i * size * lead, size, color, bold, ax, 'TOP', z))
    return obs


def panel_letter(ch, x, y, title=None, size=FS['panel']):
    text('(%s)' % ch, x, y, size, COL['ink'], True, 'LEFT', 'TOP')
    if title:
        text(title, x + size * 1.65, y + size * 0.04, FS['title'], COL['ink'], True, 'LEFT', 'TOP')


# ------------------------------------------------------------------ waves
def wave_pts(x0, y0, length, amp, periods, sign=+1, phase0=0.0, env=None, n_per=48):
    """Points of y = -sign*amp*env(u)*sin(2 pi periods u + phase0) along x0..x0+length (u in 0..1).
    Screen y points down, so a positive value is drawn upwards (a crest)."""
    n = max(8, int(n_per * periods))
    pts = []
    for k in range(n + 1):
        u = k / n
        e = env(u) if env else 1.0
        v = sign * amp * e * math.sin(2 * math.pi * periods * u + phase0)
        pts.append((x0 + length * u, y0 - v))
    return pts


def wave(x0, y0, length, amp, periods, sign=+1, color=None, width=LW['wave'], phase0=0.0, env=None, z=2.0, axis=False):
    """A carrier wave. sign +1 = TRUE (starts with a crest), -1 = FALSE (starts with a trough)."""
    color = color or (COL['true'] if sign > 0 else COL['false'])
    obs = []
    if axis:
        obs.append(line([(x0, y0), (x0 + length, y0)], LW['thin'], COL['light'], z - 0.5))
    obs.append(line(wave_pts(x0, y0, length, amp, periods, sign, phase0, env), width, color, z))
    return obs


def win_env(u, u0=0.0, u1=1.0, edge=0.08):
    """raised-cosine window between u0 and u1 with edges of width edge (fractions)."""
    if u < u0 or u > u1:
        return 0.0
    if u < u0 + edge:
        return 0.5 * (1 - math.cos(math.pi * (u - u0) / edge))
    if u > u1 - edge:
        return 0.5 * (1 + math.cos(math.pi * (u - (u1 - edge)) / edge))
    return 1.0


def bit_chip(x, y, val, w=120, h=64, size=FS['small'], word=None):
    """A small labelled chip: bit 1 (amber, dark word) or bit 0 (teal, white word). (x, y) = centre."""
    c = COL['bit1'] if val else COL['bit0']
    rect(x - w / 2, y - h / 2, w, h, c, z=1.0, r=12)
    text(word if word is not None else ('1' if val else '0'), x, y + 1, size, COL['ink'] if val else COL['white'], True,
         'CENTER', 'CENTER', z=6)


# ------------------------------------------------------------------ the cell glyph (diagrams)
def cell_glyph(x, y, w=300, h=150, label='', sub=None, clock=True, size=FS['label'], fill=None, lw=LW['line'], src_col=None):
    """A drift-gain cell as a box. (x, y) top-left. Source end on the left, drain end (output) on the right.
    A blue bar along the top = the top gate (with a magenta clock mark if clock); two red bars along the bottom = the S gates
    (src_col: colour of the source-side bar, e.g. a bit colour). A grey arrow inside along the bottom = the drift."""
    rect(x, y, w, h, fill or COL['pale'], z=0.5, r=18)
    line(rect_pts(x, y, w, h, 18), lw, COL['ink'], z=1.0, closed=True)
    rect(x + 16, y + 12, w - 32, 9, COL['t1'], z=0.8)
    rect(x + 16, y + h - 21, w * 0.36, 9, src_col or COL['s'], z=0.8)
    rect(x + w - 16 - w * 0.36, y + h - 21, w * 0.36, 9, COL['s'], z=0.8)
    if clock:
        clock_mark(x + w / 2, y, 30)
    if label:
        text(label, x + w / 2, y + (58 if sub else h * 0.5), size, COL['ink'], True, 'CENTER', 'CENTER')
    if sub:
        text(sub, x + w / 2, y + 58 + size * 0.95, FS['small'], COL['mid'], False, 'CENTER', 'CENTER')
    return {'in': (x, y + h / 2), 'out': (x + w, y + h / 2), 'top': (x + w / 2, y), 'bot': (x + w / 2, y + h),
            'src_gate': (x + 16 + w * 0.18, y + h), 'x': x, 'y': y, 'w': w, 'h': h}


def clock_mark(cx, cy, r=30):
    """magenta disc with a one-period sine: the 1-THz clock (no pump: one period, not two)."""
    circle(cx, cy, r, COL['white'], z=1.2)
    ring(cx, cy, r, LW['thin'] + 1, COL['clock'], z=1.4)
    line(wave_pts(cx - r * 0.62, cy, r * 1.24, r * 0.40, 1.0, +1), LW['thin'], COL['clock'], z=1.5)


def drift_arrow(p0, p1, label='drift current', size=FS['small'], above=True, width=LW['thick'], head=30):
    """the drift current: a dark grey arrow with its word."""
    arrow(p0, p1, width, COL['drift'], head=head, z=3.0)
    if label:
        text(label, (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + (-40 if above else 40), size, COL['drift'], True, 'CENTER', 'CENTER')


# ------------------------------------------------------------------ 3D helpers
def empty(name='group', loc=(0, 0, 0)):
    ob = bpy.data.objects.new(name, None)
    S['scene'].collection.objects.link(ob)
    ob.location = loc
    return ob


def box(center, size, mat, parent=None, name='box', bevel=0.0):
    me = bpy.data.meshes.new(_name(name))
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) + Vector(center)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(me.name, me)
    me.materials.append(mat)
    S['scene'].collection.objects.link(ob)
    ob.visible_shadow = False          # calm look: no cast shadows between the exploded layers
    if bevel > 0:
        md = ob.modifiers.new('bev', 'BEVEL'); md.width = bevel; md.segments = 2; md.limit_method = 'ANGLE'
    if parent:
        ob.parent = parent
    return ob


def grid_surface(fx, x0, x1, y0, y1, nx, ny, mat, parent=None, name='surf', thickness=0.0):
    """Surface z = fx(x, y) over a rectangle (local coordinates of the parent)."""
    me = bpy.data.meshes.new(_name(name))
    verts = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx; y = y0 + (y1 - y0) * j / ny
            verts.append((x, y, fx(x, y)))
    faces = []
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    me.from_pydata(verts, [], faces)
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(me.name, me)
    me.materials.append(mat)
    S['scene'].collection.objects.link(ob)
    ob.visible_shadow = False
    if thickness > 0:
        md = ob.modifiers.new('sol', 'SOLIDIFY'); md.thickness = thickness; md.offset = -1.0
    if parent:
        ob.parent = parent
    return ob


def tube(points3d, radius, mat, parent=None, name='tube'):
    """A 3D polyline tube (local coordinates of the parent)."""
    cu = bpy.data.curves.new(_name(name), 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radius
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY')
    sp.points.add(len(points3d) - 1)
    for p, q in zip(sp.points, points3d):
        p.co = (q[0], q[1], q[2], 1.0)
    ob = bpy.data.objects.new(cu.name, cu)
    cu.materials.append(mat)
    S['scene'].collection.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def to_px(ob_or_mat, local):
    """px position of a local point of an object (or of a world matrix)."""
    bpy.context.view_layer.update()
    M = ob_or_mat.matrix_world if hasattr(ob_or_mat, 'matrix_world') else ob_or_mat
    p = M @ Vector(local)
    return (p.x, -p.y)


def leader(px_from, px_to, width=LW['thin'], color=COL['ink'], dot=7):
    """Leader line from a label to a point; a dot at the point."""
    line([px_from, px_to], width, color, z=8.0)
    circle(px_to[0], px_to[1], dot, color, z=8.1)


# ------------------------------------------------------------------ text with real subscripts (round 2)
_ADV = {}


def _ink(s, size, bold):
    """ink extent (x0, x1) of a string, in px, from a temporary text object."""
    cu = bpy.data.curves.new('tmp_measure', 'FONT')
    cu.body = s
    fk = 'fb' if bold else 'fr'
    if fk not in S:
        S[fk] = bpy.data.fonts.load((FONT_B if bold else FONT_R) or '<builtin>')
    cu.font = S[fk]
    cu.size = size
    ob = bpy.data.objects.new('tmp_measure', cu)
    S['scene'].collection.objects.link(ob)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    xs = [v.co.x for v in me.vertices]
    ev.to_mesh_clear()
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    return (min(xs), max(xs)) if xs else (0.0, 0.0)


def advance(s, size, bold=False):
    """advance width of a string (spaces included): ink of '|s|' minus ink of '||'."""
    key = (s, size, bold)
    if key not in _ADV:
        a = _ink('|' + s + '|', size, bold); b = _ink('||', size, bold)
        _ADV[key] = (a[1] - a[0]) - (b[1] - b[0])
    return _ADV[key]


def _segments(s):
    """'hBN, d_s = 2 nm' -> [('hBN, d', 0), ('s', 1), (' = 2 nm', 0)]; '_{ab}' for longer subscripts."""
    out, i, cur = [], 0, ''
    while i < len(s):
        if s[i] == '_' and i + 1 < len(s):
            if cur:
                out.append((cur, 0)); cur = ''
            if s[i + 1] == '{':
                j = s.index('}', i)
                out.append((s[i + 2:j], 1)); i = j + 1
            else:
                out.append((s[i + 1], 1)); i += 2
        else:
            cur += s[i]; i += 1
    if cur:
        out.append((cur, 0))
    return out


def rtext(s, x, y, size=FS['label'], color=COL['ink'], bold=False, ax='LEFT', ay='CENTER', z=5.0, sub_size=None):
    """Text in which '_x' or '_{xy}' is set as a real subscript: smaller (never under TEXT_MIN) and lowered."""
    segs = _segments(s)
    if len(segs) == 1 and segs[0][1] == 0:
        return [text(s, x, y, size, color, bold, ax, ay, z)]
    ss = sub_size or max(TEXT_MIN, round(size * 0.72))
    drop = 0.30 * size
    widths = [advance(t, ss if sub else size, bold) for t, sub in segs]
    tot = sum(widths)
    x0 = x - (tot if ax == 'RIGHT' else (tot / 2 if ax == 'CENTER' else 0.0))
    obs = []
    for (t, sub), wd in zip(segs, widths):
        obs.append(text(t, x0, y + (drop if sub else 0.0), ss if sub else size, color, bold, 'LEFT', ay, z))
        x0 += wd
    return obs


# ------------------------------------------------------------------ the shared 3D cell (round 2)
LINK_NOTE = 'ports and links are ideal in the model; no wiring is designed'
CELL_NM = (136.056, 85.290, 136.056)        # S | gap | S of the 5/5/5 cell (G1) at 1 THz, nm (BRIEF3 Section 4.3)
VIEW_AZ, VIEW_EL = -28.0, 24.0               # the axonometric view of F2(a)


def light3d():
    """The light of F2(a): one sun from the upper left front (the white world adds soft light)."""
    return sun((-0.35, 0.75, 1.0), 2.6, 15)


def view_matrix(cx, cy, az=VIEW_AZ, el=VIEW_EL, zdepth=-2000.0):
    base = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))     # model x -> X, model z -> up, model y -> into the picture
    R = Matrix.Rotation(math.radians(el), 3, 'X') @ Matrix.Rotation(math.radians(az), 3, 'Y') @ base
    return Matrix.Translation((cx, -cy, zdepth)) @ R.to_4x4()


def cell3d(cx, cy, length=600.0, stretches=CELL_NM, t1=True, cut=True, depth=None, name='cell3d', zdepth=-2000.0, kref=None):
    """The ASSEMBLED cell of F2 as a small 3D block, in the view and light of F2(a).
    Layers from the top: T1 (blue), hBN, graphene, hBN, the two S gates (red) with the fill between them, hBN, back gate (grey).
    Thicknesses are exaggerated (schematic); the three stretches along the cell keep their proportions (stretches, in nm,
    scaled so that the whole cell is `length` local units). cut: the layers above the S gates are cut back over the front
    part of the depth, so that the top faces of the two S gates and the layers above them can be seen.
    (cx, cy): px position of the block's centre. Returns the group and px anchor points:
      src / drn: source end / drain end at the graphene (on the cut face), sg_src / sg_drn: front faces of the S gates,
      t1: front edge of T1, bbox: (x0, y0, x1, y1) of the projected block."""
    L = float(length)
    D = depth or 0.42 * L
    k = (kref or L) / 600.0          # kref: draw thicknesses as for a cell of that length (two cells compared side by side)
    th = {'bg': 34 * k, 'hbn': 16 * k, 's': 34 * k, 'gr': 7 * k, 't1': 36 * k}
    grp = empty(name)
    grp.matrix_world = view_matrix(cx, cy, zdepth=zdepth)
    tot = sum(stretches)
    xs = [-L / 2, -L / 2 + L * stretches[0] / tot, -L / 2 + L * (stretches[0] + stretches[1]) / tot, L / 2]
    m = {kk: pbr(COL[kk], 0.6) for kk in ('hbn', 'fill')}          # the materials of F2(a)
    m['t1'] = pbr(COL['t1'], 0.35, 0.6); m['s'] = pbr(COL['s'], 0.35, 0.5)
    m['bg'] = pbr(COL['bg'], 0.4, 0.6); m['gr'] = pbr(COL['gr'], 0.3, 0.0)
    cutd = 0.38 * D if cut else 0.0
    bev = 1.2 * k

    def slab(x0, x1, z0, h, mat, nm, front=-D / 2):
        y0, y1 = front, D / 2
        return box(((x0 + x1) / 2, (y0 + y1) / 2, z0 + h / 2), (x1 - x0, y1 - y0, h), mat, grp, nm, bevel=bev)
    z = -(th['bg'] + th['hbn'] * 3 + th['s'] + th['gr'] + (th['t1'] if t1 else 0)) / 2
    zl = {}
    zl['bg'] = z; slab(xs[0], xs[3], z, th['bg'], m['bg'], 'backgate'); z += th['bg']
    zl['hbn_b'] = z; slab(xs[0], xs[3], z, th['hbn'], m['hbn'], 'hbn_b'); z += th['hbn']
    zl['s'] = z
    slab(xs[0], xs[1], z, th['s'], m['s'], 'S_src')
    slab(xs[1], xs[2], z, th['s'] * 0.999, m['fill'], 'fill')
    slab(xs[2], xs[3], z, th['s'], m['s'], 'S_drn'); z += th['s']
    fr = -D / 2 + cutd
    zl['hbn_s'] = z; slab(xs[0], xs[3], z, th['hbn'], m['hbn'], 'hbn_s', fr); z += th['hbn']
    zl['gr'] = z; slab(xs[0], xs[3], z, th['gr'], m['gr'], 'graphene', fr); z += th['gr']
    zl['hbn_t'] = z; slab(xs[0], xs[3], z, th['hbn'], m['hbn'], 'hbn_t', fr); z += th['hbn']
    if t1:
        zl['t1'] = z; slab(xs[0], xs[3], z, th['t1'], m['t1'], 'T1', fr); z += th['t1']
    ztop = z
    zbot = zl['bg']
    zg = zl['gr'] + th['gr'] / 2
    a = {'group': grp, 'L': L, 'D': D, 'xs': xs, 'z': zl, 'th': th,
         'src': to_px(grp, (xs[0], fr, zg)), 'drn': to_px(grp, (xs[3], fr, zg)),
         'sg_src': to_px(grp, ((xs[0] + xs[1]) / 2, -D / 2, zl['s'] + th['s'] / 2)),
         'sg_drn': to_px(grp, ((xs[2] + xs[3]) / 2, -D / 2, zl['s'] + th['s'] / 2)),
         'sg_src_top': to_px(grp, ((xs[0] + xs[1]) / 2, -D / 2 + cutd * 0.5, zl['s'] + th['s'])),
         'sg_drn_top': to_px(grp, ((xs[2] + xs[3]) / 2, -D / 2 + cutd * 0.5, zl['s'] + th['s'])),
         'fill': to_px(grp, ((xs[1] + xs[2]) / 2, -D / 2, zl['s'] + th['s'] / 2)),
         'gr_front': to_px(grp, ((xs[0] + xs[3]) / 2, fr, zg)),
         't1': to_px(grp, ((xs[0] + xs[3]) / 2, fr, ztop - (th['t1'] / 2 if t1 else th['hbn'] / 2))),
         'bg': to_px(grp, ((xs[0] + xs[3]) / 2, -D / 2, zl['bg'] + th['bg'] / 2)),
         'front_bottom': [to_px(grp, (xx, -D / 2, zbot)) for xx in xs]}
    corners = [to_px(grp, (xx, yy, zz)) for xx in (xs[0], xs[3]) for yy in (-D / 2, D / 2) for zz in (zbot, ztop)]
    a['bbox'] = (min(c[0] for c in corners), min(c[1] for c in corners), max(c[0] for c in corners), max(c[1] for c in corners))
    return a


# ------------------------------------------------------------------ chart helpers (round 2): flat geometry in the style of F7
def marker(cx, cy, shape, color, r=15, z=3.0, open_=False):
    """Series markers that can be told apart in grey: 'circle', 'square', 'triangle', 'diamond'; open_ = white inside."""
    if shape == 'circle':
        pts = [(cx + r * math.cos(2 * math.pi * k / 40), cy + r * math.sin(2 * math.pi * k / 40)) for k in range(40)]
    elif shape == 'square':
        q = r * 0.88; pts = [(cx - q, cy - q), (cx + q, cy - q), (cx + q, cy + q), (cx - q, cy + q)]
    elif shape == 'triangle':
        q = r * 1.2; pts = [(cx, cy - q), (cx + q * 0.95, cy + q * 0.62), (cx - q * 0.95, cy + q * 0.62)]
    else:
        q = r * 1.2; pts = [(cx, cy - q), (cx + q, cy), (cx, cy + q), (cx - q, cy)]
    poly(pts, color, z)
    if open_:
        sh = 0.55
        poly([(cx + (x - cx) * sh, cy + (y - cy) * sh) for (x, y) in pts], COL['white'], z + 0.1)


def axis_frame(x0, y0, x1, y1, color=COL['ink'], width=LW['thin']):
    """thin dark axes: left and bottom."""
    line([(x0, y0), (x0, y1), (x1, y1)], width, color, z=2.0)


def guide(x0, x1, y, color='#E3E3E3', width=LW['thin']):
    line([(x0, y), (x1, y)], width, color, z=0.2)


# ------------------------------------------------------------------ Part VI: data and charts (also for F8 to F12)
def load_data():
    """fc6_data.json, written by extract_data.py from the study's stored files (next to this module)."""
    return json.load(open(os.path.join(HERE, 'fc6_data.json'), encoding='utf-8'))


class Chart:
    """A data rectangle in px: (x0, y0) top-left, w x h; data ranges xr, yr. Maps data -> px and draws axes, ticks, labels."""

    def __init__(self, x0, y0, w, h, xr, yr):
        self.x0, self.y0, self.w, self.h, self.xr, self.yr = x0, y0, w, h, xr, yr

    def X(self, v):
        return self.x0 + (v - self.xr[0]) / (self.xr[1] - self.xr[0]) * self.w

    def Y(self, v):
        return self.y0 + self.h - (v - self.yr[0]) / (self.yr[1] - self.yr[0]) * self.h

    def P(self, x, y):
        return (self.X(x), self.Y(y))

    def frame(self, xticks, yticks, xlabel=None, ylabel=None, xfmt='%g', yfmt='%g', grid=True, size=FS['small'], ylabel_dx=None):
        x1, y1 = self.x0 + self.w, self.y0 + self.h
        if grid:
            for v in yticks:
                guide(self.x0, x1, self.Y(v))
        axis_frame(self.x0, self.y0, x1, y1)
        for v in xticks:
            line([(self.X(v), y1), (self.X(v), y1 + 14)], LW['thin'], COL['ink'], z=2.0)
            text(xfmt % v if isinstance(xfmt, str) else xfmt(v), self.X(v), y1 + 22, size, COL['ink'], False, 'CENTER', 'TOP')
        for v in yticks:
            line([(self.x0 - 14, self.Y(v)), (self.x0, self.Y(v))], LW['thin'], COL['ink'], z=2.0)
            text(yfmt % v if isinstance(yfmt, str) else yfmt(v), self.x0 - 24, self.Y(v), size, COL['ink'], False, 'RIGHT', 'CENTER')
        if xlabel:
            text(xlabel, self.x0 + self.w / 2, y1 + 22 + size * 1.35, FS['label'], COL['ink'], False, 'CENTER', 'TOP')
        if ylabel:
            dx = ylabel_dx if ylabel_dx is not None else 150
            text(ylabel, self.x0 - dx, self.y0 + self.h / 2, FS['label'], COL['ink'], False, 'CENTER', 'CENTER', rot=90)

    def series(self, xs, ys, color, width=LW['line'], dash=False, z=2.5):
        pts = [self.P(x, y) for x, y in zip(xs, ys)]
        if not dash:
            return line(pts, width, color, z)
        return dashed_path(pts, width, color, z=z)


def dashed_path(pts, width=LW['line'], color=COL['ink'], dash=22, gap=14, z=2.5):
    """a dashed polyline that keeps its dash pattern across vertices."""
    segs, cur, s, on = [], [pts[0]], 0.0, True
    for a, b in zip(pts[:-1], pts[1:]):
        a = Vector(a); b = Vector(b)
        L = (b - a).length
        pos = 0.0
        while pos < L - 1e-9:
            lim = (dash if on else gap) - s
            step = min(lim, L - pos)
            p = a + (b - a) * ((pos + step) / L)
            if on:
                cur.append((p.x, p.y))
            pos += step; s += step
            if s >= (dash if on else gap) - 1e-9:
                if on and len(cur) > 1:
                    segs.append(cur)
                on = not on; s = 0.0
                cur = [(p.x, p.y)]
    if on and len(cur) > 1:
        segs.append(cur)
    return [line(c, width, color, z) for c in segs]


# ------------------------------------------------------------------ checks and render
def text_boxes():
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for ob, s in S['texts']:
        ev = ob.evaluated_get(dg)
        try:
            me = ev.to_mesh()
        except Exception:
            continue
        xs, ys = [], []
        M = ob.matrix_world
        for v in me.vertices:
            p = M @ v.co
            xs.append(p.x); ys.append(-p.y)
        ev.to_mesh_clear()
        if xs:
            out.append((s, min(xs), min(ys), max(xs), max(ys), ob.data.size))
    return out


def keepout(x, y, w, h, tag=''):
    """Register a rectangle that no text may overlap (e.g. a wave panel)."""
    S['keepout'].append((tag, x, y, x + w, y + h))


def check_layout(name, margin=20):
    bx = text_boxes()
    Wd, Hd = S['W'], S['H']
    problems = []
    for (s, x0, y0, x1, y1, sz) in bx:
        if x0 < margin or y0 < margin or x1 > Wd - margin or y1 > Hd - margin:
            problems.append('OUTSIDE/EDGE: %r box (%.0f,%.0f)-(%.0f,%.0f)' % (s, x0, y0, x1, y1))
        if sz < TEXT_MIN:
            problems.append('SMALL: %r size %.1f' % (s, sz))
    for i in range(len(bx)):
        for j in range(i + 1, len(bx)):
            a, b = bx[i], bx[j]
            if a[1] < b[3] - 2 and b[1] < a[3] - 2 and a[2] < b[4] - 2 and b[2] < a[4] - 2:
                problems.append('OVERLAP: %r and %r' % (a[0], b[0]))
    for (s, x0, y0, x1, y1, sz) in bx:
        for (tag, k0, l0, k1, l1) in S['keepout']:
            if x0 < k1 and k0 < x1 and y0 < l1 and l0 < y1:
                problems.append('IN KEEPOUT %s: %r' % (tag, s))
    rep = {'figure': name, 'n_texts': len(bx), 'min_size': min([b[5] for b in bx]) if bx else None, 'problems': problems,
           'boxes': [[b[0], round(b[1]), round(b[2]), round(b[3]), round(b[4])] for b in bx]}
    os.makedirs(WORK, exist_ok=True)
    json.dump(rep, open(os.path.join(WORK, name + '_layout.json'), 'w'), indent=1)
    print('FC6 LAYOUT %s: %d texts, min size %s, %d problems' % (name, len(bx), rep['min_size'], len(problems)))
    for p in problems:
        print('FC6   ', p)
    return problems


def finish(name):
    check_layout(name)
    sc = S['scene']
    stamps_off(sc)
    if MODE == 'final':
        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, name + '.png')
    else:
        os.makedirs(WORK, exist_ok=True)
        path = os.path.join(WORK, name + ('_full.png' if MODE == 'full' else '_preview.png'))
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print('FC6 RENDERED', path, sc.render.resolution_x, 'x', sc.render.resolution_y)
    return path
