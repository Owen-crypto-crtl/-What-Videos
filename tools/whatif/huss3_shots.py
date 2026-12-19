# In This Town: HUSS HUSS HUSS — "Grandma Got Banned From The Gym" (part 3, 19 Dec overnight).
# Retention rules: open on the craziest image (104-year-old Grandma pressing the mail van overhead), ~25 s,
# last shot = first shot so it loops. Comment bait in the caption: who should Grandma take on next?
import math, random
from kit2 import *
from patrick_shots import text3d, S, CROWD, MAIL, room
from huss2_shots import GRANNY, TEEN, granny_pushups

def sleepy_street(level=1.0, seed=5):
    """Daytime version of the Huss 2 street (default world sky, no Zzz, sun up)."""
    toy.ground((0.3, 0.6, 0.3), 600); paving(-40, 40, -30, 14); hills(160)
    rnd = random.Random(seed)
    for i, x in enumerate(range(-30, 31, 10)): building((x, 10, 0), w=9.6, floors=rnd.choice([2, 3]), d=8, seed=90 + i, shop=False)
    for i in range(4): cloud((rnd.uniform(-40, 40), 60 + rnd.uniform(0, 40), rnd.uniform(25, 35)), 2.0, seed + i)
    toy.sun((50, -20, 30), 3.6)

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn

STRONG = dict(skin="tan", top=(0.15, 0.15, 0.18), pants=(0.35, 0.1, 0.1), hair="fade", face="smug", hood=False, scale=S * 1.35, swell=1.45)

def headband(G):
    box((0, -0.1, 4.95), (1.32, 1.32, 0.18), mat("headband", (1, 1, 1), 0.6), 0.03, parent=G['root'])

def van(loc, rot_z=0, s=1.0, parent=None):
    v = empty(loc, rot_z, parent=parent); v.scale = (s, s, s)
    box((0, 0, 1.3), (4.0, 2.0, 2.2), mat("van", (0.95, 0.95, 0.95), 0.5), 0.15, parent=v)
    box((0, -1.02, 1.6), (2.4, 0.04, 0.6), mat("vanstripe", (0.15, 0.35, 0.9), 0.5), 0.0, parent=v)
    box((1.55, -1.02, 1.75), (0.7, 0.04, 0.6), mat("vanglass", (0.4, 0.6, 0.8), 0.1), 0.0, parent=v)
    for x in (-1.3, 1.3):
        for y in (-1.0, 1.0): cylz((x, y, 0.4), 0.4, 0.3, mat("tyre", (0.05, 0.05, 0.05), 0.8), 0.05, parent=v, rot=(math.radians(90), 0, 0))
    text3d("MAIL", (-0.4, -1.06, 2.2), 0.45, (0.15, 0.35, 0.9), extrude=0.02).parent = v
    return v

def van_press(loc=(0, -2.0, 0.1), period=1.3):
    """Grandma facing camera, van held overhead, pressing it up and down."""
    G = char(loc, rot_z=0, **dict(GRANNY, face="smug")); headband(G)
    r = G['root']; z0 = r.location.z
    V = van((loc[0], loc[1] + 0.1, 0), s=0.62)
    def f(t):
        k = 0.5 - 0.5 * math.cos(2 * math.pi * t / period)          # 0 low .. 1 locked out
        pose(G, arm_l=-150 - 30 * k, arm_r=-150 - 30 * k)
        r.location.z = z0 - 0.06 * (1 - k)
        V.location.z = loc[2] + 2.75 + 0.45 * k + 0.02 * math.sin(t * 13)   # slight wobble
        V.rotation_euler.y = math.radians(2.5) * math.sin(t * 1.7)
    UPD.append(f); return G, V

def mailman(loc, rot_z=0, face="shock"):
    M = char(loc, rot_z=rot_z, **dict(MAIL, face=face))
    def f(t): pose(M, arm_l=-20 - 8 * math.sin(t * 3), arm_r=-35 - 20 * abs(math.sin(t * 5)))
    UPD.append(f); return M

def lift_cam(c, dur):
    cam_path(c, (0.6, -8.4, 1.1), (0.4, -7.2, 0.9), (0.3, -2.0, 3.2), (0.3, -2.0, 3.4), dur, shake=0.015)

@shot
def H3_00(dur):   # COLD OPEN: 104-year-old Grandma pressing the mail van overhead, mailman staring
    sleepy_street(0.85); van_press(); mailman((2.3, -3.4, 0.1), rot_z=-25)
    c = cam_rig(24); lift_cam(c, dur)

@shot
def H3_08(dur):   # loop: same frame as the opening
    sleepy_street(0.85); van_press(); mailman((2.3, -3.4, 0.1), rot_z=-25)
    c = cam_rig(24); lift_cam(c, dur)

