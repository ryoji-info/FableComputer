# fc7_common.py - shared module of the charts and diagrams F2, F8, F9, F10, F11 and F13 of "The Fable Computer, Part VII".
# It is the module of the scale drawings of Part VII (which comes from Part VI's fc6_common.py: the same camera, light, materials,
# render settings and layout check) with a section for charts at its end: the chart class, white grounds behind labels, markers and
# bars of the two codes, wrapped notes, and the data file fc7_data.json.
# Every figure is one Blender scene, seen by one orthographic camera that looks straight down the -Z axis.
# Diagram coordinates are PIXELS of a 2400-wide picture: x to the right, y DOWN from the top-left corner.
# A point (x, y) of the diagram is the world point (x, -y, z). Flat diagram parts are emission surfaces
# (exact colours, no shading); 3D models are built in a group (an empty) that is rotated to show an oblique,
# axonometric view under the same camera, lit by a white world and one sun.
#
# Usage inside a figure script:
#   import sys, os; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
#   import fc7_common as C
#   C.new_scene(2400, 1500)
#   ... C.rect(...), C.text(...), C.arrow(...)
#   C.finish('F2')        # checks the layout, renders out\F2.png (or a preview into work\, see below)
#
# Command line (after "--"): "preview" 800 px wide, few samples, into work\; "full" final size, few samples, into work\;
# "final" (default) final size and samples, into out\.  "cpu" / "gpu" choose the processor (preview and full: cpu; final: gpu);
# "t<number>" limits the threads of the processor (default 4); "s<number>" sets the samples.
import bpy, bmesh, math, os, sys, json
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'out')
WORK = os.path.join(ROOT, 'work')
# Arial (the font of Part V's figures). The folder can be set with the environment variable FC7_FONT_DIR; the default is the
# standard Windows font folder (from the WINDIR variable). Without Arial, Blender's built-in font is used (layout check may differ).
_FONT_DIR = os.environ.get('FC7_FONT_DIR') or os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts')
FONT_R = os.path.join(_FONT_DIR, 'arial.ttf')
FONT_B = os.path.join(_FONT_DIR, 'arialbd.ttf')
if not (os.path.isfile(FONT_R) and os.path.isfile(FONT_B)):
    print('FC7: Arial not found in', _FONT_DIR, '- Blender\'s built-in font is used')
    FONT_R = FONT_B = None

# ------------------------------------------------------------------ colours (sRGB hex)
COL = {
    'bit1':   '#E69F00',   # bit 1: amber
    'bit0':   '#00897B',   # bit 0: teal
    'clock':  '#B0287A',   # the 1-THz clock (lines, words): magenta
    't1':     '#2A4F9A',   # clock gate, two halves TL and TR: blue
    'strip':  '#9575CD',   # the read strips: violet (as the shared conventions of the paper ask)
    's':      '#CC2A2A',   # S gates: red
    'cont':   '#C9A24A',   # side contacts: gold
    'hbn':    '#BFE3C8',   # hBN: pale green
    'gr':     '#1C1C1C',   # graphene: near black
    'bg':     '#7A828E',   # back gate: grey
    'sub':    '#D3D8DF',   # light grey
    'fill':   '#ECE6D6',   # light warm grey
    'ink':    '#1E1E1E',   # text and outlines
    'mid':    '#5E5E5E',   # secondary text, axes
    'light':  '#BDBDBD',   # guide lines
    'pale':   '#F1F1F1',   # box fill
    'good':   '#1B7F4B',   # "published at these numbers"
    'bad':    '#A33B1F',   # "not found as a published device"
    'white':  '#FFFFFF',
    'code1':  '#1E1E1E',   # first code in charts: filled markers, solid lines, black bars (as in Part VI)
    'code2':  '#2A4F9A',   # second code in charts: open markers, dashed lines, white bars with a blue outline (as in Part VI)
    'one':    '#6E6E6E',   # data of one program (design, gain, kinetic): grey, always with the program's name beside it
    'grid':   '#E3E3E3',   # grid lines
    'band':   '#F4F4F4',   # pale ground of a part of a panel
}
TEXT_MIN = 50          # smallest font size used (units = px); Arial cap height 0.716 em -> 35.8 px >= 34 px
FS = {'small': 50, 'label': 54, 'body': 56, 'title': 60, 'panel': 66}
LW = {'thin': 3.0, 'line': 5.0, 'thick': 7.0, 'wave': 6.0}   # line widths in px

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MODE = 'preview' if 'preview' in ARGS else ('full' if 'full' in ARGS else 'final')   # full: final size, few samples, into work\
DEVICE = 'CPU' if ('cpu' in ARGS or (MODE != 'final' and 'gpu' not in ARGS)) else 'GPU'
THREADS = ([int(a[1:]) for a in ARGS if a.startswith('t') and a[1:].isdigit()] or [4])[0]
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
    S.update(W=width, H=height, texts=[], mats={}, n=0, keepout=[], segs=[], meas=[], cover=[])
    r = sc.render
    r.engine = 'CYCLES'
    if DEVICE == 'GPU':
        try:
            prefs = bpy.context.preferences.addons['cycles'].preferences
            prefs.compute_device_type = 'OPTIX'
            prefs.get_devices()
            for d in prefs.devices:
                d.use = (d.type == 'OPTIX')
            sc.cycles.device = 'GPU'
        except Exception as e:
            print('FC7: GPU not set, CPU used:', e)
    else:
        sc.cycles.device = 'CPU'
        r.threads_mode = 'FIXED'
        r.threads = THREADS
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


