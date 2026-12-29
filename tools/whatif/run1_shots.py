# Grandma on the Run, Part 1 (28 Dec, EXP-005): first-person story, no narrator. You are the grandchild.
# Two continuous scenes (bedroom window, taxi). Every shot is a slice of its scene, so the camera flows with no cuts inside a scene.
import json, math, os, random
from kit2 import *
import toy
from patrick_shots import night, text3d, GRAN

HERE_ = os.path.dirname(os.path.abspath(__file__))
PLAN = json.load(open(os.path.join(HERE_, '../../assets/scripts', os.environ.get('RUN', 'run1'), 'plan.json')))
ST, t_ = {}, 0.0
for p in PLAN: ST[p['shot']] = t_; t_ += p['dur']
END = t_
SHOTS = {}
GRANNY = dict(GRAN, top=(0.95, 0.2, 0.55), pants=(0.25, 0.25, 0.35), scale=1.0)
SKIN = (0.75, 0.5, 0.33); SLEEVE = (0.2, 0.45, 0.85)

def light(kind, loc, energy, col=(1, 1, 1), size=1.0, parent=None):
    bpy.ops.object.light_add(type=kind, location=loc); L = bpy.context.object; L.data.energy = energy; L.data.color = col
    if kind == 'AREA': L.data.size = size
    else: L.data.shadow_soft_size = size
    if parent: L.parent = parent
    return L

def limb(a, b, r, m, parent):
    """rounded cylinder from a to b (parent space)."""
    a, b = Vector(a), Vector(b); d = b - a
    o = cylz(tuple((a + b) / 2), r, d.length, m, 0.03, parent=parent); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return o

def hand(cam, side, tip, thumb=True):
    """your own arm in camera space: sleeve from the bottom corner, chunky hand at tip. Returns the group empty."""
    g = empty((0, 0, 0), parent=cam); x, y, z = tip
    limb((x + side * 0.42, y - 1.0, z + 0.45), (x + side * 0.05, y - 0.16, z + 0.05), 0.12, mat("sleeve", SLEEVE, 0.7), g)
    sph((x, y, z), 0.13, mat("myskin", SKIN, 0.45), parent=g, scale=(0.95, 1.1, 0.7))
    if thumb: limb((x - side * 0.05, y + 0.02, z + 0.05), (x - side * 0.17, y + 0.13, z + 0.08), 0.04, mat("myskin", SKIN, 0.45), g)
    return g

def phone(parent, loc, s=1.0, call=False):
    g = empty(loc, parent=parent); g.scale = (s, s, s)
    box((0, 0, 0), (0.44, 0.86, 0.05), mat("phoneblk", (0.02, 0.02, 0.025), 0.3), 0.03, parent=g)
    if call:
        box((0, 0, 0.03), (0.39, 0.78, 0.01), mat("callscr", (0.05, 0.25, 0.12), 0.4, emit=1.2), 0, parent=g)
        sph((0, 0.12, 0.04), 0.1, mat("callface", (0.9, 0.9, 0.9), 0.4, emit=1.0), parent=g, scale=(1, 1, 0.1))
        sph((-0.1, -0.24, 0.04), 0.06, mat("callred", (1, 0.05, 0.05), 0.4, emit=2.0), parent=g, scale=(1, 1, 0.1))
        sph((0.1, -0.24, 0.04), 0.06, mat("callgrn", (0.05, 1, 0.2), 0.4, emit=2.0), parent=g, scale=(1, 1, 0.1))
    else:
        box((0, 0, 0.03), (0.39, 0.78, 0.01), mat("chatscr", (0.55, 0.62, 0.75), 0.6, emit=0.35), 0, parent=g)
        box((0, 0.33, 0.037), (0.39, 0.12, 0.01), mat("chattop", (0.1, 0.3, 0.75), 0.4, emit=0.6), 0, parent=g)
        for i, (w, c) in enumerate(((0.26, (1, 1, 1)), (0.3, (1, 0.35, 0.35)), (0.2, (1, 0.35, 0.35)))):
            box((-0.17 + w / 2, 0.18 - i * 0.14, 0.037), (w, 0.1, 0.01), mat("bub%s" % str(c), c, 0.5, emit=0.6), 0.004, parent=g)
    return g

