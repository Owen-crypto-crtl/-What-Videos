# In This Town: HUSS HUSS HUSS — "Except Me" (our own take on the trend). Night court vs a town that parties.
import math, random
from kit2 import *
from patrick_shots import room, text3d, night, podium, S, CROWD, MAYOR
from laughtax_shots import laugh

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn

BALLER = dict(skin="brown", top=(0.85, 0.3, 0.12), pants=(0.12, 0.12, 0.16), hair="fade", face="puff", hood=False, scale=S)
PARTY = [(1, 0.2, 0.6), (0.2, 0.8, 1), (1, 0.85, 0.1), (0.5, 1, 0.3), (0.8, 0.3, 1), (1, 0.45, 0.1)]

def lamp_light(loc, e=900, col=(1, 0.85, 0.6)):
    bpy.ops.object.light_add(type='POINT', location=loc); L = bpy.context.object; L.data.energy = e; L.data.color = col; L.data.shadow_soft_size = 0.4; return L

def hoop(loc, rot_z=0):
    r = empty(loc, rot_z); m = mat("pole", (0.25, 0.27, 0.3), 0.4, metal=0.6)
    cylz((0, 0.6, 2.4), 0.12, 4.8, m, 0, parent=r)
    box((0, 0.2, 4.9), (1.9, 0.08, 1.2), mat("board", (0.95, 0.95, 0.95), 0.3), 0.03, parent=r)
    box((0, 0.15, 4.75), (0.6, 0.02, 0.45), mat("boardred", (0.9, 0.15, 0.1), 0.4), 0.0, parent=r)
    bpy.ops.mesh.primitive_torus_add(location=(0, -0.25, 4.45), major_radius=0.3, minor_radius=0.03); t = bpy.context.object
    t.data.materials.append(mat("rim", (1, 0.35, 0.05), 0.4, metal=0.5)); t.parent = r
    for a in range(8):
        cylz((0.25 * math.cos(a * 0.785), -0.25 + 0.25 * math.sin(a * 0.785), 4.2), 0.012, 0.5, mat("net", (1, 1, 1), 0.8), 0, parent=r)
    return r

def ball_mat(): return mat("bball", (0.95, 0.42, 0.08), 0.6)

def dribbler(P, ball, period=0.48, hand=(0.75, -0.55), t0=0.0):
    """right-hand dribble: ball between hand and floor, arm pumps in time."""
    s = P.get('s', 1.0)
    def f(t):
        r = P['root']; yaw = r.rotation_euler.z
        hx, hy = hand
        bx = r.location.x + hx * math.cos(yaw) - hy * math.sin(yaw); by = r.location.y + hx * math.sin(yaw) + hy * math.cos(yaw)
        ph = ((t - t0) / period) % 1.0; k = abs(math.cos(math.pi * ph))
        ball.location = (bx, by, r.location.z + 0.25 + 1.25 * k)
        pose(P, arm_r=-25 - 30 * k, arm_l=-15, legs=6 * math.sin(t * 6))
        r.location.z = P['z0'] + 0.04 * abs(math.sin(math.pi * ph))
    UPD.append(f)

