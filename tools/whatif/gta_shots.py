# In This Town: EVERYONE PLAYS GTA 6... EXCEPT ME (16 Dec; rides the "In this town everyone plays GTA 6 except me" trend).
# Twist: he doesn't play it — he's IN it (an NPC on a kid's TV) — "I'm the guy who says 'nice weather today'".
# GTS (landscape 960x540) = the in-game street; GTR = living room with a green TV screen. tv_comp.py keys GTS into GTR
# and writes the frames of GT_06..GT_08.
import math, random
import bpy
from kit2 import *
import toy
from patrick_shots import room, text3d, S, ME, GRAN, CROWD

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn

NAR = dict(ME, face="smug")
KIDCOLS = [(0.85, 0.2, 0.2), (0.2, 0.4, 0.9), (0.95, 0.6, 0.1), (0.6, 0.25, 0.7), (0.15, 0.7, 0.8), (0.9, 0.4, 0.6)]
def person(seed, face="happy", scale=S):
    r = random.Random(seed)
    return dict(skin=r.choice(["brown", "tan", "light", "dark"]), top=r.choice(KIDCOLS), pants=(0.15, 0.2, 0.4),
                hair=r.choice(["fade", "long", "bun", "blond", "braids"]), face=face, hood=False, scale=scale)

def arms(P, l, r):
    sl, sr = P['shs']; sl.rotation_euler.x = math.radians(l); sr.rotation_euler.x = math.radians(r)

def sit(P):
    for i, h in enumerate(P['hips']): h.rotation_euler.x = P['base'][i] + math.radians(-85)

def controller(P):
    box((0, -1.45, 3.25), (0.8, 0.35, 0.16), mat("pad", (0.08, 0.08, 0.1), 0.4), 0.06, parent=P['root'])

def gamer(P, t_off=0.0, speed=7.0):
    """seated, both hands on a controller, thumbs mashing (tiny arm jitter)."""
    sit(P); controller(P)
    def f(t): a = -62 + 3 * math.sin((t + t_off) * speed); arms(P, a, a - 2 * math.sin((t + t_off) * speed * 1.3))
    UPD.append(f)

def couch(loc, w=4.2, rot_z=0, col=(0.55, 0.18, 0.2), back=1.7):
    r = empty(loc, rot_z); m = mat("couch%s" % str(col), col, 0.85)
    box((0, 0, 0.55), (w, 1.7, 0.7), m, 0.12, parent=r); box((0, 0.75, 0.5 + back / 2), (w, 0.35, back), m, 0.12, parent=r)
    for sx in (-w / 2, w / 2): box((sx, 0, 1.0), (0.35, 1.7, 1.3), m, 0.1, parent=r)
    return r

def tv(loc, w=3.4, h=1.9, rot_z=0, screen="blue", stand=True):
    r = empty(loc, rot_z)
    box((0, 0.05, 0), (w + 0.2, 0.14, h + 0.2), mat("tvframe", (0.03, 0.03, 0.035), 0.3), 0.04, parent=r)
    if screen == "green":   # key colour; invisible to diffuse/glossy rays so it doesn't light the room green
        sc = box((0, -0.04, 0), (w, 0.02, h), mat("greenkey", (0, 1, 0), 1.0, emit=1.0), 0, parent=r)
        sc.visible_diffuse = False; sc.visible_glossy = False; sc.visible_transmission = False
    else:
        box((0, -0.04, 0), (w, 0.02, h), mat("tvblue", (0.2, 0.5, 1.0), 0.2, emit=1.6), 0, parent=r)
    if stand: box((0, 0.2, -h / 2 - 0.8), (w * 0.6, 0.6, 1.4), mat("tvstand", (0.25, 0.16, 0.1), 0.6), 0.05, parent=r)
    return r

def tv_glow(loc, e=380, col=(0.45, 0.65, 1.0), flick=True, seed=0):
    bpy.ops.object.light_add(type='POINT', location=loc); L = bpy.context.object; L.data.energy = e; L.data.color = col
    L.data.shadow_soft_size = 1.5; rnd = random.Random(seed); ph = rnd.uniform(0, 6)
    if flick:
        def f(t): L.data.energy = e * (0.8 + 0.2 * math.sin(t * 9 + ph) * math.sin(t * 3.7 + ph))
        UPD.append(f)
    return L

def dusk():
    nt = bpy.context.scene.world.node_tree
    for nd in nt.nodes:
        if nd.type == 'VALTORGB': nd.color_ramp.elements[0].color = (0.95, 0.5, 0.3, 1); nd.color_ramp.elements[1].color = (0.14, 0.1, 0.35, 1)
    nt.nodes["Background"].inputs[1].default_value = 0.55

