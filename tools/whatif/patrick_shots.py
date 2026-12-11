# In This Town: PATRICK — shot builders. Each shot(dur) builds its scene and camera; t in seconds.
import math, random
from kit2 import *
from kit2 import _P, _window
from sets import street

S = 0.55  # character scale
ME = dict(skin="brown", top=(0.9, 0.18, 0.15), pants=(0.12, 0.2, 0.45), hair="fade", face="happy", scale=S)
GRAN = dict(skin="light", top=(0.55, 0.3, 0.72), pants=(0.45, 0.45, 0.5), hair="bun", hair_col=(0.82, 0.82, 0.85), face="smile", hood=False, glasses=True, scale=S)
MAIL = dict(skin="tan", top=(0.2, 0.35, 0.78), pants=(0.1, 0.14, 0.32), hair="fade", face="happy", hood=False, hat="cap", bag=True, scale=S)
KEV = dict(skin="light", top=(0.98, 0.78, 0.2), pants=(0.98, 0.78, 0.2), hair="blond", hair_col=(0.95, 0.8, 0.3), face="closed", hood=False, scale=S)
MAYOR = dict(skin="tan", top=(0.1, 0.1, 0.13), pants=(0.1, 0.1, 0.13), hair="fade", face="smile", hood=False, hat="top", scale=S)
CROWD = [(0.9, 0.2, 0.2), (0.2, 0.5, 0.95), (1, 0.8, 0.1), (0.3, 0.8, 0.4), (0.9, 0.4, 0.8), (1, 0.55, 0.1)]

def sky_basic(sun_e=3.6):
    toy.sun((50, -20, 30), sun_e)

def night():
    w = bpy.context.scene.world.node_tree.nodes
    ramp = [n for n in w if n.type == 'VALTORGB'][0]
    ramp.color_ramp.elements[0].color = (0.05, 0.07, 0.2, 1); ramp.color_ramp.elements[1].color = (0.01, 0.01, 0.05, 1)
    w["Background"].inputs[1].default_value = 0.6

def crowd(n, area, seed=5, faces=("happy", "smile"), face_dir=0, sleepy=False):
    rnd = random.Random(seed); out = []
    for i in range(n):
        x, y = rnd.uniform(area[0], area[1]), rnd.uniform(area[2], area[3])
        P = char((x, y, 0.1), rot_z=face_dir + rnd.uniform(-15, 15), skin=rnd.choice(list(toy.SKINS)), top=rnd.choice(CROWD),
                 hair=rnd.choice(["fade", "long", "bun", "blond", "braids"]), face="closed" if sleepy else rnd.choice(faces), hood=rnd.random() < 0.4, scale=S)
        idle(P, sway=0.6); out.append(P)
    return out

# ---------- terrain: town edge + hill with cave ----------
def hill_h(x, y):
    return 26 * math.exp(-((x / 34) ** 2 + ((y - 70) / 30) ** 2))
CAVE = (0, 52)          # cave mouth (x,y) on the hill's front face
def path_pts():
    pts = []
    for i in range(13):
        y = 14 + i * 3.1; x = 4 * math.sin(i * 0.9)
        pts.append((x, y, hill_h(x, y) + 0.12))
    return pts

def hill_set(trail=True, town=True, seed=7):
    toy.ground((0.36, 0.72, 0.3), 600)
    bm = bmesh.new(); R = 70; grid = []
    for j in range(R + 1):
        row = []
        for i in range(R + 1):
            x = -70 + 140 * i / R; y = 0 + 140 * j / R
            row.append(bm.verts.new((x, y, hill_h(x, y) + 0.02)))
        grid.append(row)
    for j in range(R):
        for i in range(R): bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    me = bpy.data.meshes.new("hill"); bm.to_mesh(me); bm.free(); me.materials.append(mat_noise("grassn", (0.3, 0.66, 0.27), (0.4, 0.78, 0.33), 6))
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new("hill", me); bpy.context.scene.collection.objects.link(o)
    # dirt path
    pts = path_pts()
    for a, b in zip(pts[:-1], pts[1:]):
        A, B = Vector(a), Vector(b); m = (A + B) / 2; d = B - A
        box(m, (2.2, d.length + 0.4, 0.15), mat("dirt", (0.62, 0.46, 0.3), 0.9), 0, rot=(math.atan2(d.z, Vector((d.x, d.y, 0)).length) * -1 * -1, 0, math.atan2(-d.x, d.y)))
    # cave mouth: dark arch + rocks
    cz = hill_h(*CAVE)
    cylz((CAVE[0], CAVE[1] + 1.5, cz + 0.5), 3.2, 4.0, mat("cavedark", (0.02, 0.015, 0.01), 0.9), 0.2, rot=(math.radians(90), 0, 0))
    rnd = random.Random(seed)
    for i in range(14):
        a = math.radians(-10 + i * 14.5)
        sph((CAVE[0] + math.cos(a) * 3.9, CAVE[1] - 0.6, cz + 0.4 + math.sin(a) * 3.9), rnd.uniform(0.8, 1.3), mat_noise("rock", (0.45, 0.43, 0.42), (0.6, 0.58, 0.55), 5), scale=(1, 0.8, 0.9))
    palm_proto()
    for i in range(10):
        x = rnd.choice([-1, 1]) * rnd.uniform(9, 30); y = rnd.uniform(15, 80)
        inst("palm", (x, y, hill_h(x, y)), rot_z=rnd.uniform(0, 360), scale=rnd.uniform(0.8, 1.1))
    if trail:
        bill_proto()
        for i, p in enumerate(pts):
            for k in range(3):
                inst("bill", (p[0] + rnd.uniform(-0.6, 0.6), p[1] + rnd.uniform(-0.8, 0.8), p[2] + 0.05), rot=(0, 0, rnd.uniform(0, 6.28)))
    if town:
        for i in range(8):
            building((-40 + i * 11, -14, 0), w=9, floors=rnd.choice([2, 3]), d=8, rot_z=180, seed=300 + i, shop=False)
    hills(200); cloud((-30, 120, 40), 2.2, 1); cloud((35, 110, 45), 2.0, 2)
    sky_basic()

# ---------- interiors ----------
def room(w=12, d=10, h=7, wall=(0.98, 0.9, 0.75), floor=((0.6, 0.38, 0.2), (0.66, 0.43, 0.24)), window=True):
    box((0, 0, -0.05), (w, d, 0.1), mat_bricks("floorw", floor[0], floor[1], (0.4, 0.25, 0.12), 0.9, 0.5), 0)
    mw = mat("rwall%s" % str(wall), wall, 0.9)
    box((0, d / 2, h / 2), (w, 0.3, h), mw, 0); box((-w / 2, 0, h / 2), (0.3, d, h), mw, 0); box((w / 2, 0, h / 2), (0.3, d, h), mw, 0)
    box((0, 0, h), (w, d, 0.2), mat("ceil", (1, 1, 1), 0.9), 0)
    box((0, d / 2 - 0.2, 0.3), (w, 0.1, 0.6), mat("trim", (1, 1, 1), 0.5), 0.02)
    if window:
        box((w / 4, d / 2 - 0.1, h * 0.55), (3.2, 0.2, 2.6), mat("skyglass", (0.5, 0.75, 1.0), 0.05, emit=0.35), 0.04)
    bpy.ops.object.light_add(type='AREA', location=(0, -1, h - 0.4)); L = bpy.context.object; L.data.energy = 450; L.data.size = 6
    bpy.ops.object.light_add(type='POINT', location=(0, -d, h * 0.6)); F = bpy.context.object; F.data.energy = 650; F.data.shadow_soft_size = 3