def court(party_town=True, fireworks=True):
    night(); toy.sun((40, -30, 20), 0.9)
    box((0, 0, 0.05), (16, 22, 0.1), mat("asphalt", (0.12, 0.14, 0.2), 0.8), 0)
    lm = mat("courtline", (0.9, 0.9, 0.9), 0.6)
    for x in (-7.5, 7.5): box((x, 0, 0.11), (0.12, 20, 0.02), lm, 0)
    box((0, 9.8, 0.11), (15, 0.12, 0.02), lm, 0); box((0, 0, 0.11), (15, 0.12, 0.02), lm, 0)
    bpy.ops.mesh.primitive_torus_add(location=(0, 0, 0.11), major_radius=1.8, minor_radius=0.06); c = bpy.context.object; c.data.materials.append(lm)
    hoop((0, 9.6, 0.1), 0)
    cylz((-6, 4, 3.5), 0.1, 7, mat("pole", (0.25, 0.27, 0.3), 0.4, metal=0.6), 0)
    sph((-6, 4, 7.1), 0.35, mat("lampbulb", (1, 0.9, 0.7), 0.2, emit=12)); lamp_light((-5.6, 4, 6.6), 1400)
    for x in range(-8, 9, 2): cylz((x, 11.2, 1.5), 0.04, 3, mat("fence", (0.4, 0.45, 0.5), 0.4, metal=0.7), 0)
    if party_town:
        rnd = random.Random(4)
        for i, x in enumerate(range(-36, 40, 10)):
            building((x, 40 + rnd.uniform(-4, 6), 0), w=9, floors=rnd.choice([2, 3, 4]), d=8, seed=60 + i)
        for i in range(18):   # party light glows over the town
            col = PARTY[i % len(PARTY)]
            bpy.ops.object.light_add(type='POINT', location=(rnd.uniform(-35, 35), rnd.uniform(30, 45), rnd.uniform(2, 9))); L = bpy.context.object
            L.data.energy = 2500; L.data.color = col; L.data.shadow_soft_size = 2
        lights = []
        for i in range(40):
            o = sph((rnd.uniform(-30, 30), rnd.uniform(33, 38), rnd.uniform(5, 11)), 0.25, mat("pl%d" % (i % 6), PARTY[i % 6], 0.3, emit=8)); lights.append((o, rnd.uniform(0, 6)))
        def blink(t):
            for o, ph in lights: s = 0.6 + 0.6 * max(0, math.sin(t * 6 + ph)); o.scale = (s, s, s)
        UPD.append(blink)
    if fireworks:
        rnd = random.Random(11); fw = []
        for b in range(4):
            cx, cy, cz, t0, col = rnd.uniform(-25, 25), rnd.uniform(45, 60), rnd.uniform(18, 28), rnd.uniform(0, 2.5), PARTY[b % 6]
            for k in range(24):
                th, ph = rnd.uniform(0, 6.28), rnd.uniform(-1.2, 1.2)
                o = sph((0, -999, 0), 0.35, mat("fw%d" % b, col, 0.3, emit=25)); fw.append((o, cx, cy, cz, t0, math.cos(th) * math.cos(ph), math.sin(ph), math.sin(th) * math.cos(ph)))
        def boom(t):
            for o, cx, cy, cz, t0, dx, dy, dz in fw:
                a = (t - t0) % 3.0
                if a > 1.4: o.location = (0, -999, 0); continue
                r = 7 * (1 - math.exp(-a * 3)); o.location = (cx + dx * r, cy + dz * r * 0.3, cz + dy * r - 1.5 * a * a); s = max(0.05, 1 - a / 1.4); o.scale = (s, s, s)
        UPD.append(boom)

def baller(loc=(1.2, 2.0, 0.1), rot_z=10, face="puff"):
    P = char(loc, rot_z=rot_z, **dict(BALLER, face=face)); P['s'] = S
    lamp_light((loc[0] + 1.5, loc[1] - 2.5, 4.5), 700, (1, 0.9, 0.75)); lamp_light((loc[0] - 1.5, loc[1] + 2.0, 3.5), 500, (0.5, 0.6, 1.0))
    ball = sph((0, 0, 0), 0.32, ball_mat()); dribbler(P, ball); return P

def court_cam(c, dur):   # the opening = closing frame (loop)
    cam_path(c, (4.2, -4.2, 2.1), (3.7, -3.4, 2.2), (0.9, 4.5, 2.9), (0.9, 4.5, 3.0), dur, shake=0.02)

@shot
def H1_00(dur):   # lone baller dribbling at night, the whole town partying behind (fireworks)
    court(); baller(); c = cam_rig(24); court_cam(c, dur)

@shot
def H1_08(dur):   # same frame as H1_00 (loop)
    court(); baller(); c = cam_rig(24); court_cam(c, dur)