def night_room():
    room(w=12, d=10, h=7, wall=(0.55, 0.6, 0.75), window=False)
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.data.energy *= 0.18
    box((3.0, 4.85, 3.9), (2.8, 0.2, 2.2), mat("nightwin", (0.05, 0.08, 0.25), 0.1, emit=0.4), 0.04)
    sph((3.6, 4.8, 4.5), 0.22, mat("moon", (1, 1, 0.85), 0.3, emit=3))

# ---------- shots ----------
@shot
def GT_00(dur):   # the rule: an apartment block cut open — every room, everyone on a couch with a controller, TVs glowing
    toy.ground((0.3, 0.32, 0.36), 600); toy.sun((50, -20, 30), 1.2); dusk()
    W, Hf = 6.0, 4.6; walls = [(0.95, 0.85, 0.6), (0.7, 0.85, 0.95), (0.95, 0.7, 0.75), (0.75, 0.9, 0.7), (0.9, 0.8, 0.95), (0.98, 0.9, 0.7)]
    k = 0
    for fl in range(3):
        for col in range(2):
            x0 = (col - 0.5) * W; z0 = fl * Hf
            box((x0, 2.0, z0 + Hf / 2), (W - 0.1, 0.2, Hf), mat("aw%d" % k, walls[k], 0.9), 0)          # back wall
            box((x0, 0, z0 + 0.05), (W, 4.2, 0.25), mat("slab", (0.55, 0.52, 0.5), 0.8), 0)            # floor
            box((x0 - W / 2, 0, z0 + Hf / 2), (0.25, 4.2, Hf), mat("slab", (0.55, 0.52, 0.5), 0.8), 0)  # side wall
            tv((x0, 1.8, z0 + 2.55), 3.6, 2.0, stand=False); tv_glow((x0, 0.2, z0 + 2.4), 320, seed=k)
            bpy.ops.object.light_add(type='POINT', location=(x0, -2.0, z0 + 3.6)); Lr = bpy.context.object; Lr.data.energy = 140; Lr.data.color = (1, 0.85, 0.7)
            couch((x0, -0.9, z0 + 0.2), 3.2, rot_z=180, col=random.Random(k).choice([(0.55, 0.18, 0.2), (0.2, 0.3, 0.55), (0.35, 0.35, 0.38)]), back=0.6)
            for j, dx in enumerate((-0.75, 0.75)):
                P = char((x0 + dx, -0.85, z0 + 0.35), rot_z=180, **person(k * 7 + j, scale=S * 0.82)); gamer(P, t_off=k + j)
            k += 1
    box((W, 0, 7), (0.25, 4.2, 14), mat("slab", (0.55, 0.52, 0.5), 0.8), 0); box((0, 0, 3 * Hf), (2 * W + 0.3, 4.2, 0.3), mat("slab", (0.55, 0.52, 0.5), 0.8), 0)
    c = cam_rig(24); cam_path(c, (0, -17.5, 7.6), (0, -15.8, 7.4), (0, 0, 7.0), (0, 0, 6.9), dur, shake=0.012)

@shot
def GT_01(dur):   # "Everyone... except me." — empty dusk street, narrator alone, a tumbleweed rolls past
    toy.ground((0.36, 0.6, 0.3), 600); toy.sun((50, -20, 30), 1.6); dusk(); hills(160); paving(-40, 40, -30, 14)
    for i in range(4): building((-20 + i * 10, 10, 0), w=9.6, floors=2 + i % 2, d=8, seed=40 + i)
    N = char((0, -1.2, 0.1), rot_z=0, **dict(ME, face="sad")); idle(N, sway=0.4)
    tw = empty((0, 0, 0)); tm = mat("tumble", (0.55, 0.4, 0.2), 0.9)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.55); o = bpy.context.object
    o.modifiers.new("w", 'WIREFRAME').thickness = 0.06; o.data.materials.append(tm); o.parent = tw
    def f(t): x = -6 + 3.2 * t; tw.location = (x, -3.2, 0.6 + 0.25 * abs(math.sin(t * 5))); tw.rotation_euler = (0, x / 0.55, 0)
    UPD.append(f)
    c = cam_rig(26); cam_path(c, (0, -11, 2.0), (0, -9.4, 2.1), (0, -1, 2.3), (0, -1.2, 2.4), dur, shake=0.01)