def house_front(seed=11, porch=True):
    toy.ground((0.36, 0.72, 0.3), 600)
    r = empty((0, 6, 0))
    box((0, 0, 3.6), (12, 9, 7.2), mat("hwall", (1.0, 0.88, 0.7), 0.85), 0.1, parent=r)
    bm = bmesh.new(); hw, hd, hh, rh = 6.6, 5.2, 7.2, 3.4
    V = [bm.verts.new(v) for v in ((-hw, -hd, hh), (hw, -hd, hh), (hw, 0, hh + rh), (-hw, 0, hh + rh), (-hw, hd, hh), (hw, hd, hh))]
    for f in ((0, 1, 2, 3), (3, 2, 5, 4), (0, 3, 4), (1, 5, 2)): bm.faces.new([V[i] for i in f])
    me = bpy.data.meshes.new("hroof"); bm.to_mesh(me); bm.free(); me.materials.append(mat_bricks("rooftile0", (0.8, 0.28, 0.16), (0.7, 0.22, 0.12), (0.4, 0.15, 0.1), 3.0, 0.6))
    ro = bpy.data.objects.new("hroof", me); bpy.context.scene.collection.objects.link(ro); ro.parent = r
    proto("win%s" % str(SHUT[0]), _window(SHUT[0])) if "win%s" % str(SHUT[0]) not in _P else None
    for x in (-3.6, 3.6): inst("win%s" % str(SHUT[0]), (x, -4.56, 4.6), parent=r)
    hinge = empty((-0.8, -4.55, 0.1), parent=r)
    box((0.8, -0.05, 1.45), (1.6, 0.15, 2.9), mat("door", (0.45, 0.25, 0.1), 0.6), 0.04, parent=hinge)
    sph((1.35, -0.2, 1.4), 0.1, mat("gold", (1, 0.8, 0.2), 0.3, metal=1), parent=hinge)
    box((0, -4.6, 1.45), (1.8, 0.1, 3.0), mat("cavedark", (0.02, 0.015, 0.01), 0.9), 0, parent=r)
    if porch:
        box((0, -6.3, 0.25), (8, 3.4, 0.5), mat("woodp", (0.75, 0.55, 0.35), 0.7), 0.03, parent=r)
        box((0, -6.3, 3.4), (8.4, 3.8, 0.2), mat("trim", (1, 1, 1), 0.5), 0.03, parent=r)
        for x in (-3.8, 3.8): box((x, -7.8, 1.9), (0.3, 0.3, 3.4), mat("trim", (1, 1, 1), 0.5), 0.03, parent=r)
    for x in range(-14, 15, 1):
        if abs(x) > 1: box((x, -2.5, 0.6), (0.18, 0.12, 1.2), mat("fence", (1, 1, 1), 0.5), 0.02)
    box((0, -2.5, 0.9), (29, 0.1, 0.15), mat("fence", (1, 1, 1), 0.5), 0); box((0, -2.5, 0.4), (29, 0.1, 0.15), mat("fence", (1, 1, 1), 0.5), 0)
    box((0, -0.4, 0.06), (1.8, 6.0, 0.08), mat_bricks("walk", (0.78, 0.72, 0.64), (0.84, 0.78, 0.7), (0.6, 0.55, 0.5), 2.0), 0)
    rnd = random.Random(seed)
    for i in range(10): sph((rnd.choice([-1, 1]) * rnd.uniform(2, 6), rnd.uniform(-1.5, 0.8), 0.5), 0.6, mat("bush", (0.2, 0.55, 0.2), 0.8), scale=(1.3, 1, 0.9))
    palm_proto(); inst("palm", (-9, 3, 0), scale=1.1); inst("palm", (9, 2, 0), rot_z=40)
    hills(120); cloud((-20, 80, 35), 2, 3); sky_basic()
    return dict(root=r, hinge=hinge, door_world=(0, 6 - 4.55 - 0.1, 0))

def rocking_chair(loc):
    r = empty(loc)
    for x in (-0.8, 0.8): box((x, 0, 0.15), (0.12, 2.0, 0.25), mat("woodb", (0.6, 0.35, 0.15), 0.7), 0.05, parent=r)
    box((0, 0, 0.9), (1.8, 1.4, 0.15), mat("woodb", (0.6, 0.35, 0.15), 0.7), 0.03, parent=r)
    box((0, 0.65, 1.9), (1.8, 0.15, 2.0), mat("woodb", (0.6, 0.35, 0.15), 0.7), 0.03, parent=r)
    return r

def yarn_ball(loc, r=0.35, col=(0.95, 0.3, 0.45)):
    return sph(loc, r, mat("yarn%s" % str(col), col, 0.9))

def factory(loc):
    r = empty(loc)
    box((0, 0, 5), (22, 12, 10), mat_bricks("fbrick", (0.62, 0.22, 0.14), (0.55, 0.18, 0.12), (0.5, 0.4, 0.35), 0.8), 0.1, parent=r)
    for i in range(4):
        bpy.ops.mesh.primitive_cylinder_add(vertices=3, radius=3.2, depth=5.4, location=(-8.25 + i * 5.5, 0, 11.4), rotation=(math.radians(90), 0, math.radians(90)))
        c = bpy.context.object; c.rotation_euler = (0, math.radians(90), 0); c.data.materials.append(mat("froof", (0.6, 0.62, 0.66), 0.5, metal=0.3)); c.parent = r
    cylz((8, 3, 13), 1.3, 9, mat_bricks("fbrick", (0.62, 0.22, 0.14), (0.55, 0.18, 0.12), (0.5, 0.4, 0.35), 0.8), 0.1, parent=r)
    box((0, -6.1, 8.2), (14, 0.3, 2.4), mat("sign", (1, 0.95, 0.85), 0.5), 0.1, parent=r)
    yb_ = yarn_ball((0, -6.8, 12.2), 2.4); yb_.parent = r
    for x in (-7, -2.3, 2.3, 7): box((x, -6.05, 4.5), (3, 0.2, 3.5), mat("glass", (0.6, 0.85, 1.0), 0.05, emit=0.3), 0.04, parent=r)
    box((0, -6.05, 1.6), (4, 0.2, 3.2), mat("door", (0.45, 0.25, 0.1), 0.6), 0.04, parent=r)
    return r