@shot
def H1_01(dur):   # pool party at night
    night(); toy.ground((0.2, 0.4, 0.2), 300)
    box((0, 0, 0.15), (24, 20, 0.3), mat("deck", (0.85, 0.8, 0.7), 0.6), 0)
    box((0, 2, 0.32), (12, 8, 0.06), mat("water", (0.1, 0.6, 1.0), 0.05, emit=1.2), 0)
    for x in (-6.2, 6.2): box((x, 2, 0.4), (0.4, 8.4, 0.25), mat("tile", (0.95, 0.95, 1), 0.4), 0)
    rnd = random.Random(3); swimmers = []
    for i in range(7):
        P = char((rnd.uniform(-4.5, 4.5), rnd.uniform(-0.5, 4.5), -0.9), rot_z=rnd.uniform(140, 220), skin=rnd.choice(list(toy.SKINS)), top=rnd.choice(CROWD),
                 hair=rnd.choice(["fade", "long", "bun", "blond", "braids"]), face="happy", hood=False, scale=S)
        swimmers.append((P, rnd.uniform(0, 6)))
    def bob(t):
        for P, ph in swimmers:
            P['root'].location.z = -0.9 + 0.25 * abs(math.sin(t * 5 + ph)); pose(P, arm_l=-160 + 20 * math.sin(t * 8 + ph), arm_r=-160 - 20 * math.sin(t * 8 + ph))
    UPD.append(bob)
    J = char((0, -3.2, 0.3), rot_z=180, **dict(skin="tan", top=(1, 0.5, 0.1), pants=(1, 0.5, 0.1), hair="fade", face="happy", hood=False, scale=S))
    def jump(t):
        k = min(1.0, t / 0.9); J['root'].location = (0, -3.2 + 4.5 * k, 0.3 + 3.2 * 4 * k * (1 - k) - (1.2 * max(0, t - 0.9)))
        J['root'].rotation_euler.x = math.radians(-30 * k); pose(J, arm_l=-170, arm_r=-170)
    UPD.append(jump)
    sp = [sph((0, -999, 0), 0.25, mat("splash", (0.85, 0.95, 1), 0.1, emit=0.8)) for _ in range(18)]
    def splash(t):
        a = t - 0.9
        for i, o in enumerate(sp):
            if a < 0 or a > 0.8: o.location = (0, -999, 0); continue
            th = i * 0.35; r = 2.2 * a; o.location = (math.cos(th) * r, 1.3 + math.sin(th) * r, 0.4 + 3.5 * a - 5 * a * a)
    UPD.append(splash)
    for i in range(16): sph((-11 + i * 1.45, 7, 5.5 + 0.4 * math.sin(i)), 0.2, mat("pl%d" % (i % 6), PARTY[i % 6], 0.3, emit=10))
    lamp_light((0, -4, 7), 1500, (1, 0.6, 0.9)); lamp_light((5, 6, 5), 1200, (0.4, 0.8, 1))
    c = cam_rig(22); cam_path(c, (2.5, -8.0, 3.0), (2.0, -6.5, 2.7), (0, 1.8, 0.8), (0, 2.2, 0.9), dur, shake=0.02)

def dancers(n, area, seed=5, face="happy"):
    rnd = random.Random(seed); out = []
    for i in range(n):
        P = char((rnd.uniform(area[0], area[1]), rnd.uniform(area[2], area[3]), 0.1), rot_z=180 + rnd.uniform(-50, 50), skin=rnd.choice(list(toy.SKINS)), top=rnd.choice(CROWD),
                 hair=rnd.choice(["fade", "long", "bun", "blond", "braids"]), face=face, hood=False, scale=S)
        out.append((P, rnd.uniform(0, 6), P['root'].location.z))
    def f(t):
        for P, ph, z0 in out:
            b = abs(math.sin(t * 7 + ph)); P['root'].location.z = z0 + 0.25 * b
            pose(P, arm_l=-150 - 25 * math.sin(t * 7 + ph), arm_r=-150 + 25 * math.sin(t * 7 + ph), legs=10 * math.sin(t * 7 + ph))
    UPD.append(f); return out