@shot
def GT_02(dur):   # the mayor called in sick: pyjamas, sash, controller, "DAY 27" calendar
    night_room()
    couch((0, 0.8, 0.05), 4.0, col=(0.35, 0.2, 0.45))
    M = char((0, 0.6, 0.22), rot_z=0, **dict(skin="light", top=(0.3, 0.45, 0.8), pants=(0.3, 0.45, 0.8), hair="fade",
                                              hair_col=(0.7, 0.7, 0.72), face="smug", hood=False, scale=S * 1.05))
    gamer(M)
    box((0.35, -0.6, 3.6), (0.35, 0.05, 2.4), mat("sash", (0.9, 0.1, 0.12), 0.5), 0.02, rot=(0, math.radians(35), 0), parent=M['root'])
    for k in range(4): box((0, -0.62, 2.6 + k * 0.5), (1.3, 0.03, 0.06), mat("pjstripe", (0.95, 0.95, 1.0), 0.6), 0, parent=M['root'])
    box((-3.2, 4.8, 4.2), (2.4, 0.1, 2.0), mat("calw", (1, 1, 1), 0.6), 0.04)
    box((-3.2, 4.74, 4.95), (2.4, 0.05, 0.5), mat("calr", (0.9, 0.15, 0.15), 0.6), 0.02)
    text3d("DAY 27", (-3.2, 4.7, 3.85), 0.62, (0.85, 0.1, 0.1), extrude=0.01)
    tv_glow((0, -3.5, 2.8), 520, seed=2)
    c = cam_rig(26); cam_path(c, (0.4, -8.4, 3.0), (0.2, -7.0, 2.9), (-0.6, 1.0, 2.9), (-0.4, 1.0, 2.8), dur, shake=0.01)

@shot
def GT_03(dur):   # Grandma hasn't slept since it came out: headset, wide eyes, a tower of energy-drink cans
    night_room()
    couch((0, 0.8, 0.05), 3.4, col=(0.25, 0.4, 0.3))
    G = char((0, 0.6, 0.22), rot_z=0, **dict(GRAN, face="shock")); gamer(G, speed=11)
    hm = mat("headset", (0.1, 0.1, 0.12), 0.4)
    bpy.ops.mesh.primitive_torus_add(location=(0, 0, 5.0), rotation=(0, math.radians(90), 0), major_radius=0.8, minor_radius=0.07)
    hs = bpy.context.object; hs.data.materials.append(hm); hs.parent = G['root']; hs.scale = (1, 1, 1.05)
    for sx in (-0.8, 0.8): sph((sx, 0, 4.7), 0.25, hm, parent=G['root'])
    cylz((-0.55, -0.55, 4.35), 0.04, 0.8, hm, 0, rot=(0, math.radians(70), 0), parent=G['root'])
    TX = 2.6
    box((TX, -0.6, 0.7), (2.0, 1.2, 0.12), mat("table", (0.45, 0.3, 0.18), 0.6), 0.03)
    for leg in ((-0.9, -0.1), (0.9, -0.1), (-0.9, -1.1), (0.9, -1.1)): cylz((TX + leg[0], leg[1], 0.35), 0.06, 0.7, mat("table", (0.45, 0.3, 0.18), 0.6), 0)
    cans = [mat("can%d" % i, c, 0.3, metal=0.6) for i, c in enumerate(((0.1, 0.8, 0.9), (0.95, 0.2, 0.3), (0.95, 0.8, 0.1), (0.3, 0.3, 0.95)))]
    rnd = random.Random(3)
    for lay in range(4):
        for j in range(4 - lay):
            cylz((TX - 0.7 + j * 0.46 + lay * 0.23, -0.6, 0.98 + lay * 0.5), 0.2, 0.48, cans[rnd.randrange(4)], 0.02)
    for j in range(5): cylz((-2.4 + j * 0.55, -2.2, 0.15), 0.2, 0.48, cans[j % 4], 0.02, rot=(math.radians(90), 0, math.radians(j * 37)))
    tv_glow((0, -3.5, 2.8), 520, seed=3)
    c = cam_rig(26); cam_path(c, (0.9, -8.6, 2.6), (0.8, -7.2, 2.7), (0.8, 0.2, 2.4), (0.8, 0.4, 2.6), dur, shake=0.01)

@shot
def GT_04(dur):   # even the teachers are stuck in the lobby (school lobby, 3/4 PLAYERS)
    room(w=14, d=10, h=7, wall=(0.92, 0.88, 0.7), window=False)
    text3d("LOBBY", (0, 4.75, 5.3), 1.2, (0.15, 0.25, 0.6), extrude=0.04)
    box((0, 4.8, 3.95), (3.6, 0.06, 0.7), mat("plr", (0.08, 0.08, 0.1), 0.4), 0.03)
    text3d("3/4 PLAYERS", (0, 4.74, 3.92), 0.4, (1, 1, 1), extrude=0.005)
    for i, x in enumerate((-2.6, 0, 2.6)):
        box((x, 0.9, 0.85), (1.6, 1.4, 0.2), mat("chair", (0.25, 0.3, 0.4), 0.6), 0.04); box((x, 1.55, 1.8), (1.6, 0.15, 1.9), mat("chair", (0.25, 0.3, 0.4), 0.6), 0.04)
        for lx in (-0.65, 0.65): cylz((x + lx, 0.9, 0.4), 0.06, 0.8, mat("iron", (0.1, 0.1, 0.12), 0.4, metal=0.6), 0)
        T = char((x, 0.75, 0.32), rot_z=0, **dict(person(60 + i, face=["sad", "smug", "shock"][i], scale=S * 0.95), glasses=(i != 1))); gamer(T, t_off=i)
    tv_glow((0, -4, 2.8), 600, seed=4)
    c = cam_rig(24); cam_path(c, (0, -9.6, 3.2), (0, -8.4, 3.2), (0, 0.8, 3.0), (0, 0.8, 3.1), dur, shake=0.01)