def gym():
    room(w=16, d=12, h=7, wall=(0.55, 0.58, 0.62), floor=((0.12, 0.12, 0.14), (0.16, 0.16, 0.18)), window=False)
    box((0, 5.75, 3.6), (14, 0.1, 2.2), mat("mirror", (0.75, 0.85, 0.95), 0.03, metal=1.0), 0.02)     # mirror wall
    text3d("GYM", (-4.6, 5.6, 5.6), 0.9, (1, 0.85, 0.1))
    bpy.ops.object.light_add(type='AREA', location=(0, -4, 6.5)); L = bpy.context.object; L.data.energy = 1400; L.data.size = 8
    blk = mat("iron", (0.08, 0.08, 0.09), 0.35, metal=0.7); chrome = mat("chrome", (0.8, 0.8, 0.82), 0.15, metal=1)
    for x in (4.5, 6.0):                                    # weight rack
        for z in (0.6, 1.4, 2.2): cylz((x, 4.6, z), 0.35, 0.35, blk, 0.05, rot=(0, math.radians(90), 0))
    # the broken machines: snapped barbell + bent bar on the floor
    cylz((-2.2, -1.2, 0.25), 0.07, 2.4, chrome, 0, rot=(0, math.radians(90), math.radians(20)))
    cylz((-1.0, -0.8, 0.25), 0.07, 2.4, chrome, 0, rot=(0, math.radians(90), math.radians(-35)))
    for x in (-4.4, -0.6): cylz((x, 0.5 + (0.45 if x > -1 else 0), 0.55), 0.55, 0.3, blk, 0.05, rot=(0, math.radians(90), 0))
    box((3.0, 1.5, 0.45), (1.2, 3.2, 0.25), mat("bench", (0.7, 0.1, 0.1), 0.6), 0.08)
    box((3.0, 1.5, 0.2), (0.3, 2.4, 0.4), blk, 0.02)

@shot
def H3_01(dur):   # "She kept breaking the machines." — gym, snapped bars, BANNED sign, owner pointing at the door
    gym()
    G = char((0.0, -0.6, 0.05), rot_z=0, **dict(GRANNY, face="smile")); headband(G)
    db = mat("iron", (0.08, 0.08, 0.09), 0.35, metal=0.7)
    bell = empty((0, 0, 0), 0, parent=G['shs'][1]); cylz((0, 0, -2.0), 0.3, 0.9, db, 0.04, parent=bell, rot=(0, math.radians(90), 0))
    def curl(t): pose(G, arm_l=-15, arm_r=-30 - 110 * (0.5 - 0.5 * math.cos(t * 4.5)))
    UPD.append(curl)
    O = char((2.3, -1.8, 0.05), rot_z=-50, **dict(STRONG, top=(0.95, 0.95, 0.95), pants=(0.15, 0.15, 0.2), face="shock", scale=S * 1.05, swell=1.1))
    def point(t): pose(O, arm_l=-90 + 6 * math.sin(t * 6), arm_r=-15)
    UPD.append(point)
    box((-4.2, 5.55, 4.9), (3.6, 0.12, 1.2), mat("bannedsign", (0.9, 0.1, 0.1), 0.5), 0.04)
    text3d("BANNED", (-4.2, 5.45, 4.9), 0.62, (1, 1, 1))
    c = cam_rig(22); cam_path(c, (0.4, -9.0, 2.2), (0.2, -7.6, 2.0), (0, 0.5, 1.6), (0, 0.5, 1.6), dur, shake=0.012)

@shot
def H3_02(dur):   # "So now she trains outside." — wide street, crowd stopped to watch
    sleepy_street(0.9); van_press((0, -1.0, 0.1))
    for i, x in enumerate((-5.5, -4.0, 4.0, 5.6)):
        P = char((x, -4.0 + 0.4 * (i % 2), 0.1), rot_z=(40 if x < 0 else -40), **dict(TEEN, top=CROWD[i], face="shock")); idle(P, sway=0.5)
    c = cam_rig(22); cam_path(c, (0, -15.5, 3.2), (0, -13.0, 2.8), (0, -1.0, 2.6), (0, -1.0, 2.8), dur, shake=0.012)

@shot
def H3_03(dur):   # "The mailman still wants his van back." — mailman close, looking up at his van in the air
    sleepy_street(0.85); van_press((1.3, 0.5, 0.1))
    M = mailman((-1.9, -2.6, 0.1), rot_z=-20, face="sad")
    c = cam_rig(22); cam_path(c, (-0.6, -9.0, 1.2), (-0.5, -8.0, 1.1), (-0.2, -1.0, 2.9), (-0.1, -0.8, 3.1), dur, shake=0.012)

@shot
def H3_04(dur):   # Huss. Huss. Huss. — push-ups ON TOP of the mail van
    sleepy_street(0.75); van((0, -1.0, 0.05), s=1.0)
    G = granny_pushups((0.0, -1.0, 2.45), rot_z=90)
    c = cam_rig(28); cam_path(c, (3.2, -9.6, 3.6), (2.8, -8.6, 3.5), (0.0, -1.0, 2.9), (0.0, -1.0, 3.0), dur, shake=0.02)