def helicopter(loc, rot_z=0):
    r = empty(loc, rot_z)
    body = mat("heli", (1, 0.82, 0.1), 0.35, metal=0.2)
    sph((0, 0, 0), 2.0, body, parent=r, scale=(1, 1.4, 0.95))
    sph((0, -1.4, 0.3), 1.3, mat("carglass", (0.15, 0.2, 0.3), 0.05), parent=r, scale=(1, 0.8, 0.8))
    box((0, 3.6, 0.4), (0.5, 4.5, 0.5), body, 0.15, parent=r)
    box((0, 5.8, 1.1), (0.15, 0.9, 1.8), body, 0.05, parent=r)
    for x in (-1.2, 1.2): box((x, 0, -2.0), (0.2, 3.6, 0.2), mat("iron", (0.08, 0.1, 0.12), 0.4, metal=0.6), 0.05, parent=r)
    rot = empty((0, 0, 2.1), parent=r)
    for a in (0, 90): box((0, 0, 0), (9, 0.4, 0.06), mat("iron", (0.08, 0.1, 0.12), 0.4, metal=0.6), 0.02, rot=(0, 0, math.radians(a)), parent=rot)
    def f(t): rot.rotation_euler.z = t * 25
    UPD.append(f)
    return r

def school(loc):
    r = empty(loc)
    box((0, 0, 4), (20, 10, 8), mat("schoolw", (0.95, 0.85, 0.55), 0.8), 0.1, parent=r)
    bm = bmesh.new(); hw, hd, hh, rh = 10.6, 5.8, 8, 3.2
    V = [bm.verts.new(v) for v in ((-hw, -hd, hh), (hw, -hd, hh), (hw, 0, hh + rh), (-hw, 0, hh + rh), (-hw, hd, hh), (hw, hd, hh))]
    for f in ((0, 1, 2, 3), (3, 2, 5, 4), (0, 3, 4), (1, 5, 2)): bm.faces.new([V[i] for i in f])
    me = bpy.data.meshes.new("sroof"); bm.to_mesh(me); bm.free(); me.materials.append(mat_bricks("rooftile1", (0.72, 0.2, 0.14), (0.62, 0.16, 0.1), (0.4, 0.15, 0.1), 3.0, 0.6))
    ro = bpy.data.objects.new("sroof", me); bpy.context.scene.collection.objects.link(ro); ro.parent = r
    box((0, -5.2, 9.8), (3, 0.3, 3), mat("clock", (1, 1, 1), 0.4), 0.2, parent=r)
    for x in (-7, -3.5, 3.5, 7): box((x, -5.05, 4.8), (2.4, 0.2, 2.2), mat("glass", (0.6, 0.85, 1.0), 0.05, emit=0.3), 0.04, parent=r)
    return r

def podium(loc):
    r = empty(loc)
    box((0, 0, 0.5), (10, 6, 1.0), mat("stage", (0.8, 0.15, 0.2), 0.6), 0.05, parent=r)
    box((0, -1.5, 2.2), (1.6, 1.0, 2.4), mat("woodb", (0.6, 0.35, 0.15), 0.7), 0.05, parent=r)
    cylz((0, -2.0, 3.6), 0.05, 0.9, mat("iron", (0.08, 0.1, 0.12), 0.4, metal=0.6), 0, parent=r, rot=(math.radians(30), 0, 0))
    for x in (-4.5, 4.5): cylz((x, 2.5, 4), 0.1, 8, mat("iron", (0.08, 0.1, 0.12), 0.4, metal=0.6), 0, parent=r)
    box((0, 2.5, 7.2), (9.5, 0.1, 1.6), mat_stripes("banner", (0.95, 0.2, 0.2), (1, 1, 1), 3.0), 0.02, parent=r)
    return r

def bigclock(loc, t_speed=6.0):
    r = empty(loc); cylz((0, 0, 0), 1.6, 0.3, mat("clock", (1, 1, 1), 0.4), 0.1, parent=r, rot=(math.radians(90), 0, 0))
    hand = empty((0, -0.2, 0), parent=r); box((0, 0, 0.6), (0.12, 0.05, 1.2), mat("ink", (0.01, 0.01, 0.01), 0.3), 0, parent=hand)
    def f(t): hand.rotation_euler.y = t * t_speed
    UPD.append(f); return r

def carrots(loc, n=6, seed=3):
    rnd = random.Random(seed)
    for i in range(n):
        x, y = loc[0] + rnd.uniform(-1, 1), loc[1] + rnd.uniform(-0.6, 0.6)
        bpy.ops.mesh.primitive_cone_add(radius1=0.22, depth=1.2, location=(x, y, loc[2] + 0.22), rotation=(math.radians(90), 0, rnd.uniform(0, 6)))
        o = bpy.context.object; o.data.materials.append(mat("carrot", (1, 0.45, 0.05), 0.6))

def cave_interior(cozy=False):
    room(w=16, d=14, h=9, wall=(0.42, 0.38, 0.36), floor=((0.45, 0.38, 0.3), (0.5, 0.42, 0.33)), window=False)
    rnd = random.Random(4)
    for i in range(22):
        sph((rnd.uniform(-8, 8), 6.5 + rnd.uniform(-0.5, 0.5), rnd.uniform(0, 9)), rnd.uniform(1.2, 2.2), mat_noise("rock", (0.45, 0.43, 0.42), (0.6, 0.58, 0.55), 5))
    for i in range(10):
        for sx in (-1, 1): sph((sx * 8.2, rnd.uniform(-6, 6), rnd.uniform(0, 9)), rnd.uniform(1.2, 2), mat_noise("rock", (0.45, 0.43, 0.42), (0.6, 0.58, 0.55), 5))
    bpy.ops.object.light_add(type='POINT', location=(3, 0, 4)); L = bpy.context.object
    L.data.energy = 1500 if cozy else 500; L.data.color = (1, 0.7, 0.4) if cozy else (0.7, 0.8, 1.0)
    cylz((3, 2, 3.3), 0.3, 0.6, mat("lampglass", (1, 0.75, 0.4), 0.1, emit=6 if cozy else 0.5), 0.05)

# ---------- helpers for shots ----------
def text3d(body, loc, size=1.0, col=(1, 0.15, 0.15), rot=(math.radians(90), 0, 0), extrude=0.08):
    bpy.ops.object.text_add(location=loc, rotation=rot); o = bpy.context.object
    o.data.body = body; o.data.size = size; o.data.extrude = extrude; o.data.align_x = 'CENTER'; o.data.align_y = 'CENTER'
    o.data.materials.append(mat("txt%s" % str(col), col, 0.4)); return o