def line(points, width=LW['line'], color=COL['ink'], z=1.0, closed=False, name='line', check=True):
    """Polyline of constant width (px), mitred, as a flat ribbon mesh."""
    if check:
        _seg(points, width, z, closed)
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


def clock_mark(cx, cy, r=30):
    """magenta disc with a one-period sine: the 1-THz clock"""
    circle(cx, cy, r, COL['white'], z=1.2)
    ring(cx, cy, r, LW['thin'] + 1, COL['clock'], z=1.4)
    line(wave_pts(cx - r * 0.62, cy, r * 1.24, r * 0.40, 1.0, +1), LW['thin'], COL['clock'], z=1.5)


def tint(hexcol, t=0.55):
    """a pale tint of a colour (t = share of white): parts that are layout of the drawing and not in the model"""
    h = hexcol.lstrip('#')
    return '#%02X%02X%02X' % tuple(int(round(v + (255 - v) * t)) for v in (int(h[i:i + 2], 16) for i in (0, 2, 4)))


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


# ------------------------------------------------------------------ Part VII: lengths, dimension lines, checks
def _seg(points, width, z, closed):
    """remember every line for the check 'line through text'"""
    p = [(float(q[0]), float(q[1])) for q in points]
    if closed:
        p = p + p[:1]
    S['segs'].append((p, float(width), float(z)))


def cover(x0, y0, x1, y1):
    """a rectangle on which lines may lie under a text on purpose (a white ground hides them, or the text belongs to the line)"""
    S['cover'].append((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))


def measured(name, ob, nm, scale, axis='x'):
    """register an object whose size along the picture axis x or y must be nm * scale layout units (checked in the finished scene)"""
    S['meas'].append(dict(name=name, ob=ob, nm=float(nm), scale=float(scale), axis=axis))
    return ob


def srect(x, y, w, h, color, z=0.0, name='rect', nmw=None, nmh=None, scale=None):
    """a rectangle to scale: nmw, nmh are the lengths in nm that it stands for (they are measured again in the finished scene)"""
    ob = rect(x, y, w, h, color, z, name=name)
    if nmw is not None:
        measured(name + ' (x)', ob, nmw, scale, 'x')
    if nmh is not None:
        measured(name + ' (y)', ob, nmh, scale, 'y')
    return ob


def outline(x, y, w, h, width=2.0, color=None, z=1.0):
    return line(rect_pts(x, y, w, h), width, color or COL['ink'], z, closed=True, check=False)


def dim_h(xa, xb, y, label=None, ya=None, size=FS['small'], color=None, above=True, head=16, lx=None, ax='CENTER', inside=True, ext_to=None, width=2.5, dy=8, bold=False):
    """horizontal dimension line between xa and xb at the height y; ya: height at which the thin extension lines start (the part);
    label above (or below) the line, at lx if given; inside=False: only the extension lines and a short bar (for very small lengths)"""
    color = color or COL['ink']
    if ya is not None:
        e = y + (12 if ya < y else -12)
        for xx in (xa, xb):
            line([(xx, ya), (xx, e)], 2.0, COL['mid'], z=1.6)
    if inside:
        arrow((xa, y), (xb, y), width, color, head=head, headw=head * 0.7, z=1.8, both=True)
    else:
        line([(xa, y), (xb, y)], width + 2.5, color, z=1.8)
    if label:
        cx = (xa + xb) / 2 if lx is None else lx
        text(label, cx, y - dy if above else y + dy, size, color, bold, ax, 'BOTTOM' if above else 'TOP')