def goat(loc, rot_z=0, s=1.0, ringing=False, legs=True):
    """the mayor's goat: faces -Y at rot_z=0, wears a gold medal (and a phone under the collar)."""
    r = empty(loc, rot_z); r.scale = (s, s, s)
    W, D, G, K = mat("goatw", (0.93, 0.9, 0.84), 0.9), mat("goatd", (0.35, 0.27, 0.2), 0.7), mat("gold", (1.0, 0.7, 0.1), 0.25, metal=0.6), mat("ink", (0.01, 0.01, 0.01), 0.3)
    box((0, 0.7, 0), (0.9, 1.6, 0.95), W, 0.25, parent=r)
    if legs:
        for x in (-0.28, 0.28):
            for y in (0.15, 1.25): box((x, y, -0.8), (0.22, 0.22, 0.9), W, 0.05, parent=r); box((x, y, -1.25), (0.24, 0.24, 0.15), D, 0.03, parent=r)
    box((0, -0.05, 0.55), (0.45, 0.45, 0.9), W, 0.12, parent=r)
    h = empty((0, -0.2, 1.1), parent=r)
    box((0, 0, 0.05), (0.6, 0.6, 0.62), W, 0.15, parent=h); box((0, -0.36, -0.1), (0.42, 0.4, 0.36), W, 0.12, parent=h)
    for sx in (-1, 1):
        box((sx * 0.45, 0.05, 0.1), (0.42, 0.12, 0.2), W, 0.06, rot=(0, sx * math.radians(25), 0), parent=h)
        limb((sx * 0.14, 0.1, 0.32), (sx * 0.26, 0.28, 0.75), 0.07, D, h)
        sph((sx * 0.2, -0.3, 0.17), 0.11, mat("goateye", (1.0, 0.8, 0.25), 0.2), parent=h, scale=(1, 0.5, 1)); box((sx * 0.2, -0.36, 0.17), (0.13, 0.03, 0.04), K, 0.01, parent=h)
        sph((sx * 0.08, -0.56, -0.05), 0.03, K, parent=h)
    box((0, -0.45, -0.38), (0.14, 0.12, 0.28), D, 0.05, parent=h); box((0, -0.565, -0.17), (0.2, 0.02, 0.025), K, 0, parent=h)
    box((0, -0.08, 0.68), (0.52, 0.52, 0.1), mat("collar", (0.75, 0.05, 0.08), 0.5), 0.03, parent=r)
    m = cylz((0, -0.42, 0.36), 0.24, 0.06, G, 0.02, parent=r, rot=(math.radians(90), 0, 0)); text3d("1", (0, -0.46, 0.36), 0.28, (0.5, 0.3, 0.02), extrude=0.01).parent = r
    P = None
    if ringing:
        P = phone(r, (0.42, -0.42, 0.4), 0.8, call=True); P.rotation_euler = (math.radians(80), 0, math.radians(8))
    return dict(root=r, head=h, phone=P)

def keyed(keys):
    """keys [(time, vec)] -> eased vec at T."""
    def f(T):
        if T <= keys[0][0]: return Vector(keys[0][1])
        for (a, u), (b, v) in zip(keys, keys[1:]):
            if T < b: return Vector(u).lerp(Vector(v), ease((T - a) / max(1e-3, b - a)))
        return Vector(keys[-1][1])
    return f