def stream(pts, n=80, speed=6.0, seed=3, spread=0.8):
    """Bills flowing along a polyline (loops)."""
    bill_proto(); rnd = random.Random(seed); L = sum((Vector(pts[i + 1]) - Vector(pts[i])).length for i in range(len(pts) - 1))
    bills = [(inst("bill", (0, 0, 0)), rnd.random() * L, rnd.uniform(-spread, spread), rnd.uniform(-spread, spread) * 0.5, rnd.uniform(0, 6.28), rnd.uniform(0.8, 1.2)) for i in range(n)]
    def f(t):
        for o, s0, dx, dz, ph, sp in bills:
            p, d = at_dist(pts, (s0 + speed * sp * t) % L)
            o.location = (p.x + dx, p.y, p.z + dz + 0.15 * math.sin(t * 5 + ph))
            o.rotation_euler = (math.sin(t * 4 + ph), math.cos(t * 3 + ph), ph + t * 2)
    UPD.append(f)

def mover(o, a, b, t0, t1, arc=0.0, spin=0.0):
    A, B = Vector(a), Vector(b)
    def f(t):
        k = max(0.0, min(1.0, (t - t0) / max(0.01, t1 - t0)))
        p = A.lerp(B, k); p.z += arc * 4 * k * (1 - k); o.location = p
        if spin: o.rotation_euler.z = spin * k
    UPD.append(f)

def money_box(loc, size):
    o = box(loc, size, mat_tex("bill", os.path.join(HERE, "bill.png"), 0.7), 0.05)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=0.9); bpy.ops.object.mode_set(mode='OBJECT')
    return o

def street_money(depth=0.55, L=60, n=6000):
    money_solid((-10.5, 10.5, -L / 2, L / 2), lambda x, y: depth, 8)
    money_layer((-10.5, 10.5, -L / 2, L / 2), lambda x, y: depth, n)

def mountain_h(x, y, cx=0, cy=30, h=16, r=16):
    d = math.hypot(x - cx, y - cy); return max(0.0, h * (1 - (d / r) ** 1.4)) if d < r else 0.0

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn

@shot
def N01(dur):
    street(crowd=8); P = char((0, -20, 0.1), **ME); falling_money((0, -10), (30, 40), 22, 120, 2.5)
    idle(P, wave=False); pose(P, arm_l=-165, arm_r=-165)
    def f(t): pose(P, arm_l=-160 - 15 * math.sin(t * 12), arm_r=-160 + 15 * math.sin(t * 12))
    UPD.append(f)
    c = cam_rig(20); cam_path(c, (0, -26.5, 0.8), (0, -24.5, 1.0), (0, -20, 3.5), (0, -20, 4.5), dur)

@shot
def N02(dur):
    street(crowd=14); falling_money((0, 0), (24, 80), 26, 260, 2.2, seed=2)
    c = cam_rig(22); cam_path(c, (0, -62, 18), (0, -22, 7), (0, -10, 4), (0, 20, 3), dur, shake=0.02)

@shot
def N03(dur):
    street(crowd=6); falling_money((0, -14), (14, 14), 18, 160, 2.0, seed=3)
    P = char((1.5, -14, 0.1), rot_z=160, **ME)
    def f(t): pose(P, arm_l=-170 + 10 * math.sin(t * 6), arm_r=-170 - 10 * math.sin(t * 6))
    UPD.append(f)
    c = cam_rig(18); cam_path(c, (-2.5, -21, 0.7), (-2.0, -20, 0.8), (1, -12, 6), (1.2, -12, 7.5), dur)

@shot
def N04(dur):
    H = house_front(); ch = rocking_chair((2.0, -0.3, 0.5))
    G = char((2.0, -0.1, 0.3), rot_z=0, **GRAN)
    pose(G, legs=-80); 
    for h in G['hips']: h.rotation_euler.x = math.radians(-80)
    yb = yarn_ball((1.2, -1.2, 1.6), 0.3)
    for sx in (-0.3, 0.3): cylz((2.0 + sx, -1.0, 2.25), 0.03, 1.0, mat("needle", (0.8, 0.8, 0.85), 0.3, metal=1), 0, rot=(math.radians(60), math.radians(sx * 60), 0))
    def f(t):
        a = math.radians(6 * math.sin(t * 2.4)); ch.rotation_euler.x = a; G['root'].rotation_euler.x = a
        G['root'].location.y = -0.1 + 0.15 * math.sin(t * 2.4)
        pose(G, arm_l=-60 + 12 * math.sin(t * 10), arm_r=-60 - 12 * math.sin(t * 10))
        for h in G['hips']: h.rotation_euler.x = math.radians(-80)
    UPD.append(f); falling_money((2, -1), (5, 4), 9, 14, 1.2, seed=4, floor=0.5)
    c = cam_rig(28); cam_path(c, (-0.5, -8.5, 1.8), (0.4, -7.0, 1.75), (2, -0.3, 1.8), (2, -0.3, 1.9), dur)

@shot
def N05(dur):
    toy.ground((0.36, 0.72, 0.3), 600); factory((0, 12, 0)); sky_basic(); hills(150); cloud((-20, 90, 35), 2, 4)
    box((0, -2, 0.05), (40, 20, 0.1), mat_bricks("walk", (0.78, 0.72, 0.64), (0.84, 0.78, 0.7), (0.6, 0.55, 0.5), 2.0), 0)
    G = char((0, -7, 0.1), rot_z=0, **GRAN)
    def f(t): pose(G, arm_l=-150, arm_r=-30 - 10 * math.sin(t * 3))
    UPD.append(f); falling_money((0, 0), (30, 24), 24, 160, 2.2, seed=5)
    c = cam_rig(22); cam_path(c, (1.5, -13, 1.6), (0, -19, 6.5), (0, -6, 2.4), (0, 8, 8), dur)

@shot
def N06(dur):
    H = house_front(porch=False); M = char((-2.5, -9.5, 0.1), **MAIL)
    walk(M, [(-2.5, -9.5, 0.1), (0, -7.2, 0.1), (0, -3.3, 0.1)], speed=2.9, face_end=0)
    hinge = H['hinge']
    def f(t): hinge.rotation_euler.z = math.radians(-100) * ease((t - (dur - 0.8)) / 0.6)
    UPD.append(f)
    c = cam_rig(26); cam_path(c, (-5.5, -15.5, 3.0), (-3.5, -12.5, 2.6), (-1.5, -8, 1.6), (0, -3, 1.9), dur)

@shot
def N07(dur):
    street(crowd=10); hl = helicopter((0, -20, 16), rot_z=0)
    M = char((0, -1.4, -1.6), **MAIL); M['root'].parent = hl; M['root'].location = (0.3, -0.6, -1.6)
    mover(hl, (0, -30, 16), (0, 10, 17), 0, dur)
    def f(t): hl.rotation_euler.x = math.radians(-8)
    UPD.append(f)
    falling_money((0, -10), (10, 40), 15, 80, 2.0, seed=7)
    c = cam_rig(26); 
    def g(t): look(c, Vector(hl.location) + Vector((14, -10, 2)), Vector(hl.location) + Vector((0, 2, -2)))
    UPD.append(g)

