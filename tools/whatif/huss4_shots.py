# In This Town: HUSS HUSS HUSS — "Grandma vs Santa" (Boxing Day, 26 Dec).
# Boxing Day means actual boxing. Santa gave Grandma coal again, so he's her opponent. One punch sends him
# back to the North Pole. "Next year, she's getting a sweater." Opens on the craziest image (punch bag flying
# off its chain) and the last shot matches the first so it loops.
import math, random
import bpy
from kit2 import *
from patrick_shots import text3d, S, CROWD
from huss2_shots import GRANNY, TEEN
from huss3_shots import sleepy_street, headband, van_press, mailman, lift_cam, tea
from santa_shots import santa, living_room, badge

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn

GLOVE = (0.85, 0.08, 0.1)
FLY_T = 0.7

def gloves(P, col=GLOVE):
    m = mat("glove%d" % int(col[2] * 100), col, 0.45)
    for sh in P['shs']: sph((0, -0.05, -2.0), 0.42, m, parent=sh)

def boxer_gran(loc, rot_z=90, face="smug"):
    G = char(loc, rot_z=rot_z, **dict(GRANNY, face=face)); headband(G); gloves(G); return G

def punch_bag(G, bag_x, period=1.6, fly=False):
    """Grandma (facing +X) jabs a hanging bag; with fly=True the last punch rips it off the chain."""
    frame_m = mat("bagframe", (0.2, 0.2, 0.22), 0.4, metal=1)
    box((bag_x + 0.6, -1.5, 6.2), (2.6, 0.25, 0.25), frame_m, 0.03)
    box((bag_x + 1.8, -1.5, 3.1), (0.25, 0.25, 6.2), frame_m, 0.03)
    piv = empty((bag_x, -1.5, 6.05))
    chain = box((0, 0, -0.45), (0.08, 0.08, 0.9), frame_m, 0.0, parent=piv)
    bag = empty((0, 0, 0), 0, parent=piv)
    cylz((0, 0, -2.1), 0.75, 2.4, mat("bag", (0.55, 0.1, 0.08), 0.6), 0.2, parent=bag)
    text3d("SANTA", (0, -0.77, -1.9), 0.42, (1, 1, 1), extrude=0.02).parent = bag
    def f(t):
        if fly and t > FLY_T:
            k = (t - FLY_T)
            bag.location = (2.6 * k, 1.0 * k, 3.0 * k - 0.9 * k * k)
            bag.rotation_euler.y = 2.5 * k
            pose(G, arm_l=-90, arm_r=-30)
            return
        ph = (t % period) / period
        hit = max(0.0, math.sin(ph * 2 * math.pi))
        pose(G, arm_l=-90 + 5 * (1 - hit) if ph < 0.5 else -40, arm_r=-40 if ph < 0.5 else -90 + 5 * hit)
        piv.rotation_euler.y = -0.35 * max(0.0, math.sin((ph - 0.15) * 2 * math.pi))
    UPD.append(f)
    return piv

def bag_shot(dur):
    sleepy_street(0.9)
    G = boxer_gran((-1.4, -1.5, 0.1), rot_z=90)
    punch_bag(G, 0.9, fly=True)
    badge("BOXING DAY", (0.3, 2.0, 7.4), 0.6, (1, 0.84, 0.1))
    c = cam_rig(22); cam_path(c, (-0.2, -10.2, 2.6), (0.0, -9.2, 2.7), (-0.1, -1.5, 3.1), (1.4, -1.5, 4.4), dur, shake=0.03)