def houses(move=None):
    """night street on both sides; move(T) = metres driven (houses wrap around)."""
    rnd = random.Random(4); out = []
    for i in range(12):
        for sx in (-1, 1):
            r = empty((sx * 14, i * 11, 0)); c = rnd.choice([(0.5, 0.55, 0.75), (0.7, 0.55, 0.5), (0.5, 0.65, 0.6)])
            box((0, 0, 2.6), (8, 7.5, 5.2), mat("nh%s" % str(c), c, 0.9), 0.1, parent=r); box((0, 0, 5.6), (9, 8.4, 0.9), mat("nroof", (0.25, 0.13, 0.13), 0.8), 0.15, parent=r)
            for y in (-1.8, 1.8): box((-sx * 4.02, y, 2.9), (0.08, 1.5, 1.5), mat("warmwin", (1, 0.75, 0.3), 0.4, emit=2.0 if rnd.random() < 0.6 else 0.05), 0, parent=r)
            box((-sx * 5.5, 5.2, 3.0), (0.15, 0.15, 6.0), mat("pole", (0.2, 0.2, 0.25), 0.5), 0, parent=r); sph((-sx * 5.5, 5.2, 6.1), 0.28, mat("lamp", (1, 0.85, 0.5), 0.3, emit=8), parent=r)
            out.append((r, i * 11))
    dash = [(box((0, i * 5.5, 0.05), (0.3, 2.4, 0.02), mat("roadline", (1, 1, 1), 0.6, emit=0.3), 0), i * 5.5) for i in range(24)]
    def f(T):
        d = move(T)
        for r, y in out + dash: r.location.y = (y - d) % 132 - 22
    return f if move else None

def shoot(scene):
    def deco(names):
        for n in names:
            def fn(dur, n=n):
                off = ST[n]; scene(lambda f: UPD.append(lambda t: f(t + off)))
                for m in bpy.data.materials: m.cycles.emission_sampling = 'NONE'          # glowing windows are only looked at, not used as lamps (much faster)
                s = bpy.context.scene; s.cycles.use_light_tree = False; s.cycles.max_bounces = 2; s.cycles.diffuse_bounces = 1
            SHOTS[n] = fn
    return deco