@shot
def H1_02(dur):   # packed birthday party
    room(w=16, d=12, h=7, wall=(0.55, 0.25, 0.7), window=False)
    dancers(11, (-6, 6, -3, 3.5), seed=8)
    cylz((-5.5, 4.5, 1.6), 0.7, 0.6, mat("cake", (0.98, 0.6, 0.75), 0.6), 0.05); box((-5.5, 4.5, 0.65), (2.4, 1.6, 1.3), mat("tablecl", (1, 1, 1), 0.7), 0.05)
    rnd = random.Random(5)
    for i in range(10): sph((rnd.uniform(-7, 7), rnd.uniform(-2, 5.5), rnd.uniform(5, 6.5)), 0.45, mat("bal%d" % i, PARTY[i % 6], 0.25), scale=(1, 1, 1.2))
    box((0, 5.85, 5.4), (8, 0.1, 1.2), mat("bannerp", (1, 0.85, 0.1), 0.5), 0.03); text3d("PARTY!", (0, 5.75, 5.4), 0.9, (0.8, 0.1, 0.5))
    lamp_light((-3, -2, 6), 900, (1, 0.4, 0.8)); lamp_light((3, 0, 6), 900, (0.4, 0.7, 1))
    c = cam_rig(22); cam_path(c, (0.5, -10, 3.6), (0, -8, 3.2), (0, 1, 2.0), (0, 1, 2.2), dur, shake=0.025)

@shot
def H1_03(dur):   # the mayor dancing on a podium under a disco ball
    night(); toy.ground((0.2, 0.4, 0.2), 300); podium((0, 3, 0)); box((0, 0, 0.05), (30, 30, 0.1), mat("plaza", (0.3, 0.3, 0.35), 0.7), 0)
    M = char((0, 1.8, 1.0), rot_z=0, **dict(MAYOR, face="happy"))
    def dance(t):
        M['root'].rotation_euler.z = math.radians(25 * math.sin(t * 5)); M['root'].location.z = 1.0 + 0.2 * abs(math.sin(t * 5))
        pose(M, arm_l=-160 + 60 * max(0, math.sin(t * 5)), arm_r=-160 + 60 * max(0, -math.sin(t * 5)), legs=15 * math.sin(t * 10))
    UPD.append(dance)
    db = sph((0, 1.5, 8.5), 0.8, mat("disco", (0.9, 0.9, 0.95), 0.05, metal=1.0))
    def spin(t): db.rotation_euler.z = t * 2
    UPD.append(spin)
    for i, col in enumerate(PARTY[:4]):
        bpy.ops.object.light_add(type='SPOT', location=(-6 + i * 4, -4, 7)); L = bpy.context.object; L.data.energy = 2200; L.data.color = col; L.data.spot_size = 0.5
        look(L, (-6 + i * 4, -4, 7), (0, 2, 1.5))
    dancers(3, (-7, -3.5, -3, 0), seed=12); dancers(3, (3.5, 7, -3, 0), seed=13)
    c = cam_rig(26); cam_path(c, (0.6, -8.0, 4.8), (0.3, -6.2, 4.5), (0, 1.8, 2.9), (0, 1.8, 3.0), dur, shake=0.02)

@shot
def H1_04(dur):   # "Everyone… except me." — slow push from the dark toward the lone court
    court(fireworks=True); baller(rot_z=0)
    c = cam_rig(30); cam_path(c, (0.8, -20, 1.8), (0.9, -9, 2.4), (1.2, 2, 2.2), (1.2, 2, 2.4), dur, shake=0.015)

@shot
def H1_05(dur):   # close-up: dribble + panting (huss)
    court(party_town=True, fireworks=False); P = baller(rot_z=0)
    c = cam_rig(38); cam_path(c, (2.3, -3.2, 2.0), (2.0, -2.6, 2.1), (1.3, 2, 2.0), (1.3, 2, 2.1), dur, shake=0.02)