def dim_v(ya, yb, x, label=None, xa=None, size=FS['small'], color=None, left=True, head=16, rot=90.0, width=2.5, dx=12, ly=None):
    """vertical dimension line between ya and yb at x; label turned by rot on its left (or right) side"""
    color = color or COL['ink']
    if xa is not None:
        e = x + (12 if xa < x else -12)
        for yy in (ya, yb):
            line([(xa, yy), (e, yy)], 2.0, COL['mid'], z=1.6)
    arrow((x, ya), (x, yb), width, color, head=head, headw=head * 0.7, z=1.8, both=True)
    if label:
        cy = (ya + yb) / 2 if ly is None else ly
        text(label, x - dx if left else x + dx, cy, size, color, False, 'CENTER' if rot else ('RIGHT' if left else 'LEFT'),
             ('BOTTOM' if left else 'TOP') if rot else 'CENTER', rot=rot)


def scale_bar(x, y, nm, scale, label=None, size=FS['small'], color=None, below=False, h=12):
    """a scale bar: black bar with end ticks; its length is checked with the others"""
    color = color or COL['ink']
    w = nm * scale
    ob = rect(x, y - h / 2, w, h, color, z=2.0, name='scale_bar_%g_nm' % nm)
    measured('scale bar %g nm' % nm, ob, nm, scale, 'x')
    for xx in (x, x + w):
        line([(xx, y - 14), (xx, y + 14)], 4, color, z=2.1, check=False)
    text(label or ('%g nm' % nm), x + w + 16, y, size, color, False, 'LEFT', 'CENTER')
    return ob


def dashed_rect(x, y, w, h, width=LW['thin'], color=None, dash=16, gap=10, z=2.0):
    pts = rect_pts(x, y, w, h)
    return dashed_path(pts + [pts[0]], width, color or COL['ink'], dash, gap, z)


def label_lines(lines, x, y, size=FS['small'], color=None, first_bold=True, lead=1.2, ax='LEFT', colors=None):
    """a small block of text: first line bold, the others in the second grey; y = middle of the first line"""
    for k, s in enumerate(lines):
        c = (colors[k] if colors else None) or ((color or COL['ink']) if (k == 0 and first_bold) else COL['mid'])
        text(s, x, y + k * size * lead, size, c, first_bold and k == 0, ax, 'CENTER')


def scale_report(name):
    """every registered length, measured in the finished scene (world coordinates of the mesh), against the number of fc7_data.py"""
    bpy.context.view_layer.update()
    rows, worst = [], 0.0
    for m in S['meas']:
        ob = m['ob']
        M = ob.matrix_world
        k = 0 if m['axis'] == 'x' else (1 if m['axis'] == 'y' else 2)
        c = [(M @ v.co)[k] for v in ob.data.vertices] if m.get('world', True) else [v.co[k] for v in ob.data.vertices]
        got = (max(c) - min(c)) / m['scale']
        rows.append(dict(what=m['name'], axis=m['axis'], should_be_nm=m['nm'], measured_nm=round(got, 4), difference_nm=round(got - m['nm'], 4)))
        worst = max(worst, abs(got - m['nm']))
    os.makedirs(WORK, exist_ok=True)
    json.dump(dict(figure=name, lengths=len(rows), largest_difference_nm=round(worst, 5), rows=rows),
              open(os.path.join(WORK, name + '_scale.json'), 'w'), indent=1)
    print('FC7 SCALE %s: %d lengths measured in the scene, largest difference %.4f nm' % (name, len(rows), worst))
    return worst