def ring(z=0.9, level=0.9, crowd=True):
    sleepy_street(level)
    box((0, -1.5, z / 2), (8.0, 8.0, z), mat("ringbase", (0.12, 0.2, 0.5), 0.6), 0.05)
    box((0, -1.5, z + 0.02), (7.6, 7.6, 0.06), mat("canvas", (0.92, 0.92, 0.9), 0.8), 0.0)
    post = mat("ringpost", (0.9, 0.9, 0.92), 0.3, metal=1); rope = mat("rope", (0.9, 0.1, 0.12), 0.5)
    for x in (-3.7, 3.7):
        for y in (-5.2, 2.2): cylz((x, y, z + 1.3), 0.14, 2.6, post, 0.02)
    for h in (1.0, 1.7, 2.4):
        for y in (-5.2, 2.2): cylz((0, y, z + h), 0.05, 7.4, rope, 0.0, rot=(0, math.radians(90), 0))
        for x in (-3.7, 3.7): cylz((x, -1.5, z + h), 0.05, 7.4, rope, 0.0, rot=(math.radians(90), 0, 0))
    people = []
    if crowd:
        spots = [(-6.2, 3.6), (-3.2, 4.4), (0, 4.8), (3.2, 4.4), (6.2, 3.6), (-6.8, 0.2), (6.8, 0.2)]
        for i, (x, y) in enumerate(spots):
            P = char((x, y, 0.1), rot_z=180 + math.degrees(math.atan2(x, y - (-1.5))) * -0.6, **dict(TEEN, top=CROWD[i % len(CROWD)], face="shock"))
            people.append((P, i))
        def cheer(t):
            for P, i in people: pose(P, arm_l=-160 + 25 * math.sin(t * 8 + i), arm_r=-160 - 25 * math.sin(t * 8 + i))
        UPD.append(cheer)
    return z

# ---------- shots ----------
@shot
def H4_00(dur):   # "In this town, Boxing Day means actual boxing." — Grandma rips the SANTA punch bag off its chain
    bag_shot(dur)

@shot
def H4_07(dur):   # Huss. Huss. Huss. — loop back to the opening frame
    bag_shot(dur)

@shot
def H4_01(dur):   # "And this year, Grandma's opponent... was Santa." — Santa in the ring cracking his knuckles, Grandma in her corner
    z = ring(crowd=False)
    Sn = santa((1.4, -2.6, z), rot_z=-40, face="smug"); gloves(Sn, (0.95, 0.95, 0.95))
    G = boxer_gran((-1.6, -2.6, z), rot_z=40, face="puff")
    def f(t):
        pose(Sn, arm_l=-95 + 10 * math.sin(t * 7), arm_r=-95 - 10 * math.sin(t * 7))
        pose(G, arm_l=-100 + 6 * math.sin(t * 5), arm_r=-80 - 6 * math.sin(t * 5))
    UPD.append(f)
    c = cam_rig(24); cam_path(c, (0.2, -12.0, 5.0), (-0.1, -10.6, 4.9), (0, -2.6, 3.6), (0, -2.6, 3.7), dur, shake=0.015)

@shot
def H4_02(dur):   # "He gave her coal. Again." — in the ring: Santa holds up a lump of coal and taunts her
    z = ring(crowd=False)
    Sn = santa((1.3, -2.6, z), rot_z=-40, face="smug"); gloves(Sn, (0.95, 0.95, 0.95))
    coal = mat("coal", (0.05, 0.05, 0.06), 0.9)
    box((0, -0.2, -2.55), (0.75, 0.65, 0.65), coal, 0.22, parent=Sn['shs'][0])
    G = boxer_gran((-1.6, -2.6, z), rot_z=40, face="puff")
    def f(t):
        pose(Sn, arm_l=-150 + 10 * math.sin(t * 6), arm_r=-60 + 15 * math.sin(t * 9))
        pose(G, arm_l=-95, arm_r=-95)
        G['root'].location.z = z + 0.03 * abs(math.sin(t * 25))     # shaking with rage
    UPD.append(f)
    badge("AGAIN?!", (-1.6, -2.4, 6.0), 0.5, (1, 0.35, 0.3))
    c = cam_rig(26); cam_path(c, (0.6, -11.0, 5.0), (0.2, -9.8, 4.8), (0, -2.6, 4.0), (0, -2.6, 4.1), dur, shake=0.015)