def bedroom(kevin_z=1.75, lying=True):
    room(w=12, d=10, h=7, wall=(0.75, 0.85, 1.0))
    box((-2, 1.5, 0.6), (4.2, 6.5, 1.2), mat("bedframe", (0.55, 0.32, 0.18), 0.6), 0.1)
    box((-2, 1.6, 1.3), (4.0, 6.2, 0.4), mat("sheet", (1, 1, 1), 0.8), 0.15)
    box((-2, 4.2, 1.7), (3.0, 1.2, 0.5), mat("pillow", (0.95, 0.95, 1), 0.8), 0.25)
    box((-2, 0.6, 1.62), (4.1, 4.0, 0.25), mat("duvet", (0.35, 0.55, 0.95), 0.8), 0.12)
    box((3.5, 4.0, 1.2), (2, 1.4, 2.4), mat("woodb", (0.6, 0.35, 0.15), 0.7), 0.05)
    K = char((-2, 1.3 if lying else 4.0, kevin_z), **KEV)
    if lying: K['root'].rotation_euler = (math.radians(-90), 0, 0)
    return K

@shot
def N08(dur):
    K = bedroom(kevin_z=2.0); falling_money((-2, 1.5), (6, 6), 6.5, 30, 0.8, seed=8, floor=1.6)
    def f(t): K['root'].location.z = 2.0 + 0.04 * math.sin(t * 2)
    UPD.append(f)
    c = cam_rig(26); cam_path(c, (3.5, -6.5, 5.2), (2.5, -4.5, 4.4), (-2, 2.5, 1.6), (-2, 3, 1.7), dur)

@shot
def N09(dur):
    K = bedroom(kevin_z=0.5, lying=False); K['root'].rotation_euler.z = 0
    money_solid((-6, 6, -5, 5), lambda x, y: 3.2 + 0.4 * math.sin(x * 0.7) * math.cos(y * 0.6), 30); money_layer((-6, 6, -5, 5), lambda x, y: 3.2 + 0.4 * math.sin(x * 0.7) * math.cos(y * 0.6), 3500)
    K['root'].location = (-1, 1, 0.0)
    def f(t):
        k = ease((t - 0.4) / 0.6); K['root'].location.z = -0.5 + 2.6 * k
        pose(K, arm_l=-170 * k, arm_r=-170 * k)
    UPD.append(f)
    c = cam_rig(26); cam_path(c, (2.5, -5, 5.0), (1.8, -3.8, 4.8), (-1, 1, 3.6), (-1, 1, 4.3), dur)

def plaza(sleepy=False, mayor_talk=True):
    toy.ground((0.36, 0.72, 0.3), 600)
    box((0, 0, 0.05), (60, 50, 0.1), mat_bricks("cobble", (0.62, 0.5, 0.42), (0.7, 0.58, 0.48), (0.42, 0.36, 0.32), 1.4, 0.9), 0)
    podium((0, 10, 0)); M = char((0, 8.6, 1.0), rot_z=0, **MAYOR); idle(M, talk=mayor_talk)
    for i in range(6): building((-27 + i * 10.5, 26, 0), w=10, floors=3, d=8, rot_z=180, seed=500 + i)
    palm_proto(); lamp_proto()
    for x in (-12, 12): inst("palm", (x, 12, 0)); inst("lamp", (x, 4, 0))
    hills(140); cloud((-25, 90, 40), 2, 5); sky_basic()
    return M

@shot
def N10(dur):
    M = plaza(); crowd(16, (-8, 8, -6, 2), seed=10, sleepy=True, face_dir=180)
    bigclock((7, 12.6, 6.5), 9.0)
    c = cam_rig(26); cam_path(c, (-7, -13, 5.5), (-2.5, -9, 5.2), (0, 6, 2.6), (0, 9, 3.8), dur)

@shot
def N11(dur):
    street(crowd=8); P = char((0, -20, 0.1), **ME); falling_money((0, -18), (14, 10), 14, 60, 1.6, seed=11)
    def f(t): pose(P, arm_r=-70 - 8 * math.sin(t * 6), arm_l=-20)
    UPD.append(f); idle(P, sway=1.0)
    c = cam_rig(30); cam_path(c, (0.8, -27, 2.6), (0.5, -25, 2.5), (0, -20, 2.2), (0, -20, 2.3), dur)

def bathroom():
    room(w=10, d=8, h=7, wall=(0.85, 0.95, 0.95), floor=((0.9, 0.9, 0.92), (0.8, 0.85, 0.9)), window=False)

@shot
def N12(dur):
    bathroom()
    box((-1, 2, 0.2), (3.6, 3.6, 0.4), mat("tray", (1, 1, 1), 0.3), 0.05)
    box((-1, 0.2, 1.4), (3.6, 0.06, 2.2), mat_stripes("curtain", (0.3, 0.75, 0.95), (1, 1, 1), 4.0), 0.02)
    cylz((-1, 2.8, 3.9), 0.35, 0.2, mat("iron", (0.7, 0.7, 0.75), 0.3, metal=1), 0.05, rot=(math.radians(-30), 0, 0))
    P = char((-1, 2, 0.4), **ME); idle(P)
    falling_money((-1, 2), (2.2, 2.2), 3.8, 30, 3.0, seed=12, floor=0.4)
    c = cam_rig(28); cam_path(c, (1.0, -5.5, 2.8), (0.6, -4.6, 2.8), (-1, 2, 2.4), (-1, 2, 2.5), dur)

@shot
def N13(dur):
    room(w=14, d=10, h=7, wall=(1, 0.88, 0.7))
    box((0, 1, 1.4), (6, 3, 0.2), mat("table", (0.55, 0.32, 0.18), 0.6), 0.05)
    for x in (-2.5, 2.5): box((x, 1, 0.7), (0.3, 2.6, 1.4), mat("table", (0.55, 0.32, 0.18), 0.6), 0.02)
    P = char((0, 3.3, 0.0), rot_z=180, **ME); idle(P, talk=True)
    for x, col in ((-2.4, (0.9, 0.5, 0.2)), (2.4, (0.3, 0.7, 0.5))):
        Q = char((x, 3.0, 0.0), rot_z=180, skin="brown", top=col, hair="long" if x < 0 else "fade", face="shock", hood=False, scale=S); idle(Q)
    for x in (-2, 0, 2): cylz((x, 1, 1.55), 0.6, 0.08, mat("plate", (1, 1, 1), 0.3), 0.02)
    money_layer((-2.8, 2.8, 0.0, 2.2), lambda x, y: 1.62, 160)
    falling_money((0, 1.5), (6, 3), 6.5, 40, 2.2, seed=13, floor=1.6)
    c = cam_rig(26); cam_path(c, (0, -8, 3.4), (0, -7, 3.3), (0, 2.5, 2.3), (0, 2.8, 2.4), dur)