# ---------- scene A: the bedroom window ----------
def bedroom(reg):
    night(); toy.ground((0.1, 0.2, 0.14), 300)
    wall = mat("bedwall", (0.42, 0.5, 0.72), 0.9); trim = mat("trim", (0.95, 0.95, 0.95), 0.5)
    box((0, -2, -0.05), (12, 12, 0.1), mat_bricks("floorw", (0.6, 0.38, 0.2), (0.66, 0.43, 0.24), (0.4, 0.25, 0.12), 0.9, 0.5), 0)
    # wall with a big open window (x -2.3..2.3, z 2.2..6.6)
    box((-4.15, 4, 3.75), (3.7, 0.3, 7.5), wall, 0); box((4.15, 4, 3.75), (3.7, 0.3, 7.5), wall, 0); box((0, 4, 1.1), (4.6, 0.3, 2.2), wall, 0); box((0, 4, 7.05), (4.6, 0.3, 0.9), wall, 0)
    box((-6, -2, 3.75), (0.3, 12, 7.5), wall, 0); box((6, -2, 3.75), (0.3, 12, 7.5), wall, 0); box((0, -2, 7.5), (12, 12, 0.2), trim, 0)
    for x in (-2.3, 2.3): box((x, 3.85, 4.4), (0.22, 0.3, 4.6), trim, 0.03)
    box((0, 3.75, 2.2), (5.2, 0.7, 0.18), trim, 0.04); box((0, 3.85, 6.65), (4.8, 0.3, 0.22), trim, 0.03)
    for sx in (-1, 1): box((sx * 2.95, 3.65, 4.3), (1.1, 0.2, 5.0), mat_stripes("curtain", (0.85, 0.3, 0.3), (0.7, 0.2, 0.22), 9), 0.08)
    box((-4.6, 3.75, 4.9), (1.5, 0.08, 2.0), mat("poster", (0.95, 0.8, 0.2), 0.6), 0.02); text3d("HUSS", (-4.6, 3.68, 5.1), 0.5, (0.1, 0.1, 0.1), extrude=0.01)
    box((4.4, 2.9, 1.2), (1.6, 1.4, 2.4), mat("drawer", (0.5, 0.32, 0.18), 0.7), 0.06); sph((4.4, 2.9, 2.9), 0.45, mat("nlamp", (1, 0.7, 0.35), 0.4, emit=3))
    light('POINT', (3.6, 2.0, 3.6), 160, (1, 0.72, 0.42), 0.6); light('AREA', (0, -3, 7.0), 200, (0.6, 0.7, 1.0), 5)
    # outside: Grandma with the goat, the taxi waiting behind her
    light('AREA', (0, 4.4, 7.4), 330, (0.75, 0.82, 1.0), 3); toy.sun((50, 10, 160), 0.5)
    G = char((-0.75, 6.0, 0.6), rot_z=4, **dict(GRANNY, face="smug")); B = goat((1.15, 4.75, 3.1), rot_z=-6, s=1.05)
    houses()
    for i, x in enumerate((-9, 0, 9)):
        box((x, 34, 2.6), (8, 6, 5.2), mat("nhb", (0.45, 0.5, 0.7), 0.9), 0.1); box((x, 34, 5.6), (9, 7, 0.9), mat("nroof", (0.25, 0.13, 0.13), 0.8), 0.15); box((x + 1.5, 30.9, 3), (1.6, 0.1, 1.5), mat("warmwin2", (1, 0.75, 0.3), 0.4, emit=2.2), 0)
    box((2.2, 16, 2.4), (6.4, 2.8, 2.9), mat("taxiwhite", (0.96, 0.96, 0.94), 0.35), 0.35); box((2.2, 14.58, 2.0), (6.2, 0.05, 0.4), mat("taxistripe", (0.85, 0.1, 0.1), 0.5), 0)
    for x in (0.3, 2.0, 3.7): box((x, 14.58, 3.1), (1.2, 0.06, 0.9), mat("taxiglass", (0.15, 0.2, 0.28), 0.05), 0.06)
    light('POINT', (2.2, 12, 5.5), 220, (1, 0.9, 0.7), 0.8)
    c = cam_rig(17); c.data.clip_start = 0.02
    H = hand(c, 1, (0.2, -0.66, -1.06), thumb=False); limb((0.29, -0.6, -1.0), (0.23, -0.5, -0.95), 0.04, mat("myskin", SKIN, 0.45), H); PH = phone(c, (0.08, -0.4, -1.0), 0.75); PH.rotation_euler = (math.radians(-18), 0, math.radians(8))
    pg = empty((0, 0, 0), parent=c); H.parent = pg; PH.parent = pg
    s1, s2, s3 = ST['GR_01'], ST['GR_02'], ST['GR_03']
    tgt = keyed([(0, (-0.55, 6, 4.55)), (s1 - 0.9, (-0.5, 6, 4.6)), (s1 - 0.35, (1.1, 5, 4.05)), (s2 - 0.1, (0.95, 5, 4.1)), (s2 + 0.3, (-0.7, 6, 4.8)), (s3 - 0.15, (-0.6, 6, 4.8)), (s3 + 0.35, (0.1, 5, 3.6)), (s3 + 1.2, (0.35, 5, 4.2))])
    loc = keyed([(0, (0.1, 1.0, 4.35)), (s1, (0.1, 0.6, 4.35)), (s3, (0, 0.1, 4.35)), (s3 + 0.5, (0, -0.4, 4.4))])
    up = keyed([(s3 - 0.1, (0, -1.3, 0)), (s3 + 0.35, (0, 0, 0))])
    def f(T):
        look(c, loc(T) + Vector((math.sin(T * 1.7) * 0.02, 0, math.sin(T * 2.3) * 0.025)), tgt(T)); pg.location = up(T)
        lk = ease((T - s2) / 0.25) * (1 - ease((T - s2 - 0.45) / 0.3)); rk = ease((T - s2 - 0.5) / 0.3) * (1 - ease((T - s2 - 1.0) / 0.25))
        G['root'].rotation_euler.z = math.radians(4 - 38 * lk + 38 * rk); G['root'].location.z = 0.6 + 0.04 * abs(math.sin(T * 5)) + 0.5 * (1 - ease(T / 0.35)) * -1
        beck = math.sin(T * 9) * 14 if T < s1 - 0.9 else 0
        pose(G, arm_l=-150 + beck, arm_r=-28)      # one hand waves you over, the other holds the goat's back
        B['head'].rotation_euler = (math.radians(4 * math.sin(T * 3)), 0, math.radians(-22 + 28 * ease((T - s1 + 0.3) / 0.35)))     # the goat slowly looks at you
        B['root'].location.z = 3.0 + 0.03 * math.sin(T * 4)
    reg(f)