def check_lines_on_text(boxes, slack=4):
    """lines that cross the box of a text (each box made smaller by slack)"""
    out = []

    def hit(p, q, b):
        # does the segment p-q touch the box b = (x0, y0, x1, y1)?   (Liang-Barsky)
        x0, y0 = p; dx, dy = q[0] - p[0], q[1] - p[1]
        t0, t1 = 0.0, 1.0
        for pp, qq in ((-dx, x0 - b[0]), (dx, b[2] - x0), (-dy, y0 - b[1]), (dy, b[3] - y0)):
            if abs(pp) < 1e-12:
                if qq < 0:
                    return False
            else:
                t = qq / pp
                if pp < 0:
                    t0 = max(t0, t)
                else:
                    t1 = min(t1, t)
                if t0 > t1:
                    return False
        return True
    for (s, x0, y0, x1, y1, sz) in boxes:
        if any(c[0] - 1 <= x0 and c[1] - 1 <= y0 and c[2] + 1 >= x1 and c[3] + 1 >= y1 for c in S['cover']):
            continue
        b = (x0 + slack, y0 + slack, x1 - slack, y1 - slack)
        if b[0] >= b[2] or b[1] >= b[3]:
            continue
        for (pts, wd, z) in S['segs']:
            e = wd / 2.0
            bb = (b[0] - e, b[1] - e, b[2] + e, b[3] + e)
            if any(hit(p, q, bb) for p, q in zip(pts[:-1], pts[1:])):
                out.append('LINE ON TEXT: %r, line near (%.0f, %.0f)-(%.0f, %.0f)' % (s, pts[0][0], pts[0][1], pts[-1][0], pts[-1][1]))
                break
    return out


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
    problems += check_lines_on_text(bx)
    rep = {'figure': name, 'n_texts': len(bx), 'min_size': min([b[5] for b in bx]) if bx else None, 'problems': problems,
           'boxes': [[b[0], round(b[1]), round(b[2]), round(b[3]), round(b[4])] for b in bx]}
    os.makedirs(WORK, exist_ok=True)
    json.dump(rep, open(os.path.join(WORK, name + '_layout.json'), 'w'), indent=1)
    print('FC7 LAYOUT %s: %d texts, min size %s, %d problems' % (name, len(bx), rep['min_size'], len(problems)))
    for p in problems:
        print('FC7   ', p)
    return problems


def finish(name):
    check_layout(name)
    scale_report(name)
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
    print('FC7 RENDERED', path, sc.render.resolution_x, 'x', sc.render.resolution_y)
    return path


# ------------------------------------------------------------------ charts (figure maker B)
def load_data():
    """fc7_data.json, written by extract_data.py from the stored files of the study (next to this module)."""
    return json.load(open(os.path.join(HERE, 'fc7_data.json'), encoding='utf-8'))


def ground(x0, y0, x1, y1, color=None, z=0.6):
    """a white ground (above the grid, below curves and texts); lines that it hides are allowed to run under the texts on it"""
    rect(x0, y0, x1 - x0, y1 - y0, color or COL['white'], z=z)
    cover(x0, y0, x1, y1)


def ptext(s, x, y, size=FS['small'], color=COL['ink'], bold=False, ax='LEFT', ay='CENTER', pad=8, gz=0.6):
    """text on a white ground of its own size (ay: CENTER, or TOP)"""
    w = advance(s, size, bold)
    xa = x - (w if ax == 'RIGHT' else (w / 2 if ax == 'CENTER' else 0.0))
    yc = y if ay == 'CENTER' else y + size * 0.42
    ground(xa - pad, yc - size * 0.55, xa + w + pad, yc + size * 0.60, z=gz)
    return text(s, x, y, size, color, bold, ax, ay)


def wrap(s, width, size=FS['small'], bold=False):
    """break a text into lines that are at most width px long (measured with the font)"""
    out, cur = [], ''
    for w in s.split(' '):
        t_ = (cur + ' ' + w) if cur else w
        if cur and advance(t_, size, bold) > width:
            out.append(cur); cur = w
        else:
            cur = t_
    if cur:
        out.append(cur)
    return out


def note(s, x, y, width, size=FS['small'], color=None, bold=False, lead=1.22):
    """a wrapped grey note; returns the y below its last line"""
    ls = []
    for part in (s if isinstance(s, (list, tuple)) else [s]):
        ls += wrap(part, width, size, bold)
    for i, l in enumerate(ls):
        text(l, x, y + i * size * lead, size, color or COL['mid'], bold, 'LEFT', 'TOP')
    return y + len(ls) * size * lead