@shot
def N14(dur):
    room(w=10, d=8, h=7, wall=(0.95, 0.9, 0.8))
    box((0, 3.8, 1.6), (2.0, 0.2, 3.2), mat("door", (0.45, 0.25, 0.1), 0.6), 0.04)
    text3d("WC", (0, 3.6, 3.6), 0.5, (1, 1, 1))
    pile = money_layer((-1.0, 1.0, -0.6, 0.6), lambda x, y: 0.05 + 0.25 * max(0, 1 - math.hypot(x, y)), 500)
    pile.location = (0, 3.0, 0)
    def f(t): k = 0.3 + 3.5 * ease(t / dur); pile.scale = (k, k, 1); pile.location.y = 3.6 - 0.6 * k
    UPD.append(f)
    falling_money((0, 2.5), (1.6, 0.5), 0.1, 1, 0.1, seed=14)
    c = cam_rig(24); cam_path(c, (0, -4.5, 2.4), (0, -3.6, 2.2), (0, 3, 1.4), (0, 3, 1.3), dur)

@shot
def N15(dur):
    street(crowd=0); street_money(0.55)
    P = char((0.5, -14, 0.1), rot_z=0, **ME)
    walk(P, [(0.5, -14, 0.1), (0.5, -24, 0.1)], speed=2.2, mode="wade")
    for i, (x, y) in enumerate(((-4, -10), (4.5, -8), (-6.5, -16), (6, -18))):
        Q = char((x, y, 0.1), skin=random.choice(list(toy.SKINS)), top=CROWD[i], hair="long" if i % 2 else "fade", face="shock", scale=S)
        walk(Q, [(x, y, 0.1), (x + (1 if i % 2 else -1) * 1.5, y - 8, 0.1)], speed=1.4, mode="wade")
    falling_money((0, -18), (20, 20), 18, 80, 2.0, seed=15)
    c = cam_rig(22)
    def g(t): r = P['root'].location; look(c, (r.x + 1.2, r.y - 6.5, 2.4), (r.x, r.y, 1.2))
    UPD.append(g)

def money_mountain(seed=16):
    toy.ground((0.36, 0.72, 0.3), 600); sky_basic(); hills(160); cloud((-20, 100, 40), 2.2, 6); cloud((30, 110, 45), 2, 7)
    for i in range(6):
        building((-40 + i * 16 if i < 3 else 8 + (i - 3) * 16, 52, 0), w=10, floors=3, d=8, rot_z=180, seed=600 + i)
    money_solid((-18, 18, 12, 48), lambda x, y: mountain_h(x, y), 50); money_layer((-18, 18, 12, 48), lambda x, y: mountain_h(x, y), 7000)
    sc = school((0, 30, mountain_h(0, 30) - 4.6)); sc.scale = (0.6, 0.6, 0.6)
    return sc

@shot
def N16(dur):
    money_mountain(); falling_money((0, 30), (40, 30), 34, 120, 2.0, seed=16)
    c = cam_rig(30); cam_path(c, (6, 14, 14), (8, 10, 13), (0, 30, 14), (0, 30, 13), dur)

@shot
def N17(dur):
    money_mountain()
    for i in range(5):
        Q = char((-6 + i * 3, 14 + i % 2, mountain_h(-6 + i * 3, 14 + i % 2) + 0.1), rot_z=180, skin=random.choice(list(toy.SKINS)), top=CROWD[i], face="shock", scale=S); idle(Q)
    falling_money((0, 30), (40, 30), 34, 120, 2.0, seed=17)
    c = cam_rig(24); cam_path(c, (4, 4, 6), (8, -14, 14), (0, 28, 10), (0, 30, 9), dur)

@shot
def N18(dur):
    hill_set(trail=False); money_layer((-14, 14, -9, 12), lambda x, y: 0.15 + hill_h(x, y), 2500)
    P = char((0, -3, 0.3), rot_z=0, **ME)
    def f(t): P['root'].rotation_euler.z = math.radians(180 * ease((t - 0.6) / 0.8))
    UPD.append(f)
    c = cam_rig(22); cam_path(c, (1.2, -8.8, 2.4), (1.0, -8.2, 2.6), (0, -3, 2.0), (0, 10, 6.0), dur)

@shot
def N19(dur):
    hill_set(trail=False, town=False); cz = hill_h(*CAVE)
    B = bunny((CAVE[0], CAVE[1] - 2.0, hill_h(0, CAVE[1] - 2.0) - 0.2), s=0.6, face="sad"); bunny_anim(B, mood="sad")
    c = cam_rig(45); cam_path(c, (0.5, 28, hill_h(0, 28) + 3), (0.3, 33, hill_h(0, 33) + 3), (0, 50, cz + 2.0), (0, 50, cz + 2.2), dur)

@shot
def N20(dur):
    hill_set(trail=False); cz = hill_h(*CAVE)
    pts = [(0, CAVE[1] - 1, cz + 2), (0, 44, cz + 10), (0, 30, 30), (0, 14, 32), (0, -2, 24), (0, -14, 10)]
    stream(pts, n=160, speed=7, seed=20, spread=1.6)
    c = cam_rig(22); cam_path(c, (24, -6, 10), (22, -2, 14), (0, 26, 18), (0, 30, 20), dur)

@shot
def N21(dur):
    hill_set(trail=True); pts = path_pts()
    P = char(pts[0], **ME); walk(P, pts, speed=3.0, ground=lambda p: hill_h(p.x, p.y) + 0.1)
    c = cam_rig(24); cam_follow(c, P, back=7.5, up=3.5, side=0.6, look_up=2.5, lag=0.12)

@shot
def N22(dur):
    cave_interior(); B = bunny((0, 3.5, 0), s=0.8, face="sad"); bunny_anim(B, mood="sad")
    B['root'].rotation_euler.z = math.radians(0)
    P = char((1.6, -4.5, 0), rot_z=180, **ME); idle(P)
    c = cam_rig(24); cam_path(c, (2.5, -9.5, 2.8), (2.0, -7.5, 3.0), (0, 3.5, 3.2), (0, 3.5, 3.6), dur)

@shot
def N23(dur):
    cave_interior(); B = bunny((0, 3.5, 0), s=0.8, face="sad"); bunny_anim(B, mood="sad")
    stream([(0.4, 2.5, 2.4), (0.6, 2.0, 5.0), (0.2, 1.0, 9.5)], n=40, speed=4.0, seed=23, spread=0.5)
    c = cam_rig(30); cam_path(c, (1.5, -4.5, 3.0), (1.0, -3.5, 3.4), (0, 3, 3.8), (0, 3, 4.2), dur)

