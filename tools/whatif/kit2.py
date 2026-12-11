# What?! kit v2 — detailed toy town, real walking (root motion), money, Patrick the bunny.
# All animation is driven by a frame handler: each shot registers update(t) functions.
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(__file__))
import toy
from toy import mat, box, cylz, sph, blocky

FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
UPD = []          # list of fn(t)

def setup(res=(720, 1280), samples=10, fps=FPS):
    s = toy.reset()
    s.render.resolution_x, s.render.resolution_y = res
    s.cycles.samples = samples; s.cycles.adaptive_threshold = 0.08
    s.cycles.max_bounces = 3; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 1; s.cycles.transparent_max_bounces = 4
    s.cycles.use_denoising = True
    try: s.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    s.render.fps = fps; s.render.use_lock_interface = True
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 92
    s.view_settings.exposure = -0.15
    s.render.use_persistent_data = True
    s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False
    gpu = os.environ.get('GPU')
    if gpu:
        p = bpy.context.preferences.addons['cycles'].preferences
        for dev in ('OPTIX', 'CUDA'):
            try:
                p.compute_device_type = dev; p.get_devices()
                if any(d.type == dev for d in p.devices): break
            except Exception: pass
        for d in p.devices: d.use = d.type != 'CPU'
        s.cycles.device = 'GPU'
    bpy.app.handlers.frame_change_pre.clear()
    bpy.app.handlers.frame_change_pre.append(lambda sc, dg=None: [f(sc.frame_current / fps) for f in UPD])
    return s

# ---------- prototypes (shared meshes) ----------
_P = {}
_hidden = None
def proto(name, build):
    """build() creates objects at origin; they are converted+joined into one shared mesh."""
    global _hidden
    if name in _P: return _P[name]
    before = set(bpy.data.objects)
    build()
    new = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    for o in bpy.data.objects: o.select_set(False)
    for o in new:
        o.parent = None
    for o in new: o.select_set(True)
    bpy.context.view_layer.objects.active = new[0]
    bpy.ops.object.convert(target='MESH')
    if len(new) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    for e in [x for x in bpy.data.objects if x not in before and x.type == 'EMPTY']: bpy.data.objects.remove(e)
    me = o.data; bpy.data.objects.remove(o)
    _P[name] = me; return me

def inst(name, loc, rot_z=0, scale=1.0, rot=None, parent=None):
    o = bpy.data.objects.new(name, _P[name]); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot if rot else (0, 0, math.radians(rot_z))
    o.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    if parent: o.parent = parent
    return o

def empty(loc=(0, 0, 0), rot_z=0, parent=None):
    o = bpy.data.objects.new("e", None); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (0, 0, math.radians(rot_z)); o.parent = parent; return o

