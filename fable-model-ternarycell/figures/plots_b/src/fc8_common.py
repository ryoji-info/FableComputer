# fc8_common.py - shared module of the charts and diagrams F2, F9, F10, F11, F12 and F15 of "The Fable Computer, Part VIII" (Blender 5.3).
# It is the module of Part VIII's other figures (the same camera, materials, render settings, fonts, colours and layout check, from
# Part VII's fc7_common.py), with helpers for bars, patterned bars and range marks added at the end.
# Every figure is one Blender scene, seen by one orthographic camera that looks straight down the -Z axis.
# Diagram coordinates are UNITS of a 2400-wide picture: x to the right, y DOWN from the top-left corner.
# A point (x, y) of the diagram is the world point (x, -y, z). Flat diagram parts are emission surfaces (exact colours, no shading);
# solids are built in a group (an empty) that is rotated to show an oblique view under the same camera.
#
# Usage inside a figure script:
#   import sys, os; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
#   import fc8_common as C
#   C.new_scene(2400, 1500)
#   ... C.rect(...), C.text(...), C.arrow(...)
#   C.finish('F9')        # checks the layout, renders out\F9.png (or a preview into work\, see below)
#
# Numbers: fc8_data.json, written by extract_data.py from the stored results of the study.  D = C.block('F9') gives the block of a figure.
# Every plotted mark is noted with C.note_mark(...); finish() writes them into work\<figure>_marks.json, and check_figures.py compares
# their places in the picture with the stored results.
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
# Arial (the font of Part V's figures). The folder can be set with the environment variable FC8_FONT_DIR; the default is the
# standard Windows font folder (from the WINDIR variable). Without Arial, Blender's built-in font is used (layout check may differ).
_FONT_DIR = os.environ.get('FC8_FONT_DIR') or os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts')
FONT_R = os.path.join(_FONT_DIR, 'arial.ttf')
FONT_B = os.path.join(_FONT_DIR, 'arialbd.ttf')
if not (os.path.isfile(FONT_R) and os.path.isfile(FONT_B)):
    print('FC8: Arial not found in', _FONT_DIR, '- Blender\'s built-in font is used')
    FONT_R = FONT_B = None