# ---------- scene B: inside the taxi (steering wheel on the right, like at home) ----------
def cab(reg):
    night(); toy.ground((0.08, 0.15, 0.11), 400); box((0, 50, 0.02), (9.5, 170, 0.04), mat("tar", (0.1, 0.1, 0.13), 0.9), 0)
    t0 = ST['GR_04']; s5, s6, s7, s8, s9 = (ST['GR_0%d' % i] for i in range(5, 10))
    mv = houses(lambda T: 15 * (T - t0)); reg(mv)
    dash = mat("dash", (0.11, 0.11, 0.14), 0.7); seat = mat("seat", (0.3, 0.12, 0.14), 0.8); shell = mat("cabin", (0.5, 0.5, 0.52), 0.8)
    box((0, 2.75, 1.95), (6.2, 1.5, 1.3), dash, 0.2); box((0, 3.3, 1.7), (6.4, 0.3, 2.2), dash, 0.05)
    box((0, -0.2, 6.0), (6.6, 7.4, 0.2), shell, 0.05); box((0, 0, 0.3), (6.6, 7, 0.2), dash, 0)
    for sx in (-1, 1):
        box((sx * 3.2, 0, 1.5), (0.25, 7, 2.4), shell, 0.05); limb((sx * 3.2, 3.5, 2.6), (sx * 3.1, 2.7, 6.0), 0.13, shell, None); box((sx * 3.2, -1.7, 4.3), (0.25, 0.35, 3.4), shell, 0.05)
    box((0, 3.45, 5.85), (6.4, 0.3, 0.35), shell, 0.05); box((0, -3.4, 3), (6.6, 0.2, 6), shell, 0)
    for x in (-1.7, 1.7): box((x, -1.1, 2.6), (1.9, 0.5, 2.8), seat, 0.2); box((x, -0.1, 1.4), (1.9, 2.0, 0.5), seat, 0.15)
    box((0.9, 2.02, 2.05), (0.7, 0.05, 0.35), mat("radio", (0.1, 0.7, 0.9), 0.4, emit=1.2), 0.02)
    limb((0.55, 2.2, 2.6), (0.55, 2.05, 3.0), 0.05, mat("sticky", (0.2, 0.8, 0.3), 0.5), None)
    # rear-view mirror with the police in it
    box((0, 3.0, 5.35), (1.9, 0.12, 0.62), dash, 0.08); box((0, 2.92, 5.35), (1.75, 0.03, 0.5), mat("mirror", (0.05, 0.07, 0.16), 0.15, emit=0.4), 0.02)
    mr = sph((-0.35, 2.88, 5.38), 0.13, mat("polred", (1, 0.03, 0.05), 0.3, emit=9)); mb = sph((0.35, 2.88, 5.38), 0.13, mat("polblue", (0.05, 0.15, 1), 0.3, emit=9))
    hl = [sph((x, 2.88, 5.22), 0.06, mat("polw", (1, 1, 0.9), 0.3, emit=5)) for x in (-0.2, 0.2)]
    LB = light('POINT', (-1.5, -2.8, 4.8), 0, (0.1, 0.25, 1), 0.5); LR = light('POINT', (1.5, -2.8, 4.8), 0, (1, 0.05, 0.05), 0.5)
    light('AREA', (0, 1.0, 5.8), 60, (0.75, 0.8, 1.0), 2.5); light('POINT', (0.4, 1.7, 3.4), 26, (0.4, 0.8, 1.0), 0.5)
    sp = light('SPOT', (0, 4.5, 2.4), 6000, (1, 0.93, 0.75), 0.4); sp.rotation_euler = (math.radians(83), 0, 0); sp.data.spot_size = math.radians(75)
    # wheel + people
    WH = empty((1.7, 1.75, 2.95)); WH.rotation_euler = (math.radians(62), 0, 0)
    bpy.ops.mesh.primitive_torus_add(location=(0, 0, 0), major_radius=0.62, minor_radius=0.075); o = bpy.context.object; o.data.materials.append(mat("wheel", (0.04, 0.04, 0.05), 0.5)); o.parent = WH
    box((0, 0, 0), (1.15, 0.16, 0.06), mat("wheel", (0.04, 0.04, 0.05), 0.5), 0.02, parent=WH); cylz((0, 0, 0), 0.18, 0.1, mat("gold", (1.0, 0.7, 0.1), 0.25, metal=0.6), 0.02, parent=WH)
    G = char((1.7, -0.3, 0.35), rot_z=180, **dict(GRANNY, face="smug")); G['root'].scale = tuple(v * 0.86 for v in G['root'].scale)
    B = goat((0.05, 0.55, 2.3), rot_z=150, s=0.8, ringing=True, legs=False)
    U = char((1.35, 4.15, 9.0), rot_z=0, **dict(GRANNY, face="shock")); U['root'].rotation_euler = (0, math.radians(180), 0)
    pose(U, arm_l=-10, arm_r=-10)
    c = cam_rig(14.5); c.data.clip_start = 0.02
    HANDS = empty((1.7, 1.75, 2.95))                                                   # your hands, on the wheel
    LEFT = empty((0, 0, 0), parent=HANDS)                                                # the left one lets go to touch the phone
    for sx in (-1, 1):
        limb((sx * 0.95, -2.2, -0.75), (sx * 0.62, -0.28, 0.0), 0.2, mat("sleeve", SLEEVE, 0.7), LEFT if sx < 0 else HANDS); sph((sx * 0.6, -0.1, 0.08), 0.2, mat("myskin", SKIN, 0.45), parent=LEFT if sx < 0 else HANDS, scale=(0.9, 1.1, 0.9))
        for j in range(3): limb((sx * 0.6 - 0.1 + j * 0.1, -0.1, 0.18), (sx * 0.6 - 0.1 + j * 0.1, 0.1, 0.2), 0.05, mat("myskin", SKIN, 0.45), LEFT if sx < 0 else HANDS)
    fing = hand(c, -1, (-0.06, -0.4, -1.0), thumb=False); limb((-0.03, -0.32, -1.02), (0.03, -0.13, -1.12), 0.045, mat("myskin", SKIN, 0.45), fing)
    e0 = END - 1.55                                  # the thumb slips: call connected
    loc = keyed([(t0, (-1.35, -0.5, 3.85)), (s6 + 1.25, (-1.2, -0.5, 3.85)), (s6 + 1.95, (1.6, -0.6, 4.05)), (END, (1.6, -0.6, 4.05))])
    tgt = keyed([(t0, (1.2, 0.9, 3.9)), (s5 - 0.5, (1.1, 0.9, 3.9)), (s5 - 0.05, (0.0, 3.0, 5.0)), (s6 - 0.2, (0.0, 3.0, 4.95)), (s6 + 0.15, (1.5, 0.8, 3.8)), (s6 + 0.7, (1.6, 0.7, 3.9)), (s6 + 1.25, (2.7, 0.9, 4.3)), (s6 + 2.0, (1.6, 4.5, 3.6)),
                 (s8 - 0.5, (1.6, 4.5, 3.6)), (s8 - 0.1, (0.2, 1.0, 3.05)), (s9 - 0.35, (0.2, 1.0, 3.05)), (s9 + 0.05, (1.35, 4.2, 4.2)), (e0 - 0.75, (1.35, 4.2, 4.2)), (e0 - 0.4, (0.25, 1.0, 3.0)), (END, (0.25, 1.0, 3.0))])
    def f(T):
        wild = ease((T - s6 - 1.8) / 0.4)
        thump = sum(math.exp(-9 * (T - x)) for x in (s7 + 0.1, s7 + 1.0) if T >= x)
        look(c, loc(T) + Vector((math.sin(T * 2.1) * 0.02 + wild * 0.07 * math.sin(T * 5), 0, math.sin(T * 11) * 0.012 - 0.12 * thump)), tgt(T) + Vector((wild * 0.25 * math.sin(T * 3.7), 0, 0)))
        WH.rotation_euler.y = 0; WH.rotation_euler.z = math.radians(8 * math.sin(T * 2.5) + wild * 32 * math.sin(T * 6))
        on = T >= s5 - 0.55; bl = math.sin(T * 22) > 0
        for o_ in (mr, mb, *hl): o_.hide_render = not on
        mr.scale = (1.35 if bl else 0.6,) * 3; mb.scale = (0.6 if bl else 1.35,) * 3
        LB.data.energy = 260 if on and not bl else 0; LR.data.energy = 260 if on and bl else 0
        k = ease((T - s6 - 0.6) / 1.0)                                               # Grandma goes out of the window
        G['root'].location = (1.7 + 2.9 * k, -0.3 + 0.5 * k, 0.35 + 1.9 * math.sin(min(1, k * 1.2) * math.pi / 2)); G['root'].rotation_euler = (0, math.radians(38 * k), math.radians(180 + (62 if T < s5 - 0.4 or T > s6 - 0.1 else 0) * (1 if T < s5 or T > s6 else 0)))
        pose(G, legs=0, arm_l=-78 + 6 * math.sin(T * 2.5), arm_r=-78 - 6 * math.sin(T * 2.5))
        for h_ in G['hips']: h_.rotation_euler.x = math.radians(-85 * (1 - k))
        hold = ease((T - s6 - 1.5) / 0.35)
        HANDS.location = (1.7, 1.75 - 1.2 * (1 - hold), 2.95 - 2.5 * (1 - hold)); HANDS.rotation_euler = (0, -WH.rotation_euler.z * 0.8, 0)
        ph = ease((T - e0 + 0.45) / 0.35); lp = max(ph, ease((T - s8) / 0.18) * (1 - ease((T - s9 + 0.25) / 0.2))); LEFT.location = (0, -2.5 * lp, -2.0 * lp); fing.location = (0, -1.4 * (1 - ph) + 0.06 * math.exp(-10 * abs(T - e0)), 0)
        U['root'].location.z = 9.0 + 4.5 * (1 - ease((T - s9 + 0.05) / 0.3)); U['root'].rotation_euler.z = math.radians(6 * math.sin(T * 4))
        r_ = T >= s8 - 0.6; B['phone'].hide_render = False
        for ch_ in B['phone'].children: ch_.hide_render = not r_
        B['root'].rotation_euler.z = math.radians(150 - 100 * ease((T - s8 + 0.7) / 0.4)) + (0.03 * math.sin(T * 60) if r_ else 0)
        B['head'].rotation_euler = (math.radians(5 * math.sin(T * 4)), 0, math.radians(20 * math.sin(T * 1.4)))
    reg(f)

shoot(bedroom)(['GR_00', 'GR_01', 'GR_02', 'GR_03'])
shoot(cab)(['GR_04', 'GR_05', 'GR_06', 'GR_07', 'GR_08', 'GR_09'])