# ---------- materials ----------
def mat_tex(name, path, rough=0.6):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); nt.links.new(t.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough; return m

def mat_bricks(name, c1, c2, mortar=(0.8, 0.78, 0.72), scale=6.0, rough=0.85):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new('ShaderNodeTexCoord'); br = nt.nodes.new('ShaderNodeTexBrick')
    br.inputs['Color1'].default_value = (*c1, 1); br.inputs['Color2'].default_value = (*c2, 1)
    br.inputs['Mortar'].default_value = (*mortar, 1); br.inputs['Scale'].default_value = scale
    br.inputs['Mortar Size'].default_value = 0.025; br.offset = 0.5
    nt.links.new(tc.outputs['Object'], br.inputs['Vector']); nt.links.new(br.outputs['Color'], b.inputs['Base Color'])
    b.inputs["Roughness"].default_value = rough; return m

def mat_stripes(name, c1, c2, freq=6.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); mt = nt.nodes.new('ShaderNodeMath')
    mt.operation = 'SINE'; ml = nt.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = freq
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    nt.links.new(tc.outputs['Object'], sp.inputs[0]); nt.links.new(sp.outputs['X'], ml.inputs[0]); nt.links.new(ml.outputs[0], mt.inputs[0])
    gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0
    nt.links.new(mt.outputs[0], gt.inputs[0]); nt.links.new(gt.outputs[0], mix.inputs['Factor'])
    mix.inputs['A'].default_value = (*c1, 1); mix.inputs['B'].default_value = (*c2, 1)
    nt.links.new(mix.outputs['Result'], b.inputs['Base Color']); b.inputs["Roughness"].default_value = 0.7; return m

def mat_noise(name, c1, c2, scale=3.0, rough=0.9):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*c1, 1); r.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(n.outputs['Fac'], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color'])
    b.inputs["Roughness"].default_value = rough; return m

PASTEL = [(1.0, 0.93, 0.8), (1.0, 0.78, 0.78), (0.72, 0.86, 1.0), (1.0, 0.92, 0.55), (0.7, 0.95, 0.82), (0.95, 0.8, 1.0), (1.0, 0.85, 0.65)]
SHUT = [(0.15, 0.45, 0.8), (0.85, 0.25, 0.25), (0.2, 0.6, 0.35), (0.95, 0.6, 0.15), (0.4, 0.3, 0.7)]

# ---------- props ----------
def _window(shut):
    def b():
        box((0, 0, 0), (1.3, 0.12, 1.7), mat("winframe", (1, 1, 1), 0.4), 0.04)
        box((0, -0.04, 0), (1.05, 0.1, 1.45), mat("glass", (0.6, 0.85, 1.0), 0.05, emit=0.25), 0.02)
        box((0, -0.06, 0), (0.08, 0.06, 1.45), mat("winframe", (1, 1, 1), 0.4), 0)
        for sx in (-1, 1): box((sx * 0.98, -0.08, 0), (0.6, 0.08, 1.75), mat("shut%s" % str(shut), shut, 0.6), 0.03)
        box((0, -0.2, -0.95), (1.6, 0.4, 0.14), mat("winframe", (1, 1, 1), 0.4), 0.03)
        box((0, -0.32, -0.75), (1.4, 0.3, 0.3), mat("planter", (0.55, 0.3, 0.15), 0.8), 0.04)
        for i in range(5): sph((-0.55 + i * 0.27, -0.32, -0.55), 0.17, mat("flower%d" % (i % 3), [(1, 0.2, 0.4), (1, 0.85, 0.1), (0.95, 0.4, 0.9)][i % 3], 0.6))
    return b

def palm_proto():
    def b():
        for i in range(7): cylz((i * 0.06, 0, 0.5 + i * 0.95), 0.3 - i * 0.015, 1.0, mat_noise("palmtrunk", (0.55, 0.4, 0.22), (0.7, 0.55, 0.32), 8), 0.05)
        for i in range(9):
            a = i * 6.283 / 9
            box((0.42 + math.cos(a) * 1.6, math.sin(a) * 1.6, 7.0 - 0.2), (3.4, 0.8, 0.08), mat("frond", (0.15, 0.62, 0.22), 0.6), 0.03, rot=(0, math.radians(-20), a))
            box((0.42 + math.cos(a) * 3.0, math.sin(a) * 3.0, 6.4), (1.8, 0.6, 0.08), mat("frond2", (0.1, 0.5, 0.18), 0.6), 0.03, rot=(0, math.radians(-40), a))
        for i in range(3): sph((0.42 + math.cos(i * 2.1) * 0.35, math.sin(i * 2.1) * 0.35, 6.75), 0.25, mat("coco", (0.4, 0.25, 0.1), 0.7))
    proto("palm", b)

def lamp_proto():
    def b():
        cylz((0, 0, 2.6), 0.12, 5.2, mat("iron", (0.08, 0.1, 0.12), 0.4, metal=0.6), 0.02)
        cylz((0, 0, 0.3), 0.3, 0.6, mat("iron", (0.08, 0.1, 0.12), 0.4, metal=0.6), 0.05)
        box((0, 0, 5.4), (0.7, 0.7, 0.9), mat("lampglass", (1, 0.92, 0.7), 0.1, emit=1.5), 0.06)
        box((0, 0, 5.95), (0.95, 0.95, 0.18), mat("iron", (0.08, 0.1, 0.12), 0.4, metal=0.6), 0.05)
    proto("lamp", b)

def bench_proto():
    def b():
        for z, y in ((0.9, 0), (1.5, 0.35)): box((0, y, z), (3.0, 0.5 if z < 1 else 0.12, 0.12 if z < 1 else 0.6), mat("woodb", (0.6, 0.35, 0.15), 0.7), 0.03)
        for sx in (-1.3, 1.3): box((sx, 0.1, 0.45), (0.12, 0.6, 0.9), mat("iron", (0.08, 0.1, 0.12), 0.4, metal=0.6), 0.02)
    proto("bench", b)

def bill_proto():
    def b():
        bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object
        o.scale = (0.8, 0.34, 1); bpy.ops.object.transform_apply(scale=True)
        o.data.materials.append(mat_tex("bill", os.path.join(HERE, "bill.png"), 0.7))
    proto("bill", b)

def building(loc, w=8, floors=3, d=8, wall=None, shut=None, rot_z=0, shop=True, roof="tile", seed=0):
    rnd = random.Random(seed)
    wall = wall or rnd.choice(PASTEL); shut = shut or rnd.choice(SHUT)
    key = "win%s" % str(shut)
    if key not in _P: proto(key, _window(shut))
    r = empty(loc, rot_z); fh = 3.4; h = floors * fh + 0.6
    box((0, 0, h / 2), (w, d, h), mat("wall%s" % str(wall), wall, 0.85), 0.08, parent=r)
    box((0, -d / 2 - 0.15, h - 0.15), (w + 0.5, 0.5, 0.4), mat("trim", (1, 1, 1), 0.5), 0.05, parent=r)
    for f in range(1, floors):
        box((0, -d / 2 - 0.08, f * fh + 0.1), (w + 0.1, 0.25, 0.18), mat("trim", (1, 1, 1), 0.5), 0.03, parent=r)
    nwin = max(1, int(w // 2.6))
    for f in range(1 if shop else 0, floors):
        for i in range(nwin):
            x = -w / 2 + w * (i + 0.5) / nwin
            inst(key, (x, -d / 2 - 0.06, f * fh + 1.9), parent=r)
    if shop:
        box((0, -d / 2 - 0.05, 1.5), (w - 1.0, 0.12, 2.6), mat("shopglass", (0.55, 0.8, 0.95), 0.05, emit=0.35), 0.03, parent=r)
        box((w / 2 - 1.6, -d / 2 - 0.08, 1.3), (1.3, 0.12, 2.5), mat("door", (0.45, 0.25, 0.1), 0.6), 0.04, parent=r)
        aw = mat_stripes("awn%s" % str(shut), shut, (1, 1, 1), 5.0)
        box((0, -d / 2 - 1.0, 3.05), (w - 0.6, 2.0, 0.12), aw, 0.04, rot=(math.radians(-18), 0, 0), parent=r)
    if roof == "tile":
        rh = d * 0.32; hw = w / 2 + 0.3; hd = d / 2 + 0.6
        bm = bmesh.new(); V = [bm.verts.new(v) for v in ((-hw, -hd, h), (hw, -hd, h), (hw, 0, h + rh), (-hw, 0, h + rh), (-hw, hd, h), (hw, hd, h))]
        for f in ((0, 1, 2, 3), (3, 2, 5, 4), (0, 3, 4), (1, 5, 2)): bm.faces.new([V[i] for i in f])
        me = bpy.data.meshes.new("roof"); bm.to_mesh(me); bm.free()
        me.materials.append(mat_bricks("rooftile%d" % (seed % 3), *[((0.8, 0.28, 0.16), (0.7, 0.22, 0.12)), ((0.72, 0.2, 0.14), (0.62, 0.16, 0.1)), ((0.28, 0.33, 0.48), (0.22, 0.27, 0.4))][seed % 3], (0.4, 0.15, 0.1), 3.0, 0.6))
        c = bpy.data.objects.new("roof", me); bpy.context.scene.collection.objects.link(c); c.parent = r
    else:
        box((0, 0, h + 0.4), (w + 0.2, d + 0.2, 0.8), mat("trim", (1, 1, 1), 0.5), 0.05, parent=r)
    return r

def cloud(loc, s=1.0, seed=0):
    rnd = random.Random(seed); m = mat("cloud", (1, 1, 1), 0.9, emit=0.4)
    for i in range(6): sph((loc[0] + rnd.uniform(-3, 3) * s, loc[1] + rnd.uniform(-1, 1) * s, loc[2] + rnd.uniform(-0.5, 1) * s), rnd.uniform(1.5, 2.6) * s, m, scale=(1.3, 1, 0.8))

def hills(y=180, n=7):
    for i in range(n):
        sph((-160 + i * 55, y + (i % 2) * 25, -20), 55 + (i % 3) * 10, mat("hill%d" % (i % 2), [(0.32, 0.7, 0.3), (0.25, 0.6, 0.28)][i % 2], 0.9), scale=(1.2, 0.8, 0.8))

def paving(x0, x1, y0, y1, name="cobble"):
    m = mat_bricks(name, (0.62, 0.6, 0.58), (0.75, 0.72, 0.68), (0.45, 0.43, 0.4), 1.2)
    box(((x0 + x1) / 2, (y0 + y1) / 2, 0.05), (x1 - x0, y1 - y0, 0.1), m, 0)

# ---------- characters ----------
def char(loc=(0, 0, 0), rot_z=0, **kw):
    """toy.blocky + handles for walking. Returns dict."""
    hat = kw.pop('hat', None); glasses = kw.pop('glasses', False); bag = kw.pop('bag', False)
    r = blocky(loc, rot_z, **kw)
    kids = [c for c in r.children if c.type == 'EMPTY']
    hips = sorted([c for c in kids if abs(c.location.z - 2.0) < 0.01], key=lambda c: c.location.x)
    shs = sorted([c for c in kids if c.location.z > 3.5], key=lambda c: c.location.x)
    P = dict(root=r, hips=hips, shs=shs, base=[c.rotation_euler.x for c in hips + shs], z0=loc[2])
    if hat == "cap":
        cylz((0, 0.05, 5.35), 0.68, 0.3, mat("capblue", (0.1, 0.2, 0.55), 0.6), 0.08, parent=r)
        box((0, -0.65, 5.25), (1.0, 0.7, 0.08), mat("capblue", (0.1, 0.2, 0.55), 0.6), 0.03, parent=r)
    if hat == "top":
        cylz((0, 0, 5.4), 0.85, 0.08, mat("hatk", (0.03, 0.03, 0.03), 0.4), 0.02, parent=r)
        cylz((0, 0, 6.0), 0.6, 1.2, mat("hatk", (0.03, 0.03, 0.03), 0.4), 0.03, parent=r)
    if glasses:
        for sx in (-0.26, 0.26):
            bpy.ops.mesh.primitive_torus_add(location=(sx, -0.66, 4.78), major_radius=0.17, minor_radius=0.03, rotation=(math.radians(90), 0, 0))
            g = bpy.context.object; g.data.materials.append(mat("ink", (0.01, 0.01, 0.01), 0.3)); g.parent = r
    if bag:
        box((1.3, 0.1, 2.6), (0.5, 1.2, 1.0), mat("bag", (0.5, 0.32, 0.15), 0.7), 0.08, parent=r)
    return P

def pose(P, legs=0.0, arms=0.0, arm_l=None, arm_r=None, bob=0.0):
    hl, hr = P['hips']; sl, sr = P['shs']; b = P['base']
    hl.rotation_euler.x = b[0] + math.radians(legs); hr.rotation_euler.x = b[1] - math.radians(legs)
    sl.rotation_euler.x = (b[2] - math.radians(arms)) if arm_l is None else math.radians(arm_l)
    sr.rotation_euler.x = (b[3] + math.radians(arms)) if arm_r is None else math.radians(arm_r)

def _polylen(pts):
    return [0] + [sum((Vector(pts[i + 1]) - Vector(pts[i])).length for i in range(k + 1)) for k in range(len(pts) - 1)]

def at_dist(pts, d):
    L = _polylen(pts); d = max(0, min(d, L[-1]))
    for i in range(len(pts) - 1):
        if d <= L[i + 1] or i == len(pts) - 2:
            a, b = Vector(pts[i]), Vector(pts[i + 1]); seg = max(1e-6, L[i + 1] - L[i])
            return a.lerp(b, (d - L[i]) / seg), (b - a).normalized()
    return Vector(pts[-1]), Vector((0, 1, 0))

def walk(P, pts, speed=3.2, t0=0.0, mode="walk", ground=None, arms_up=False, face_end=None):
    """Root-motion walk along polyline pts [(x,y,z)...]. speed units/s. mode walk|run|wade."""
    L = _polylen(pts)[-1]; stride = {"walk": 2.6, "run": 3.6, "wade": 1.8}[mode]
    amp = {"walk": 32, "run": 55, "wade": 20}[mode]
    state = {"yaw": None}
    def f(t):
        d = speed * max(0.0, t - t0); moving = d < L
        p, dirv = at_dist(pts, d + 0.01)
        yaw = math.atan2(dirv.x, -dirv.y)  # character faces -Y at yaw 0
        if not moving and face_end is not None: yaw = math.radians(face_end)
        if state["yaw"] is None: state["yaw"] = yaw
        dy = (yaw - state["yaw"] + math.pi) % (2 * math.pi) - math.pi; state["yaw"] += dy * 0.25
        r = P['root']; r.rotation_euler.z = state["yaw"]
        ph = d / stride * 2 * math.pi
        k = 1.0 if moving else max(0.0, 1 - (t - t0 - L / speed) * 4)
        z = (ground(p) if ground else p.z) + (0.12 if mode == "run" else 0.07) * abs(math.sin(ph)) * k
        r.location = (p.x, p.y, z)
        if mode == "run": r.rotation_euler.x = math.radians(8) * k
        if arms_up: pose(P, legs=amp * math.sin(ph) * k, arm_l=-170 + 12 * math.sin(ph * 2), arm_r=-170 - 12 * math.sin(ph * 2))
        else: pose(P, legs=amp * math.sin(ph) * k, arms=amp * 0.9 * math.sin(ph) * k)
    UPD.append(f); return f

def idle(P, t0=0.0, talk=False, wave=False, sway=1.0):
    r = P['root']; z0 = r.location.z; yaw0 = r.rotation_euler.z
    def f(t):
        r.location.z = z0 + 0.03 * math.sin(t * 2.2) * sway
        r.rotation_euler.z = yaw0 + math.radians(3) * math.sin(t * 0.9) * sway
        if wave: pose(P, arm_r=-160 + 20 * math.sin(t * 9), arm_l=None)
        elif talk: pose(P, arms=0, arm_r=-35 - 20 * abs(math.sin(t * 4)), arm_l=-10 - 10 * abs(math.sin(t * 3.3)))
    UPD.append(f); return f

# ---------- Patrick (giant blocky bunny, our own design) ----------
def bunny(loc, rot_z=0, s=2.2, face="sad"):
    r = empty(loc, rot_z); r.scale = (s, s, s)
    fur = mat("fur", (0.86, 0.86, 0.9), 0.8); pink = mat("pinkb", (1, 0.6, 0.7), 0.6); k = mat("ink", (0.01, 0.01, 0.01), 0.3)
    w = mat("eyewhite", (1, 1, 1), 0.2)
    legs = []
    for sx in (-0.55, 0.55):
        h = empty((sx, 0, 1.6), parent=r); box((0, -0.1, -0.8), (1.0, 1.3, 1.6), fur, 0.15, parent=h); box((0, -0.55, -1.5), (1.0, 0.7, 0.3), pink, 0.1, parent=h); legs.append(h)
    box((0, 0, 2.8), (2.2, 1.6, 2.4), fur, 0.3, parent=r)
    box((0, -0.81, 2.6), (1.4, 0.05, 1.6), mat("belly", (1, 0.92, 0.92), 0.7), 0.1, parent=r)
    arms = []
    for sx in (-1, 1):
        h = empty((sx * 1.3, 0, 3.6), parent=r); box((0, 0, -0.8), (0.8, 0.8, 1.7), fur, 0.15, parent=h); arms.append(h)
    hd = empty((0, 0, 4.0), parent=r)
    cylz((0, 0, 0.9), 1.0, 1.7, fur, 0.35, parent=hd)
    ears = []
    for sx in (-0.45, 0.45):
        e = empty((sx, 0.1, 1.6), parent=hd)
        box((0, 0, 1.2), (0.55, 0.3, 2.4), fur, 0.15, parent=e); box((0, -0.16, 1.2), (0.32, 0.05, 1.9), pink, 0.05, parent=e); ears.append(e)
    fy = -0.98
    for sx in (-0.38, 0.38):
        sph((sx, fy, 1.05), 0.24, w, parent=hd, scale=(1, 0.3, 1.2))
        sph((sx, fy - 0.05, 1.0 if face == "sad" else 1.05), 0.13, k, parent=hd, scale=(1, 0.4, 1.2))
        box((sx, fy - 0.02, 1.42), (0.38, 0.05, 0.07), k, 0.02, rot=(0, math.radians((-18 if sx < 0 else 18) if face == "sad" else (8 if sx < 0 else -8)), 0), parent=hd)
    sph((0, fy - 0.03, 0.72), 0.12, pink, parent=hd, scale=(1.3, 0.6, 0.9))
    for sx in (-0.09, 0.09): box((sx, fy, 0.4), (0.16, 0.06, 0.26), w, 0.03, parent=hd)
    if face == "happy":
        bpy.ops.mesh.primitive_torus_add(location=(0, fy - 0.02, 0.62), major_radius=0.3, minor_radius=0.04, rotation=(math.radians(90), 0, 0))
    else:
        bpy.ops.mesh.primitive_torus_add(location=(0, fy - 0.02, 0.3), major_radius=0.3, minor_radius=0.04, rotation=(math.radians(90), 0, 0))
    t = bpy.context.object
    bm = bmesh.new(); bm.from_mesh(t.data); [bm.verts.remove(v) for v in [v for v in bm.verts if (v.co.y > 0 if face == "happy" else v.co.y < 0)]]; bm.to_mesh(t.data); bm.free()
    t.data.materials.append(k); t.parent = hd
    sph((0, 0.85, 2.2), 0.45, mat("tailw", (1, 1, 1), 0.9), parent=r)
    return dict(root=r, head=hd, ears=ears, arms=arms, legs=legs)

def bunny_anim(B, t0=0.0, mood="sad", talk=False, hop=False):
    r, hd, ears, arms = B['root'], B['head'], B['ears'], B['arms']; z0 = r.location.z
    def f(t):
        tt = t - t0
        droop = 55 if mood == "sad" else 5
        for i, e in enumerate(ears): e.rotation_euler.x = math.radians(droop + 6 * math.sin(tt * 2.5 + i))
        hd.rotation_euler.x = math.radians((10 if mood == "sad" else -4) + 2 * math.sin(tt * 1.7))
        hd.rotation_euler.z = math.radians(5 * math.sin(tt * 0.8))
        if talk: hd.rotation_euler.x += math.radians(5 * abs(math.sin(tt * 7)))
        r.location.z = z0 + (abs(math.sin(tt * 4)) * 0.6 if hop else 0.04 * math.sin(tt * 2))
        for i, a in enumerate(arms): a.rotation_euler.x = math.radians((-10 if mood == "sad" else -40) + 8 * math.sin(tt * 3 + i * 3))
    UPD.append(f); return f

# ---------- money ----------
def falling_money(center, size=(30, 30), top=25, n=120, speed=3.0, seed=1, floor=0.0):
    bill_proto(); rnd = random.Random(seed); bills = []
    for i in range(n):
        o = inst("bill", (0, 0, 0))
        bills.append((o, center[0] + rnd.uniform(-size[0] / 2, size[0] / 2), center[1] + rnd.uniform(-size[1] / 2, size[1] / 2),
                      rnd.random(), rnd.uniform(0.7, 1.3), rnd.uniform(0, 6.28), rnd.uniform(1.5, 3.5)))
    H = top - floor
    def f(t):
        for o, x, y, ph, sp, rz, fr in bills:
            z = top - ((speed * sp * t + ph * H) % H)
            o.location = (x + 0.6 * math.sin(t * fr + rz), y + 0.4 * math.cos(t * fr * 0.8 + rz), z)
            o.rotation_euler = (0.9 * math.sin(t * fr + rz), 0.6 * math.cos(t * fr * 1.3), rz + t * 0.8)
    UPD.append(f); return f

def money_layer(area, height_fn, n=3000, seed=2, name="money"):
    """One mesh of n bill quads lying on a surface height_fn(x,y)."""
    bill_proto(); rnd = random.Random(seed); bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    x0, x1, y0, y1 = area
    for i in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1); z = height_fn(x, y) + rnd.uniform(0, 0.25)
        a = rnd.uniform(0, 6.28); ca, sa = math.cos(a), math.sin(a); tx, ty = rnd.uniform(-0.35, 0.35), rnd.uniform(-0.35, 0.35)
        vs = []
        for (u, v) in ((-0.4, -0.17), (0.4, -0.17), (0.4, 0.17), (-0.4, 0.17)):
            px, py = x + u * ca - v * sa, y + u * sa + v * ca
            vs.append(bm.verts.new((px, py, z + u * tx + v * ty)))
        fc = bm.faces.new(vs)
        for l, (uu, vv) in zip(fc.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = (uu, vv)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(mat_tex("bill", os.path.join(HERE, "bill.png"), 0.7))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def money_solid(area, height_fn, res=60, name="moneybase"):
    """Green ground mesh under a money_layer so piles look solid."""
    x0, x1, y0, y1 = area; bm = bmesh.new(); grid = []
    for j in range(res + 1):
        row = []
        for i in range(res + 1):
            x = x0 + (x1 - x0) * i / res; y = y0 + (y1 - y0) * j / res
            row.append(bm.verts.new((x, y, height_fn(x, y) - 0.05)))
        grid.append(row)
    for j in range(res):
        for i in range(res): bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat_noise("moneygreen", (0.3, 0.55, 0.28), (0.45, 0.7, 0.38), 12, 0.8))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    return o

# ---------- camera ----------
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def cam_rig(lens=28):
    c = toy.camera((0, -10, 5), (0, 0, 3), lens)
    c.data.dof.use_dof = False
    return c

def look(c, loc, target):
    c.location = loc; d = Vector(target) - Vector(loc); c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def cam_path(c, a_loc, b_loc, a_tgt, b_tgt, dur, t0=0.0, shake=0.04):
    def f(t):
        k = ease((t - t0) / max(dur, 0.01))
        L = Vector(a_loc).lerp(Vector(b_loc), k); T = Vector(a_tgt).lerp(Vector(b_tgt), k)
        L += Vector((math.sin(t * 1.3) * shake, math.cos(t * 1.1) * shake, math.sin(t * 0.9) * shake))
        look(c, L, T)
    UPD.append(f); return f

def cam_follow(c, P, back=9.0, up=4.0, side=1.5, look_up=3.5, lag=0.15):
    st = {}
    def f(t):
        r = P['root']; yaw = r.rotation_euler.z
        fwd = Vector((math.sin(yaw), -math.cos(yaw), 0))  # direction the character faces
        want = Vector(r.location) - fwd * back + Vector((math.cos(yaw) * side, math.sin(yaw) * side, up))
        if 'p' not in st: st['p'] = want
        st['p'] = st['p'].lerp(want, lag if t > 0 else 1.0)
        look(c, st['p'], Vector(r.location) + fwd * 3 + Vector((0, 0, look_up)))
    UPD.append(f); return f

def dof(c, dist, fstop=2.8):
    c.data.dof.use_dof = True; c.data.dof.focus_distance = dist; c.data.dof.aperture_fstop = fstop

def render(outdir, dur, fps=FPS, start=0):
    s = bpy.context.scene; s.frame_start = start + 1; s.frame_end = start + max(1, int(round(dur * fps)))
    for f in UPD: f(0.0)
    s.render.filepath = os.path.join(outdir, "f_")
    bpy.ops.render.render(animation=True)