# ------------------------------------------------------------------ colours (sRGB hex)
COL = {
    'plus':   '#E69F00',   # weight +1; the high level set: amber
    'minus':  '#00897B',   # weight -1; the low level set: teal
    'zero':   '#9A9A9A',   # weight 0: grey
    'clock':  '#B0287A',   # the 1-THz clock and the input it carries (lines, words): magenta
    't1':     '#2A4F9A',   # top gate, two halves TL and TR: blue
    'strip':  '#9575CD',   # the read strips (same layer of metal as the top gate): violet, as in Part VII
    's':      '#CC2A2A',   # S gates: red
    'cont':   '#C9A24A',   # side contacts and their ground metal: brass
    'hbn':    '#BFE3C8',   # hBN: pale green
    'gr':     '#1C1C1C',   # graphene: near black
    'bg':     '#7A828E',   # back gate: grey
    'sub':    '#D3D8DF',   # light grey
    'fill':   '#ECE6D6',   # light warm grey
    'mem':    '#5B7C99',   # memory (F13, F14): slate
    'ink':    '#1E1E1E',   # text and outlines
    'mid':    '#5E5E5E',   # secondary text, axes
    'light':  '#BDBDBD',   # guide lines
    'pale':   '#F1F1F1',   # box fill
    'good':   '#1B7F4B',   # mark "exists"
    'part':   '#B07A00',   # mark "in part"
    'bad':    '#A33B1F',   # mark "not found"; a wrong read
    'code1':  '#1E1E1E',   # first code in charts: solid lines, filled markers
    'code2':  '#2A4F9A',   # second code in charts: dashed lines, open markers
    'one':    '#8A8A8A',   # one program (the design program): grey
    'grid':   '#E3E3E3',   # grid lines of charts
    'cloud':  '#7C8797',   # one dot = one read (first code, thermal noise)
    'amb':    '#9A6A00',   # words that belong to amber marks (amber itself is too pale for text)
    'white':  '#FFFFFF',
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

# ------------------------------------------------------------------ the numbers (fc8_data.json, written by extract_data.py)
DATA = json.load(open(os.path.join(HERE, 'fc8_data.json'), encoding='utf-8')) if os.path.isfile(os.path.join(HERE, 'fc8_data.json')) else {}
MARKS = []


def block(name):
    """the data of one figure"""
    return DATA[name]


def note_mark(series, what, value, x, y, axis='y', chart=None):
    """remember a plotted mark: its series, what it stands for (for example 'K=16'), the stored value(s), its place in the picture"""
    MARKS.append(dict(series=series, what=what, value=value, x=round(float(x), 3), y=round(float(y), 3), axis=axis, chart=chart))


def minus(s_):
    """a typographic minus sign in place of the hyphen in front of numbers"""
    return str(s_).replace('-', '\u2212')


def signed(v, digits=2):
    return ('+' if v > 0 else '\u2212' if v < 0 else '') + ('%.*f' % (digits, abs(v)))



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
            print('FC8: GPU not set, CPU used:', e)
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


LIGHT = Vector((-0.35, 0.75, 1.0)).normalized()        # towards the light, for facet()
SHADE = (0.55, 0.52)                                   # brightness of a face = first + second x (normal . LIGHT), a face turned away: the first


def facet(hexcol):
    """a face of a solid: the exact colour, darkened by the angle between face and light alone.  Every flat face gets one even shade, so the
    picture has no noise of rendering, needs no denoiser, and its file stays small (Part VIII; Part VII's panels used pbr() with light)"""
    key = 'F' + hexcol
    if key in S['mats']:
        return S['mats'][key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    dot = nt.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = tuple(LIGHT)
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; mx.inputs[1].default_value = 0.0
    ma = nt.nodes.new('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = SHADE[1]; ma.inputs[2].default_value = SHADE[0]
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = hex2lin(hexcol)
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(geo.outputs['Normal'], dot.inputs[0]); nt.links.new(dot.outputs['Value'], mx.inputs[0]); nt.links.new(mx.outputs[0], ma.inputs[0])
    nt.links.new(ma.outputs[0], e.inputs['Strength']); nt.links.new(e.outputs[0], o.inputs['Surface'])
    S['mats'][key] = m
    return m


def pbr(hexcol, rough=0.55, metal=0.0, name=None):
    if S.get('facets'):
        return facet(hexcol)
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
    color = color or COL['clock']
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
    c = COL['plus'] if val else COL['minus']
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


# ------------------------------------------------------------------ names of the S gates (as in Part VII)
S_IN, S_OUT, S_OUTL, S_OUTR = 'S_{in}', 'S_{out}', 'S_{out,L}', 'S_{out,R}'      # Si, So, SoL, SoR in the study's files
_BASELINE = {}


def _to_baseline(size, bold, ay):
    """distance (px, down) from the anchor of a text object to its baseline, from a temporary 'H'"""
    key = (size, bold, ay)
    if key not in _BASELINE:
        ob = text('H', 0.0, 0.0, size, COL['ink'], bold, 'LEFT', ay, check=False, name='tmp_measure')
        bpy.context.view_layer.update()
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me = ev.to_mesh()
        _BASELINE[key] = -min(v.co.y for v in me.vertices)
        ev.to_mesh_clear()
        cu = ob.data
        bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    return _BASELINE[key]


def stext(s, x, y, size=FS['small'], color=COL['ink'], bold=False, ax='LEFT', ay='CENTER', z=5.0, base=None):
    """A text in which '_{..}' is a real subscript.  The S before it is a little larger than the text (base), so that the subscript can
    keep the smallest text size.  All parts stand on the baseline of an ordinary text at y; a text without '_{' is set by text() as ever."""
    if '_{' not in s:
        return [text(s, x, y, size, color, bold, ax, ay, z)]
    base = base or max(size, 58)
    sub = max(TEXT_MIN, round(0.70 * base))
    parts, segs = [], _segments(s)
    for k, (t, low) in enumerate(segs):
        if low:
            parts.append((t, sub, 0.19 * base))
        elif k + 1 < len(segs) and t.endswith('S'):
            parts += ([(t[:-1], size, 0.0)] if t[:-1] else []) + [('S', base, 0.0)]
        else:
            parts.append((t, size, 0.0))
    widths = [advance(t, sz, bold) for t, sz, dy in parts]
    x0 = x - (sum(widths) if ax == 'RIGHT' else (sum(widths) / 2 if ax == 'CENTER' else 0.0))
    y0 = y + _to_baseline(size, bold, ay)
    obs = []
    for (t, sz, dy), wd in zip(parts, widths):
        obs.append(text(t, x0, y0 + dy - _to_baseline(sz, bold, ay), sz, color, bold, 'LEFT', ay, z))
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
    """every registered length, measured in the finished scene (world coordinates of the mesh), against the number of fc8_data.json"""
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
    n, laps = overlaps()
    os.makedirs(WORK, exist_ok=True)
    json.dump(dict(figure=name, lengths=len(rows), largest_difference_nm=round(worst, 5), parts_checked_for_overlap=n, overlaps=laps, rows=rows),
              open(os.path.join(WORK, name + '_scale.json'), 'w'), indent=1)
    print('FC8 SCALE %s: %d lengths measured in the scene, largest difference %.4f nm; %d parts, %d overlaps inside a level' % (name, len(rows), worst, n, len(laps)))
    return worst


def overlaps():
    """parts drawn to scale (the registered objects) that overlap another one of the same level (same group, same height): there must be none"""
    seen, groups = set(), {}
    for m in S['meas']:
        ob = m['ob']
        if ob.name in seen or 'bar' in m['name']:
            continue
        seen.add(ob.name)
        M = ob.matrix_world if ob.parent is None else Matrix.Identity(4)
        v = [M @ q.co for q in ob.data.vertices]
        key = (ob.parent.name if ob.parent else m['name'].split(' ')[0], round(min(q.z for q in v), 3))
        groups.setdefault(key, []).append((m['name'], min(q.x for q in v), max(q.x for q in v), min(q.y for q in v), max(q.y for q in v)))
    out, n = [], 0
    for g in groups.values():
        n += len(g)
        for i, a in enumerate(g):
            for b in g[i + 1:]:
                if a[1] < b[2] - 1e-3 and b[1] < a[2] - 1e-3 and a[3] < b[4] - 1e-3 and b[3] < a[4] - 1e-3:
                    out.append('%s | %s' % (a[0], b[0]))
    return n, out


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
    print('FC8 LAYOUT %s: %d texts, min size %s, %d problems' % (name, len(bx), rep['min_size'], len(problems)))
    for p in problems:
        print('FC8   ', p)
    return problems


EDGE_STEP = 16


def pack(path):
    """write the picture once more, smaller.  Every colour that fills whole blocks of 3 x 3 pixels stays exactly as it is; only the shades of the
    smoothed edges are rounded to steps of EDGE_STEP (a change of at most 8 of 255, less than the noise of the edge pixels at 48 samples).
    8 bit RGB, marked as sRGB, no text chunks, so nothing about the computer or the time is in the file."""
    import struct
    import zlib
    import numpy as np
    im = bpy.data.images.load(path)
    im.colorspace_settings.name = 'Non-Color'
    w, h = im.size
    a = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    a = np.rint(a.reshape(h, w, 4)[::-1, :, :3] * 255.0).astype(np.uint8)
    code = (a[..., 0].astype(np.uint32) << 16) | (a[..., 1].astype(np.uint32) << 8) | a[..., 2]
    mid = code[1:-1, 1:-1]
    even = np.ones(mid.shape, dtype=bool)
    for dy in (0, 1, 2):
        for dx in (0, 1, 2):
            even &= code[dy:dy + mid.shape[0], dx:dx + mid.shape[1]] == mid
    vals, cnt = np.unique(mid[even], return_counts=True)
    flat = np.isin(code, vals[cnt >= 30])[..., None]
    b = np.where(flat, a, np.clip(np.rint(a / float(EDGE_STEP)) * EDGE_STEP, 0, 255).astype(np.uint8))
    x = b.reshape(h, w * 3).astype(np.int16)                               # the five filters of the format; the smallest sum of each line wins
    left = np.zeros_like(x); left[:, 3:] = x[:, :-3]
    up = np.zeros_like(x); up[1:] = x[:-1]
    ul = np.zeros_like(x); ul[1:, 3:] = x[:-1, :-3]
    p = left + up - ul
    pa, pb, pc = abs(p - left), abs(p - up), abs(p - ul)
    paeth = np.where((pa <= pb) & (pa <= pc), left, np.where(pb <= pc, up, ul))
    cand = [(c & 255).astype(np.uint8) for c in (x, x - left, x - up, x - (left + up) // 2, x - paeth)]
    best = np.stack([np.minimum(c.astype(np.int32), 256 - c.astype(np.int32)).sum(1) for c in cand]).argmin(0)
    rows = bytearray()
    for i in range(h):
        rows.append(int(best[i]))
        rows += cand[best[i]][i].tobytes()
    chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'sRGB', b'\x00') + chunk(b'IDAT', zlib.compress(bytes(rows), 9)) + chunk(b'IEND', b''))
    d = np.abs(b.astype(np.int16) - a.astype(np.int16)).max(2)
    print('FC8 PACKED %s: %d bytes; %d colours exact, %.1f %% of the pixels are edges, largest change %d of 255' % (os.path.basename(path), os.path.getsize(path), int((cnt >= 30).sum()), 100.0 * (~flat).mean(), int(d.max())))


def finish(name):
    check_layout(name)
    if S['meas']:
        scale_report(name)
    os.makedirs(WORK, exist_ok=True)
    json.dump(dict(figure=name, marks=MARKS), open(os.path.join(WORK, name + '_marks.json'), 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
    sc = S['scene']
    stamps_off(sc)
    if MODE == 'final':
        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, name + '.png')
    else:
        path = os.path.join(WORK, name + ('_full.png' if MODE == 'full' else '_preview.png'))
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print('FC8 RENDERED', path, sc.render.resolution_x, 'x', sc.render.resolution_y)
    if MODE != 'preview':
        pack(path)
    return path


# ------------------------------------------------------------------ Part VIII: marks and chips
def sign_mark(cx, cy, sign, r=30, z=3.0):
    """white disc with a magenta ring and the sign of the clock voltage (+1 / -1) on a gate half; drawn as bars, not as a text"""
    circle(cx, cy, r, COL['white'], z=z)
    ring(cx, cy, r, LW['line'], COL['clock'], z=z + 0.1)
    q = r * 0.55
    rect(cx - q, cy - 4, 2 * q, 8, COL['clock'], z=z + 0.2)
    if sign > 0:
        rect(cx - 4, cy - q, 8, 2 * q, COL['clock'], z=z + 0.2)


def chip(cx, cy, words, col, w=120, h=60, size=FS['small'], ink=None, r=12, z=1.0, bold=True):
    """a labelled chip: rectangle with a word in it"""
    rect(cx - w / 2, cy - h / 2, w, h, col, z=z, r=r)
    dark = ink or (COL['ink'] if col in (COL['plus'], COL['zero'], COL['white'], COL['pale']) else COL['white'])
    stext(words, cx, cy + 1, size, dark, bold, 'CENTER', 'CENTER', z=z + 5)


def trit_chip(cx, cy, t, w=84, h=60, size=FS['small'], z=1.0):
    """weight +1 (amber), -1 (teal), 0 (grey), always with its word"""
    chip(cx, cy, {1: '+1', -1: '\u22121', 0: '0'}[t], {1: COL['plus'], -1: COL['minus'], 0: COL['zero']}[t], w, h, size, z=z)


def mark3(cx, cy, kind, r=20):
    """the three marks of Part VII: 'yes' filled, 'part' half filled, 'no' open"""
    col = {'yes': COL['good'], 'part': COL['part'], 'no': COL['bad']}[kind]
    ring(cx, cy, r, 6, col, z=1.2)
    if kind == 'yes':
        circle(cx, cy, r, col, z=1.0)
    elif kind == 'part':
        poly([(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(90, 271, 10)], col, 1.0)


def mixer_mark(cx, cy, r=30, col=None, z=3.0, width=None):
    """circle with a cross: a mixer (a tap)"""
    col = col or COL['ink']
    width = width or LW['line']
    circle(cx, cy, r, COL['white'], z=z)
    ring(cx, cy, r, width, col, z=z + 0.1)
    q = r * 0.62
    line([(cx - q, cy - q), (cx + q, cy + q)], width, col, z=z + 0.2, check=False)
    line([(cx - q, cy + q), (cx + q, cy - q)], width, col, z=z + 0.2, check=False)


def slines(ls, x, y, size=FS['small'], bold0=True, lead=57, color=None, ax='LEFT', col0=None):
    """a block of lines with subscripts; y = middle of the first line; the first line may be bold"""
    for k, t in enumerate(ls):
        stext(t, x, y + k * lead, size, (col0 or COL['ink']) if (k == 0 and bold0) else (color or COL['ink']), k == 0 and bold0, ax, 'CENTER')


# ------------------------------------------------------------------ charts (from Part VII's chart modules)
def code_col(code):
    """code 1: first code; 2: second code; 0: one program (the design program)"""
    return {1: COL['code1'], 2: COL['code2'], 0: COL['one'], -1: COL['one']}[code]


def mark(x, y, shape, code, r=15, z=3.2, color=None):
    """marker of a code: code 1 filled, code 2 open; code 0: one program, grey and filled; code -1: one program, grey and open"""
    op = code in (2, -1)
    marker(x, y, shape, color or code_col(code), r=r, z=z + (0.4 if op else 0.0), open_=op)


def shape_pts(cx, cy, shape, r):
    """corners of a marker (as in marker())"""
    if shape == 'circle':
        return [(cx + r * math.cos(2 * math.pi * k / 40), cy + r * math.sin(2 * math.pi * k / 40)) for k in range(40)]
    if shape == 'square':
        q = r * 0.88
        return [(cx - q, cy - q), (cx + q, cy - q), (cx + q, cy + q), (cx - q, cy + q)]
    q = r * 1.2
    if shape == 'triangle':
        return [(cx, cy - q), (cx + q * 0.95, cy + q * 0.62), (cx - q * 0.95, cy + q * 0.62)]
    return [(cx, cy - q), (cx + q, cy), (cx, cy + q), (cx - q, cy)]


def nested(x, y1, y2, shape, r1=10, r2=18, width=4.5, z=3.0):
    """the marks of both codes at the same place of the x axis: the first code a small filled mark, the second a larger outline around it"""
    if y1 is not None:
        poly(shape_pts(x, y1, shape, r1), COL['code1'], z + 0.3, 'mark')
    if y2 is not None:
        line(shape_pts(x, y2, shape, r2), width, COL['code2'], z + 0.1, closed=True, check=False)


def err(x, ya, yb, code, width=3.0, cap=7, z=3.0, color=None):
    """a vertical error bar with short caps"""
    col = color or code_col(code)
    line([(x, ya), (x, yb)], width, col, z, check=False)
    for y in (ya, yb):
        line([(x - cap, y), (x + cap, y)], width, col, z, check=False)


def cross(x, y, r=15, color=COL['ink'], width=6, z=3.6):
    """a cross (x): a thing that does not exist"""
    line([(x - r, y - r), (x + r, y + r)], width, color, z, check=False)
    line([(x - r, y + r), (x + r, y - r)], width, color, z, check=False)


def dots(points, r, color, z=2.4, n=8):
    """a cloud of points: every point a filled disc of radius r; all of them one mesh, so that thousands stay quick"""
    me = bpy.data.meshes.new(_name('dots'))
    verts, faces = [], []
    ring_ = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for (x, y) in points:
        i = len(verts)
        verts += [W(x + dx, y + dy, z) for dx, dy in ring_]
        faces.append(tuple(range(i, i + n))[::-1])
    me.from_pydata(verts, [], faces)
    me.materials.append(emit(color))
    return _link(bpy.data.objects.new(me.name, me))


def ground(x0, y0, x1, y1, color=None, z=0.6):
    """a white ground (above the grid, below curves and texts); lines that it hides are allowed to run under the texts on it"""
    rect(x0, y0, x1 - x0, y1 - y0, color or COL['white'], z=z)
    cover(x0, y0, x1, y1)


def ptext(s, x, y, size=FS['small'], color=COL['ink'], bold=False, ax='LEFT', ay='CENTER', pad=8, gz=0.6):
    """text on a white ground of its own size"""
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
    """a wrapped grey note, y = top of the first line; returns the y below its last line"""
    ls = []
    for part in (s if isinstance(s, (list, tuple)) else [s]):
        ls += wrap(part, width, size, bold)
    for i, l in enumerate(ls):
        text(l, x, y + i * size * lead, size, color or COL['mid'], bold, 'LEFT', 'TOP')
    return y + len(ls) * size * lead


class Chart:
    """A data rectangle: (x0, y0) top-left, w x h; data ranges xr, yr (linear, or logarithmic with xlog / ylog)."""
    count = 0

    def __init__(self, x0, y0, w, h, xr, yr, xlog=False, ylog=False, name=None):
        self.x0, self.y0, self.w, self.h, self.xr, self.yr, self.xlog, self.ylog = x0, y0, w, h, xr, yr, xlog, ylog
        Chart.count += 1
        self.name = name or 'chart%d' % Chart.count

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
              xlabel_dy=None, bottom=True, xtext=True, ytext=True):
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
            if xtext:
                mtext(minus(xfmt % v if isinstance(xfmt, str) else xfmt(v)), self.X(v), y1 + 22, size, COL['ink'], False, 'CENTER', 'TOP')
        for v in yticks:
            line([(self.x0 - 14, self.Y(v)), (self.x0, self.Y(v))], LW['thin'], COL['ink'], z=2.0)
            if ytext:
                mtext(minus(yfmt % v if isinstance(yfmt, str) else yfmt(v)), self.x0 - 24, self.Y(v), size, COL['ink'], False, 'RIGHT', 'CENTER')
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

    def mark(self, series, what, x, y, shape, code, r=15, dx=0.0, z=3.2, color=None, bar=None):
        """a marker at the data point (x, y), moved sideways by dx for reading; bar: chance error (in units of y) drawn as an error bar"""
        px, py = self.X(x) + dx, self.Y(y)
        if bar:
            ya, yb = self.Y(y - bar), self.Y(y + bar)
            if abs(ya - yb) > 2.0 * r + 4:                          # a bar that is hidden by its marker is not drawn
                err(px, ya, yb, code, color=color)
        mark(px, py, shape, code, r=r, z=z, color=color)
        note_mark(series, what, y, px, py, 'y', dict(name=self.name, y0=self.y0, h=self.h, yr=list(self.yr), ylog=self.ylog, x=x, dx=dx))
        return px, py


# ------------------------------------------------------------------ bars, patterns, ranges (figure maker B)
def stripes(x, y, w, h, color, step=16.0, width=5.0, z=1.7, slope=1.0):
    """slanted lines inside a rectangle, clipped to it: a fill that can be told apart in grey (slope +1 or -1)"""
    k = -h
    while k < w:
        # the line x' = k + t, y' = h - t (slope +1), t from 0 to h, cut to 0 <= x' <= w
        t0, t1 = max(0.0, -k), min(h, w - k)
        if t1 - t0 > 1.0:
            p, q = (x + k + t0, y + (h - t0 if slope > 0 else t0)), (x + k + t1, y + (h - t1 if slope > 0 else t1))
            line([p, q], width, color, z, check=False)
        k += step


def pbar(x, y, w, h, color, pattern=None, back=None, z=1.6, edge=None, lw=3.0):
    """a bar piece: plain colour, or a pattern ('/', '\\\\', 'x', '|') of the colour on a pale ground, with a thin edge"""
    if w <= 0.5 or h <= 0.5:
        return
    if pattern is None:
        rect(x, y, w, h, color, z=z)
    else:
        rect(x, y, w, h, back or COL['white'], z=z)
        if pattern in ('/', 'x'):
            stripes(x, y, w, h, color, z=z + 0.1, slope=1.0)
        if pattern in ('\\', 'x'):
            stripes(x, y, w, h, color, z=z + 0.1, slope=-1.0)
        if pattern == '|':
            k = 8.0
            while k < w:
                line([(x + k, y), (x + k, y + h)], 4.0, color, z + 0.1, check=False)
                k += 16.0
    if edge:
        line(rect_pts(x, y, w, h), lw, edge, z + 0.2, closed=True, check=False)


def hrange(xa, xb, y, color, width=10.0, cap=13.0, z=3.0):
    """a horizontal range between two values: a thick bar with end caps"""
    line([(xa, y), (xb, y)], width, color, z, check=False)
    for x in (xa, xb):
        line([(x, y - cap), (x, y + cap)], 5.0, color, z, check=False)


def star(cx, cy, r=20, color=None, z=3.4, open_=False):
    """a five-pointed star"""
    pts = []
    for k in range(10):
        a = math.radians(-90 + 36 * k)
        q = r * (1.25 if k % 2 == 0 else 0.52)
        pts.append((cx + q * math.cos(a), cy + q * math.sin(a)))
    poly(pts, color or COL['ink'], z, 'star')
    if open_:
        poly([(cx + (x - cx) * 0.55, cy + (y - cy) * 0.55) for x, y in pts], COL['white'], z + 0.1, 'star')


def table_rows(x0, x1, y, rows, cols, rh=56, size=FS['small'], head=True, rule=True):
    """a plain table: rows = lists of strings (None: empty), cols = list of (x, align); the first row bold if head; y = middle of the first row.
    Returns the middle of the row after the last one."""
    for i, r in enumerate(rows):
        yy = y + i * rh
        for s_, (cx, ax_) in zip(r, cols):
            if s_:
                stext(s_, cx, yy, size, COL['ink'], head and i == 0, ax_, 'CENTER')
        if head and i == 0 and rule:
            line([(x0, yy + rh * 0.55), (x1, yy + rh * 0.55)], LW['thin'], COL['ink'], z=2.0, check=False)
    return y + len(rows) * rh


def _marks(s_):
    """'0.8 x 10^{-6} of P_{max}' -> [('0.8 x 10', 0), ('-6', 1), (' of P', 0), ('max', -1)]"""
    out, cur, i = [], '', 0
    while i < len(s_):
        if s_[i] in '^_' and i + 1 < len(s_) and s_[i + 1] == '{':
            if cur:
                out.append((cur, 0)); cur = ''
            j = s_.index('}', i)
            out.append((s_[i + 2:j], 1 if s_[i] == '^' else -1)); i = j + 1
        else:
            cur += s_[i]; i += 1
    if cur:
        out.append((cur, 0))
    return out


def mwidth(s_, size=FS['small'], bold=False):
    """width of a text with raised and lowered parts"""
    return sum(advance(t, size if k == 0 else max(TEXT_MIN, round(0.72 * size)), bold) + (3 if k else 0) for t, k in _marks(s_))


def mtext(s_, x, y, size=FS['small'], color=COL['ink'], bold=False, ax='LEFT', ay='CENTER', z=5.0):
    """a text in which '^{..}' is raised and '_{..}' lowered (Arial has no superscript minus, so powers of ten are set in this way); the raised
    parts keep the smallest text size"""
    parts = [(t.replace('-', '\u2212') if k else t, k) for t, k in _marks(s_)]
    if all(k == 0 for t, k in parts):
        return [text(s_, x, y, size, color, bold, ax, ay, z)]
    ss = max(TEXT_MIN, round(0.72 * size))
    wd = [advance(t, size if k == 0 else ss, bold) + (3 if k else 0) for t, k in parts]
    x0 = x - (sum(wd) if ax == 'RIGHT' else (sum(wd) / 2 if ax == 'CENTER' else 0.0))
    y0 = y + _to_baseline(size, bold, ay)
    obs = []
    for (t, k), w in zip(parts, wd):
        sz = size if k == 0 else ss
        obs.append(text(t, x0 + (2 if k else 0), y0 - 0.36 * size * k - _to_baseline(sz, bold, ay), sz, color, bold, 'LEFT', ay, z))
        x0 += w
    return obs


def pow10(k):
    """a power of ten as a text for mtext(); 1, 10, 100 and 1,000 are written out"""
    return {0: '1', 1: '10', 2: '100', 3: '1,000'}.get(k, '10^{%d}' % k)


def sci(v, digits=0):
    """1.4e-05 -> '1 x 10^{-5}' for mtext()"""
    m, e = ('%.*e' % (digits, v)).split('e')
    return ('10^{%d}' % int(e)) if float(m) == 1.0 else ('%s \u00d7 10^{%d}' % (m, int(e)))