@shot
def N24(dur):
    hill_set(trail=False); cz = hill_h(*CAVE)
    base = Vector((0, CAVE[1] - 6, hill_h(0, CAVE[1] - 6)))
    box(base + Vector((0, 0, 1.0)), (6, 2, 0.2), mat("table", (0.55, 0.32, 0.18), 0.6), 0.05)
    for x in (-2.7, 2.7): box(base + Vector((x, 0, 0.5)), (0.25, 1.8, 1.0), mat("table", (0.55, 0.32, 0.18), 0.6), 0.02)
    carrots(base + Vector((-2, 0, 1.1)), 5)
    box(base + Vector((0, 0, 1.35)), (1.6, 1.2, 0.5), mat_stripes("blanket", (0.95, 0.4, 0.5), (1, 0.85, 0.9), 8), 0.15)
    sph(base + Vector((2, 0, 1.6)), 0.6, mat_noise("rock", (0.45, 0.43, 0.42), (0.6, 0.58, 0.55), 5), scale=(1.2, 1, 0.8))
    for i, x in enumerate((-2, 0, 2)):
        o = text3d("SOLD", base + Vector((x, -1.1, 2.5)), 0.5, (1, 0.1, 0.1))
        def f(t, o=o, i=i): o.scale = (1,) * 3 if t > 0.5 + i * (dur - 0.8) / 3 else (0.001,) * 3
        UPD.append(f)
    B = bunny(base + Vector((0, 2.5, 0)), s=0.6, face="sad"); bunny_anim(B, mood="sad")
    c = cam_rig(28); cam_path(c, base + Vector((-3, -10.5, 3.4)), base + Vector((3, -10, 3.4)), base + Vector((-1.5, 0, 1.8)), base + Vector((1.5, 0, 2.0)), dur)

@shot
def N25(dur):
    cave_interior(); B = bunny((0, 3.5, 0), s=0.8, face="sad"); bunny_anim(B, mood="sad")
    P = char((0.9, -2.5, 0), rot_z=180, **ME); idle(P)
    bill_proto(); b = inst("bill", (0.9, -2.5, 9))
    mover(b, (0.9, -2.5, 9), (0.9, -2.5, 3.15), dur - 1.3, dur - 0.4)
    c = cam_rig(28); cam_path(c, (2.2, -7.5, 3.4), (2.0, -6.8, 3.3), (0, 2, 4.2), (0.4, 0, 3.4), dur)

@shot
def N26(dur):
    hill_set(trail=False); cz = hill_h(*CAVE)
    yb = CAVE[1] - 4; zb = hill_h(0, yb)
    B = bunny((-1.8, yb, zb - 0.5), rot_z=0, s=0.6, face="sad"); bunny_anim(B, mood="sad")
    P = char((1.6, yb - 0.5, hill_h(1.6, yb - 0.5) + 0.1), rot_z=0, **dict(ME, face="sad")); idle(P, sway=0.5)
    c = cam_rig(26); cam_path(c, (0.5, yb - 8, zb + 1.8), (0.3, yb - 10.5, zb + 2.2), (0, yb, zb + 2.6), (0, yb, zb + 2.8), dur)

@shot
def N27(dur):
    hill_set(trail=True); pts = list(reversed(path_pts()))[4:]
    P = char(pts[0], **ME); walk(P, pts, speed=6.5, mode="run", ground=lambda p: hill_h(p.x, p.y) + 0.1)
    c = cam_rig(22)
    def g(t):
        r = P['root']; yaw = r.rotation_euler.z; fwd = Vector((math.sin(yaw), -math.cos(yaw), 0))
        look(c, Vector(r.location) + fwd * 6 + Vector((0, 0, 1.8)), Vector(r.location) + Vector((0, 0, 1.5)))
    UPD.append(g)

@shot
def N28(dur):
    street(crowd=0); street_money(0.5)
    P = char((0, -16, 0.4), **ME)
    def f(t): pose(P, arm_l=-150 - 25 * math.sin(t * 10), arm_r=-150 + 25 * math.sin(t * 10)); P['root'].location.z = 0.4 + 0.15 * abs(math.sin(t * 6))
    UPD.append(f)
    crowd(10, (-8, 8, -10, -2), seed=28, faces=("happy", "smile"), face_dir=0)
    c = cam_rig(22); cam_path(c, (0, -24, 1.6), (0, -21.5, 1.8), (0, -16, 2.2), (0, -16, 2.4), dur)

@shot
def N29(dur):
    M = plaza(); crowd(14, (-8, 8, -6, 2), seed=29, faces=("happy", "smile"), face_dir=180)
    P = char((0, -8.5, 0.1), rot_z=180, **ME)
    def f(t): pose(P, arm_l=-150 - 25 * math.sin(t * 10), arm_r=-150 + 25 * math.sin(t * 10))
    UPD.append(f)
    c = cam_rig(26); cam_path(c, (3, 17, 6), (2, 15.5, 5.5), (0, 3, 2), (0, -4, 1.8), dur)

@shot
def N30(dur):
    hill_set(trail=False); P = char((0, 8, hill_h(0, 8) + 0.1), rot_z=180, **ME)
    P_face = None
    bill_proto(); b = inst("bill", (0, 0, 0)); b.parent = P['shs'][1]; b.location = (0, -0.3, -2.0); b.rotation_euler = (math.radians(90), 0, 0); b.scale = (1 / S,) * 3
    def f(t): pose(P, arm_r=-60, arm_l=-10)
    UPD.append(f)
    c = cam_rig(32); cam_path(c, (0.3, 13.5, 3.2), (0.2, 12, 3.0), (0, 8, 2.6), (0, 8, 2.6), dur)

@shot
def N31(dur):
    hill_set(trail=False); P = char((0, 8, hill_h(0, 8) + 0.1), rot_z=0, **ME)
    bill_proto(); b = inst("bill", (0, 8, 2.5)); b.scale = (1.6,) * 3
    th = 0.9
    def f(t):
        k = ease(t / th); pose(P, arm_r=30 - 200 * k, arm_l=-10)
    UPD.append(f)
    cz = hill_h(*CAVE)
    mover(b, (0.6, 7.6, 3.5), (0, CAVE[1] - 1, cz + 1.5), th * 0.8, dur, arc=10, spin=20)
    c = cam_rig(24); cam_path(c, (1.5, 1.5, 2.6), (1.2, 3.0, 3.0), (0, 14, 3.5), (0, 40, 12), dur)

@shot
def N32(dur):
    toy.ground((0.36, 0.72, 0.3), 600); sky_basic(); hills(150); cloud((-20, 90, 35), 2, 4)
    f0 = factory((0, 12, 0)); G = char((0, 0, 0.1), rot_z=0, **GRAN)
    def f(t):
        k = ease((t - 0.3) / 1.2); f0.location = (0, 12 + 60 * k, 0 + 40 * k * (1.2 - k)); f0.rotation_euler.x = -k * 1.5
        pose(G, arm_l=-170, arm_r=-170)
    UPD.append(f)
    c = cam_rig(22); cam_path(c, (3, -8, 1.5), (2, -10, 3), (0, 2, 4), (0, 20, 14), dur)

@shot
def N33(dur):
    street(crowd=6); M = char((0, -14, 0.1), **MAIL); hl = helicopter((0, -13.5, 3.5), rot_z=0)
    def f(t):
        k = ease((t - 0.2) / 1.3); hl.location = (0, -13.5 + 70 * k, 3.5 + 25 * k); hl.rotation_euler.x = -k * 2
        pose(M, arm_l=-170 + 40 * k, arm_r=-170 + 40 * k)
    UPD.append(f)
    c = cam_rig(22); cam_path(c, (3, -22, 1.6), (2, -22.5, 2.2), (0, -14, 3.5), (0, -6, 8), dur)