def game_street(seed=21):
    toy.ground((0.36, 0.72, 0.3), 600); toy.sun((50, -20, 30), 3.4); hills(160); paving(-40, 40, -30, 14)
    for i in range(5): building((-24 + i * 10, 10, 0), w=9.6, floors=2 + (i % 2), d=8, seed=seed + i)
    for x in (-7.5, 7.5): toy.tree((x, 3.8, 0.1), 1.2)

@shot
def GT_05(dur):   # "Me? I don't play GTA 6." — same street as the game, he stands smug, arms down
    game_street()
    N = char((0, -1.2, 0.1), rot_z=0, **NAR); idle(N, sway=0.5)
    c = cam_rig(26); cam_path(c, (0.2, -10.5, 2.6), (0.1, -8.4, 2.7), (0, -1, 2.6), (0, -1.2, 2.7), dur, shake=0.01)

@shot
def GTS(dur):     # (render 960x540) the game: he stands on the street and waves every time the player runs past
    game_street()
    N = char((0, -1.2, 0.1), rot_z=0, **dict(ME, face="happy"))
    Pl = char((-9, 2.2, 0.1), rot_z=90, hat="cap", **dict(skin="tan", top=(0.95, 0.95, 0.95), pants=(0.2, 0.25, 0.5), hair="fade", face="smug", hood=False, scale=S))
    box((0, -0.69, 4.82), (1.05, 0.05, 0.26), mat("shades", (0.02, 0.02, 0.02), 0.2), 0.03, parent=Pl['root'])
    period = 2.7; Pr = Pl['root']; base = [h.rotation_euler.x for h in Pl['hips']]
    def f(t):
        u = (t % period) / period; x = -9 + 18 * u; Pr.location = (x, 2.2, 0.1); Pr.rotation_euler.z = math.radians(90)
        ph = t * 11; Pl['hips'][0].rotation_euler.x = base[0] + math.radians(50 * math.sin(ph)); Pl['hips'][1].rotation_euler.x = base[1] - math.radians(50 * math.sin(ph))
        arms(Pl, 50 * math.sin(ph + 3.14), -50 * math.sin(ph + 3.14))
        near = abs(x) < 4.0
        arms(N, -8, (-160 + 22 * math.sin(t * 12)) if near else -8)
        N['root'].rotation_euler.z = math.radians(max(-40, min(40, x * 8))) if near else 0.0
    UPD.append(f)
    c = cam_rig(28); cam_path(c, (0, -11.5, 2.7), (0, -11.0, 2.7), (0, -1, 2.5), (0, -1, 2.5), dur, shake=0.008)

@shot
def GTR(dur):     # the reveal: tight on a TV (green key) -> pull back over a kid on the couch holding the controller
    night_room()
    tv((0, 4.5, 3.4), 6.0, 3.375, screen="green", stand=False)
    box((0, 4.3, 1.0), (6.5, 0.9, 1.0), mat("tvstand", (0.25, 0.16, 0.1), 0.6), 0.05)
    bpy.ops.object.light_add(type='AREA', location=(0, 3.2, 3.4)); L = bpy.context.object
    L.data.energy = 260; L.data.size = 5; L.data.color = (0.75, 0.85, 1.0); L.rotation_euler = (math.radians(-90), 0, 0)
    couch((0, -1.6, 0.05), 3.6, rot_z=180, col=(0.5, 0.2, 0.2), back=0.7)
    K = char((0.45, -1.55, 0.22), rot_z=180, **dict(skin="brown", top=(0.85, 0.2, 0.2), pants=(0.15, 0.2, 0.4), hair="fade", face="happy", hood=False, scale=S * 0.9))
    gamer(K, speed=9)
    tp = 1.55
    c = cam_rig(30)
    def fc(t):
        k = ease(t / tp); k2 = ease((t - tp) / max(0.1, dur - tp))
        y = 1.95 + (-7.6 - 1.95) * k + 0.9 * k2; z = 3.4 + 0.5 * k
        c.location = (0.0, y, z); tgt = Vector((0.0, 4.5, 3.4 - 0.55 * k))
        c.rotation_euler = (tgt - c.location).to_track_quat('-Z', 'Y').to_euler()
    UPD.append(fc)