class Chart:
    """A data rectangle in px: (x0, y0) top-left, w x h; data ranges xr, yr (linear, or logarithmic with xlog / ylog)."""

    def __init__(self, x0, y0, w, h, xr, yr, xlog=False, ylog=False):
        self.x0, self.y0, self.w, self.h, self.xr, self.yr, self.xlog, self.ylog = x0, y0, w, h, xr, yr, xlog, ylog

    @staticmethod
    def _f(v, r, lg):
        return (math.log(v / r[0]) / math.log(r[1] / r[0])) if lg else (v - r[0]) / (r[1] - r[0])

    def X(self, v):
        return self.x0 + self._f(v, self.xr, self.xlog) * self.w

    def Y(self, v):
        return self.y0 + self.h - self._f(v, self.yr, self.ylog) * self.h

    def P(self, x, y):
        return (self.X(x), self.Y(y))

    def frame(self, xticks, yticks, xlabel=None, ylabel=None, xfmt='%g', yfmt='%g', grid=True, size=FS['small'], ylabel_dx=150,
              xlabel_dy=None, bottom=True):
        x1, y1 = self.x0 + self.w, self.y0 + self.h
        if grid:
            for v in yticks:
                line([(self.x0, self.Y(v)), (x1, self.Y(v))], LW['thin'], COL['grid'], z=0.2)
        if bottom:
            axis_frame(self.x0, self.y0, x1, y1)
        else:
            line([(self.x0, self.y0), (self.x0, y1)], LW['thin'], COL['ink'], z=2.0)
        for v in xticks:
            line([(self.X(v), y1), (self.X(v), y1 + 14)], LW['thin'], COL['ink'], z=2.0)
            text((xfmt % v if isinstance(xfmt, str) else xfmt(v)).replace('-', '\u2212'), self.X(v), y1 + 22, size, COL['ink'], False, 'CENTER', 'TOP')
        for v in yticks:
            line([(self.x0 - 14, self.Y(v)), (self.x0, self.Y(v))], LW['thin'], COL['ink'], z=2.0)
            text((yfmt % v if isinstance(yfmt, str) else yfmt(v)).replace('-', '\u2212'), self.x0 - 24, self.Y(v), size, COL['ink'], False, 'RIGHT', 'CENTER')
        if xlabel:
            text(xlabel, self.x0 + self.w / 2, y1 + (xlabel_dy if xlabel_dy is not None else 22 + size * 1.35), FS['small'], COL['ink'], False, 'CENTER', 'TOP')
        if ylabel:
            text(ylabel, self.x0 - ylabel_dx, self.y0 + self.h / 2, FS['small'], COL['ink'], False, 'CENTER', 'CENTER', rot=90)

    def series(self, xs, ys, color, width=LW['line'], dash=False, z=2.5, pattern=(22, 14)):
        pts = [self.P(x, y) for x, y in zip(xs, ys)]
        if not dash:
            return line(pts, width, color, z)
        return dashed_path(pts, width, color, dash=pattern[0], gap=pattern[1], z=z)

    def hline(self, v, color=COL['ink'], width=LW['line'], dash=False, z=1.1, x0=None, x1=None):
        p = [(self.x0 if x0 is None else x0, self.Y(v)), (self.x0 + self.w if x1 is None else x1, self.Y(v))]
        return dashed_path(p, width, color, dash=16, gap=12, z=z) if dash else line(p, width, color, z)

    def vline(self, v, color=COL['mid'], width=LW['line'], dash=True, z=1.0, y0=None, y1=None):
        p = [(self.X(v), self.y0 if y0 is None else y0), (self.X(v), self.y0 + self.h if y1 is None else y1)]
        return dashed_path(p, width, color, dash=16, gap=12, z=z) if dash else line(p, width, color, z)


def mark(x, y, shape, code, r=15, z=3.2, color=None):
    """marker of a code: code 1 filled, code 2 open; code 0: one program, grey and filled; code -1: one program, grey and open"""
    col = color or {1: COL['code1'], 2: COL['code2'], 0: COL['one'], -1: COL['one']}[code]
    op = code in (2, -1)
    marker(x, y, shape, col, r=r, z=z + (0.4 if op else 0.0), open_=op)


def cross(x, y, r=15, color=COL['ink'], width=6, z=3.6):
    """a cross (x): a thing that does not exist or failed"""
    line([(x - r, y - r), (x + r, y + r)], width, color, z, check=False)
    line([(x - r, y + r), (x + r, y - r)], width, color, z, check=False)


def bar(x, y0, w, y1, code, color=None, z=1.6, lw=4):
    """a bar between the px heights y0 (base line) and y1: code 1 filled; code 2 white with an outline; code 0 grey; code -1 white, grey outline"""
    top, bot = min(y0, y1), max(y0, y1)
    col = color or {1: COL['code1'], 2: COL['code2'], 0: COL['one'], -1: COL['one']}[code]
    rect(x, top, w, max(bot - top, 1.0), col, z=z)
    if code in (2, -1) and bot - top > 2 * lw and w > 2 * lw:
        rect(x + lw, top + lw, w - 2 * lw, bot - top - lw, COL['white'], z=z + 0.1)


def swatch(x, y, code, w=60, h=44, color=None):
    """legend sample of a bar"""
    bar(x, y + h / 2, w, y - h / 2, code, color)
    line([(x, y + h / 2), (x + w, y + h / 2)], 4, color or {1: COL['code1'], 2: COL['code2'], 0: COL['one'], -1: COL['one']}[code], z=1.9, check=False)