@shot
def N34(dur):
    street(crowd=6); K = char((0, -14, 0.1), **KEV); K['root'].scale = (S,) * 3
    mb = money_box((0, -14, 4.2), (4.5, 4.5, 3.0))
    def f(t):
        k = ease((t - 0.3) / 1.2); mb.location = (0, -14 + 60 * k, 4.2 + 25 * k * (1.3 - k)); mb.rotation_euler.x = -k * 3
        pose(K, arm_l=-170 + 30 * k, arm_r=-170 + 30 * k)
    UPD.append(f)
    c = cam_rig(22); cam_path(c, (3, -22, 1.6), (2, -22.5, 2.2), (0, -14, 3.5), (0, -6, 8), dur)

@shot
def N35(dur):
    hill_set(trail=False); pts = [(p[0], p[1], p[2] + 0.1) for p in path_pts()] + [(0, CAVE[1] + 1, hill_h(*CAVE) + 0.5)]
    stream(pts, n=260, speed=6.0, seed=35, spread=1.1)
    stream([(x + 2, y, z) for x, y, z in pts], n=120, speed=5.0, seed=36, spread=1.0)
    c = cam_rig(24); cam_path(c, (14, 6, 8), (10, 22, 22), (0, 16, 3), (0, 48, 20), dur)

@shot
def N36(dur):
    night(); cave_interior(cozy=True); B = bunny((0, 3.5, 0), s=0.8, face="happy"); bunny_anim(B, mood="happy")
    mb = money_box((0, 3.3, 2.4), (2.4, 1.7, 1.8))
    carrots((-4, 2.5, 0), 10, 5); carrots((4, 3, 0), 8, 6)
    cr = cylz((1.6, 1.2, 3.0), 0.18, 1.2, mat("carrot", (1, 0.45, 0.05), 0.6), 0.05, rot=(math.radians(70), 0, 0))
    c = cam_rig(26); cam_path(c, (-2, -8, 3), (-1, -6.5, 3.4), (0, 3, 3.5), (0, 3, 3.8), dur)

@shot
def N37(dur):
    M = plaza(mayor_talk=False)
    board = box((0, 6, 6.5), (8, 0.3, 3.2), mat("sign", (1, 0.95, 0.85), 0.5), 0.1)
    text3d("NEW RULE", (0, 5.7, 6.5), 1.2, (0.9, 0.1, 0.1))
    def f(t): pose(M, arm_r=-120, arm_l=-10)
    UPD.append(f)
    crowd(10, (-8, 8, -6, 0), seed=37, face_dir=180)
    c = cam_rig(26); cam_path(c, (0, -10, 3), (0, -7.5, 4.2), (0, 6, 5), (0, 6, 6), dur)

@shot
def N38(dur):
    hill_set(trail=False); B = bunny((0, 14, hill_h(0, 14) - 0.2), rot_z=0, s=0.6, face="happy"); bunny_anim(B, mood="happy")
    rnd = random.Random(38); bill_proto()
    for i in range(6):
        x = -6 + i * 2.4; y = 4 - (i % 2) * 2
        Q = char((x, y, 0.1), rot_z=180, skin=rnd.choice(list(toy.SKINS)), top=CROWD[i], hair=rnd.choice(["fade", "long", "bun"]), face="smile", scale=S)
        walk(Q, [(x, y, 0.1), (x * 0.4, 10.5, 0.1)], speed=2.0, ground=lambda p: hill_h(p.x, p.y) + 0.1, face_end=180)
        b = inst("bill", (0, 0, 0)); mover(b, (x * 0.4, 10.5, 3), (0, 13, 4.5), 1.6 + i * 0.25, 2.6 + i * 0.25, arc=1.5)
    c = cam_rig(24); cam_path(c, (5, 1, 4), (3, 4, 4.4), (0, 10, 3.0), (0, 12, 3.6), dur)

@shot
def N39(dur):
    house_front(); G = char((1.5, -0.5, 0.15), **GRAN)
    box((1.5, -0.4, 0.85), (2.0, 1.6, 0.7), mat("cardboard", (0.7, 0.52, 0.32), 0.9), 0.04)
    for h in G['hips']: h.rotation_euler.x = math.radians(-80)
    def f(t):
        pose(G, arm_l=-55 + 8 * math.sin(t * 7), arm_r=-55 - 8 * math.sin(t * 7))
        for h in G['hips']: h.rotation_euler.x = math.radians(-80)
    UPD.append(f)
    cylz((1.5, -1.3, 1.9), 0.01, 1.4, mat("yarn", (0.95, 0.3, 0.45), 0.9), 0, rot=(0, math.radians(80), 0))
    c = cam_rig(28); cam_path(c, (-0.5, -8.5, 1.8), (0.3, -7.2, 1.7), (1.5, -0.5, 1.7), (1.5, -0.5, 1.8), dur)

@shot
def N40(dur):
    street(crowd=10); M = char((7.8, -30, 0.36), **MAIL); walk(M, [(7.8, -30, 0.36), (7.8, 10, 0.36)], speed=2.6)
    c = cam_rig(26)
    def g(t): r = M['root'].location; look(c, (r.x - 3.0, r.y + 7.5, 2.0), (r.x, r.y, 1.6))
    UPD.append(g)

@shot
def N41(dur):
    hill_set(trail=False); cz = hill_h(*CAVE); yb = CAVE[1] - 5; zb = hill_h(0, yb)
    B = bunny((0, yb, zb - 0.4), rot_z=0, s=0.7, face="happy"); bunny_anim(B, mood="happy", talk=True, hop=True)
    falling_money((0, yb), (8, 8), zb + 16, 90, 2.5, seed=41, floor=zb)
    c = cam_rig(26); cam_path(c, (2.5, yb - 11, zb + 3.5), (1.5, yb - 9, zb + 3.8), (0, yb, zb + 4), (0, yb, zb + 4.4), dur)

@shot
def N42(dur):
    money_mountain(); tz = mountain_h(0, 30)
    tz = mountain_h(0, 25); B = bunny((0, 25, tz - 0.3), rot_z=0, s=0.7, face="happy"); bunny_anim(B, mood="happy", hop=False)
    sc = [o for o in bpy.data.objects if o.name.startswith("sroof")]
    cr = cylz((0, 25, tz + 6.6), 0.75, 0.8, mat("gold", (1, 0.8, 0.2), 0.3, metal=1), 0.05)
    falling_money((0, 30), (30, 30), tz + 20, 120, 2.0, seed=42, floor=0)
    c = cam_rig(36); cam_path(c, (1.0, 15.5, tz + 1.5), (3.0, 11.5, tz + 4.0), (0, 25, tz + 3.6), (0, 25, tz + 3.4), dur)