@shot
def H4_03(dur):   # Huss. Huss. Huss. — Grandma slams her gloves together, the ring shakes, Santa gulps
    z = ring(crowd=False)
    G = boxer_gran((-1.2, -2.8, z), rot_z=20, face="smug")
    Sn = santa((2.0, -1.4, z), rot_z=-60, face="shock"); gloves(Sn, (0.95, 0.95, 0.95))
    def f(t):
        ph = (t * 1.9) % 1.0
        k = 1.0 - min(1.0, ph * 5)          # impact at the start of each beat
        pose(G, arm_l=-95 - 25 * k, arm_r=-95 - 25 * k)
        Sn['root'].location.z = z + 0.08 * k
        pose(Sn, arm_l=-150, arm_r=-150)
    UPD.append(f)
    c = cam_rig(24); cam_path(c, (-0.4, -10.5, 4.4), (-0.2, -9.2, 4.3), (0.2, -2.2, 3.6), (0.2, -2.2, 3.7), dur, shake=0.05)

@shot
def H4_04(dur):   # "Round one. The whole town was watching." — wide: crowd around the ring, fighters squared up
    z = ring(level=0.95)
    Sn = santa((1.5, -1.5, z), rot_z=-90, face="smug"); gloves(Sn, (0.95, 0.95, 0.95))
    G = boxer_gran((-1.6, -1.5, z), rot_z=90, face="smug")
    def f(t):
        b = 0.06 * abs(math.sin(t * 6))
        Sn['root'].location.z = z + b; G['root'].location.z = z + 0.06 * abs(math.sin(t * 6 + 1))
        pose(Sn, arm_l=-100, arm_r=-80); pose(G, arm_l=-85, arm_r=-100)
    UPD.append(f)
    badge("ROUND 1", (0, 3.0, 6.4), 0.55, (1, 0.84, 0.1))
    c = cam_rig(20); cam_path(c, (0, -13.0, 5.4), (0, -11.6, 5.1), (0, -0.8, 2.8), (0, -0.8, 2.9), dur, shake=0.015)

@shot
def H4_05(dur):   # "One punch. Santa flew back to the North Pole." — uppercut, Santa launched over the rooftops
    z = ring(level=0.95)
    Sn = santa((1.5, -1.5, z), rot_z=-90, face="shock"); gloves(Sn, (0.95, 0.95, 0.95))
    G = boxer_gran((-1.6, -1.5, z), rot_z=90, face="smug")
    r = Sn['root']
    def f(t):
        k = ease(t / 0.35)
        pose(G, arm_l=-90 - 80 * k, arm_r=-40)
        if t > 0.3:
            u = t - 0.3
            r.location = (1.5 + 2.5 * u, -1.5 + 4.0 * u, z + 6.0 * u - 1.2 * u * u)
            r.rotation_euler = (0, 2.5 * u, -math.pi / 2 + 1.5 * u)
            pose(Sn, arm_l=-170, arm_r=-170, legs=30 * math.sin(t * 10))
        else:
            pose(Sn, arm_l=-100, arm_r=-80)
    UPD.append(f)
    c = cam_rig(22)
    cam_path(c, (0.0, -13.0, 4.6), (0.2, -12.0, 4.2), (0, -1.5, 3.4), (4.5, 4.0, 8.0), dur, shake=0.03)

@shot
def H4_06(dur):   # "Next year, she's getting a sweater." — Grandma alone in the ring, gloves on, sipping tea
    z = ring(level=0.95)
    G = char((0, -1.5, z), rot_z=0, **dict(GRANNY, face="smug")); headband(G); tea(G)
    gm = mat("glove85", GLOVE, 0.45); sph((0, -0.05, -2.0), 0.42, gm, parent=G['shs'][1])
    def sip(t): pose(G, arm_l=-120 - 15 * (0.5 - 0.5 * math.cos(t * 2.2)), arm_r=-160)
    UPD.append(sip)
    c = cam_rig(26); cam_path(c, (0.4, -9.5, 4.6), (0.3, -8.5, 4.5), (0, -1.5, 3.4), (0, -1.5, 3.5), dur, shake=0.01)