@shot
def H3_05(dur):   # the strongest guy in town — huge, flexing, sign over him
    sleepy_street(0.9)
    B = char((0, -1.5, 0.1), rot_z=0, **STRONG)
    def flex(t):
        k = 0.5 - 0.5 * math.cos(t * 5)
        pose(B, arm_l=-90 - 60 * k, arm_r=-90 - 60 * k)
    UPD.append(flex)
    box((0, 2.15, 6.6), (8.2, 0.15, 1.3), mat("signbk", (0.08, 0.08, 0.1), 0.5), 0.05)
    text3d("STRONGEST IN TOWN", (0, 2.0, 6.6), 0.7, (1, 0.85, 0.1))
    c = cam_rig(24); cam_path(c, (0.6, -9.5, 1.0), (0.3, -8.2, 0.9), (0, -1.5, 3.6), (0, -1.5, 3.8), dur, shake=0.015)

def wrestle_set(level=0.9):
    sleepy_street(level)
    wood = mat("tablew", (0.55, 0.33, 0.16), 0.7)
    box((0, -1.5, 1.55), (2.4, 1.6, 0.2), wood, 0.05)
    for x in (-1.0, 1.0):
        for y in (-2.1, -0.9): box((x, y, 0.78), (0.18, 0.18, 1.5), wood, 0.02)
    crowd = []
    for i, (x, y) in enumerate(((-4.6, 1.2), (-2.6, 1.8), (2.6, 1.8), (4.6, 1.2), (-0.8, 2.4), (1.0, 2.4))):
        P = char((x, y, 0.1), rot_z=180 + (20 if x < 0 else -20), **dict(TEEN, top=CROWD[i], face="shock")); crowd.append((P, i))
    def cheer(t):
        for P, i in crowd: pose(P, arm_l=-160 + 25 * math.sin(t * 8 + i), arm_r=-160 - 25 * math.sin(t * 8 + i))
    UPD.append(cheer)

def tea(G):
    cup = empty((0, 0, 0), 0, parent=G['shs'][0])
    cylz((0, -0.1, -2.05), 0.28, 0.5, mat("cup", (1, 1, 1), 0.3), 0.04, parent=cup)
    cylz((0, -0.1, -1.83), 0.24, 0.04, mat("teaa", (0.45, 0.22, 0.08), 0.2), 0, parent=cup)
    return cup

@shot
def H3_06(dur):   # "Arm wrestle. Whole town watching." — Grandma (left) vs the strongman (right), arms locked, shaking
    wrestle_set()
    G = char((-1.75, -1.5, 0.1), rot_z=90, **dict(GRANNY, face="smile")); headband(G); tea(G)
    B = char((2.0, -1.5, 0.1), rot_z=-90, **dict(STRONG, face="puff"))
    def lock(t):
        w = 4 * math.sin(t * 14)
        pose(G, arm_l=-55, arm_r=-80 + w); pose(B, arm_l=-80 - w, arm_r=-15)
        B['root'].location.z = 0.1 + 0.02 * abs(math.sin(t * 20))
    UPD.append(lock)
    c = cam_rig(26); cam_path(c, (0, -9.0, 2.6), (0, -7.6, 2.5), (0, -1.5, 2.0), (0, -1.5, 2.0), dur, shake=0.03)

@shot
def H3_07(dur):   # "She won. She didn't even put down her tea." — strongman flipped over the table, Grandma sipping
    wrestle_set(0.95)
    G = char((-1.75, -1.5, 0.1), rot_z=30, **dict(GRANNY, face="smug")); headband(G); tea(G)
    def sip(t): pose(G, arm_l=-120 - 15 * (0.5 - 0.5 * math.cos(t * 2.2)), arm_r=-10)
    UPD.append(sip)
    B = char((2.0, -1.5, 0.1), rot_z=-90, **dict(STRONG, face="shock"))
    r = B['root']
    def flip(t):
        k = ease(t / 0.7)
        r.location = (2.0 + 1.5 * k, -1.5, 0.1 + 2.2 * math.sin(math.pi * k) * (1 if k < 1 else 0) + 0.5 * k)
        r.rotation_euler = (-math.pi * 0.5 * k, 0, -math.pi * 0.5)   # tips backwards (away from the table), lands on his back
        pose(B, arm_l=-170, arm_r=-170, legs=20 * math.sin(t * 9) * (1 - k * 0.5))
    UPD.append(flip)
    c = cam_rig(19); cam_path(c, (0.9, -11.5, 2.6), (1.0, -10.6, 2.5), (1.0, -1.5, 1.3), (1.1, -1.5, 1.4), dur, shake=0.015)