@shot
def H1_06(dur):   # ten years later: WELCOME HOME CHAMP, confetti, cheering crowd, empty chair
    toy.ground((0.36, 0.72, 0.3), 600); toy.sun((50, -20, 30), 3.4); hills(160); paving(-30, 30, -30, 14)
    for i, x in enumerate((-18, -9, 0, 9, 18)): building((x, 10, 0), w=8.8, floors=3, d=8, seed=70 + i)
    box((0, 4.5, 6.0), (14, 0.2, 1.8), mat("bannerc", (0.95, 0.15, 0.15), 0.5), 0.03)
    text3d("WELCOME HOME CHAMP", (0, 4.35, 6.0), 0.95, (1, 1, 1))
    for x in (-7, 7): cylz((x, 4.5, 3.4), 0.1, 6.8, mat("pole", (0.25, 0.27, 0.3), 0.4, metal=0.6), 0)
    box((0, 1.0, 0.9), (4, 1.6, 1.8), mat("tablecl", (1, 1, 1), 0.7), 0.05)
    cylz((-0.8, 1.0, 2.3), 0.3, 1.0, mat("gold", (1.0, 0.72, 0.15), 0.25, metal=1.0), 0.05); sph((-0.8, 1.0, 3.0), 0.45, mat("gold", (1.0, 0.72, 0.15), 0.25, metal=1.0))
    box((3.0, 1.0, 0.6), (1.1, 1.1, 1.2), mat("chairc", (0.9, 0.85, 0.3), 0.6), 0.06); box((3.0, 1.5, 1.5), (1.1, 0.15, 1.6), mat("chairc", (0.9, 0.85, 0.3), 0.6), 0.04)
    text3d("CHAMP", (3.0, 0.42, 1.0), 0.3, (0.1, 0.1, 0.1), extrude=0.02)
    rnd = random.Random(9); crowdP = []
    for i in range(12):
        P = char((rnd.uniform(-8, 8), rnd.uniform(-5, -1.5), 0.1), rot_z=rnd.uniform(-30, 30), skin=rnd.choice(list(toy.SKINS)), top=rnd.choice(CROWD),
                 hair=rnd.choice(["fade", "long", "bun", "blond", "braids"]), face="happy", hood=False, scale=S); crowdP.append((P, rnd.uniform(0, 6)))
    def cheer(t):
        for P, ph in crowdP: P['root'].location.z = 0.1 + 0.2 * abs(math.sin(t * 6 + ph)); pose(P, arm_l=-170 + 15 * math.sin(t * 9 + ph), arm_r=-170 - 15 * math.sin(t * 9 + ph))
    UPD.append(cheer)
    conf = []
    for i in range(140):
        o = box((0, -999, 0), (0.18, 0.02, 0.12), mat("cf%d" % (i % 6), PARTY[i % 6], 0.4), 0.0); conf.append((o, rnd.uniform(-10, 10), rnd.uniform(-4, 5), rnd.uniform(0, 12), rnd.uniform(0, 6)))
    def fall(t):
        for o, x, y, z0, ph in conf:
            o.location = (x + 0.4 * math.sin(t * 2 + ph), y, 12 - ((t * 2.2 + z0) % 12)); o.rotation_euler = (t * 3 + ph, t * 2, ph)
    UPD.append(fall)
    c = cam_rig(22); cam_path(c, (0, -16, 3.0), (0, -13, 4.5), (0, 2, 3.5), (0, 3, 4.8), dur, shake=0.02)

@shot
def H1_07(dur):   # "I didn't go." — the empty chair next to the trophy (same set, no camera move of H1_06)
    global cam_path
    real = cam_path
    cam_path = lambda *a, **k: None
    try: H1_06(dur)
    finally: cam_path = real
    c = bpy.context.scene.camera
    cam_path(c, (5.6, -3.4, 2.4), (5.0, -2.6, 2.3), (2.2, 1.0, 1.4), (2.4, 1.0, 1.4), dur, shake=0.01)
