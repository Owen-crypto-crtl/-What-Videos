# In This Town: YOU PAY WITH YOUR SECRETS (30 Dec, English side of EXP-001). One purple shop with a readable price board.
import math
import bpy
from kit2 import *
import toy
from patrick_shots import room, text3d, S, ME, CROWD
from huss2_shots import GRANNY, TEEN
from words_shots import MIA
from santa_shots import MAYOR, badge
from height_shots import poof

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn
KID = dict(ME, face="sad")
KEEP = dict(skin="tan", top=(1.0, 0.55, 0.1), pants=(0.15, 0.15, 0.2), hair="fade", hood=False, scale=S)
GOLD = (1, 0.84, 0.1)

def shop(face="happy", keeper=True):
    room(w=15, d=12, h=8.4, wall=(0.5, 0.36, 0.75), floor=((0.2, 0.55, 0.55), (0.25, 0.62, 0.6)), window=False)
    box((0, 1.6, 0.95), (8.6, 1.6, 1.9), mat("counterp", (0.12, 0.5, 0.52), 0.5), 0.06); box((0, 1.6, 1.95), (9.0, 1.9, 0.16), mat("ctop", (0.95, 0.85, 0.65), 0.4), 0.04)
    box((0, 5.72, 6.1), (8.6, 0.16, 3.5), mat("boardw", (0.97, 0.95, 0.88), 0.7), 0.06)
    for i, (a, b, n) in enumerate((("CANDY", "SMALL SECRET", 1), ("PHONE", "BIG SECRET", 2), ("CAR", "HUGE SECRET", 3))):
        text3d(a, (-2.6, 5.6, 7.2 - i * 1.08), 0.72, (0.1, 0.08, 0.2), extrude=0.02); text3d(b, (1.5, 5.6, 7.2 - i * 1.08), 0.62, (0.85, 0.08, 0.15), extrude=0.02)
    for i, x in enumerate((-3.6, -2.9, 3.0, 3.7)): cylz((x, 1.9, 2.4), 0.26, 0.7, mat("jar%d" % i, CROWD[i], 0.2), 0.08)
    if keeper: return char((0, 3.3, 0.1), rot_z=0, **dict(KEEP, face=face))

def crowd(face="shock", n=4, y=-1.2):
    out = []
    for i, x in enumerate((-4.6, 4.6, -5.6, 5.6)[:n]):
        P = char((x, y - 1.2 * (i // 2), 0.1), rot_z=150 if x < 0 else -150, **dict(TEEN, top=CROWD[i], face=face)); idle(P, t0=i * 0.3); out.append(P)
    return out

def whisper(dur, push=False):
    """Grandma leans over the counter, hand at her mouth; the shopkeeper leans in and freezes."""
    C = shop("shock"); G = char((-1.15, 0.45, 0.1), rot_z=120, **dict(GRANNY, face="smug"))
    G['root'].location.z = 0.5; box((-1.2, 0.3, 0.25), (1.8, 1.5, 0.5), mat("stool", (0.75, 0.2, 0.25), 0.6), 0.05)
    def f(t):
        G['root'].rotation_euler.x = math.radians(10 + 2 * math.sin(t * 5)); pose(G, arm_l=-20, arm_r=-125 + 6 * math.sin(t * 6))
        C['root'].rotation_euler.x = math.radians(10); C['root'].location.x = 0.35 + 0.025 * math.sin(t * 34); pose(C, arm_l=-150, arm_r=-150)
    UPD.append(f)
    c = cam_rig(30); a = (1.1, -7.6, 4.2); b = (0.5, -5.8, 4.2) if push else (1.0, -6.7, 4.2)
    cam_path(c, a, b, (0, 2.5, 4.0), (0, 2.5, 4.1), dur, shake=0.01)

@shot
def SE_00(dur): whisper(dur)
@shot
def SE_06(dur): whisper(dur, True)

@shot
def SE_01(dur):   # the kid pays for candy: hides behind a teddy, the shop laughs
    shop("happy"); crowd("happy", 2, -0.2)
    K = char((0, -1.0, 0.1), rot_z=0, **KID); T = empty((0.95, -1.9, 2.3)); br = mat("teddy", (0.6, 0.36, 0.16), 0.95)
    sph((0, 0, 0), 0.42, br, parent=T); sph((0, -0.05, 0.6), 0.33, br, parent=T); sph((0, -0.34, 0.54), 0.13, mat("teddyl", (0.85, 0.65, 0.4), 0.9), parent=T)
    for s in (-1, 1): sph((s * 0.26, 0, 0.88), 0.13, br, parent=T); sph((s * 0.4, -0.1, 0.12), 0.16, br, parent=T); sph((s * 0.22, -0.12, -0.42), 0.18, br, parent=T); sph((s * 0.12, -0.33, 0.68), 0.045, mat("ink", (0.01, 0.01, 0.01), 0.3), parent=T)
    def f(t):
        k = ease((t - dur * 0.45) / 0.35); T.location = (1.0 - 0.15 * k, -1.8, 1.4 + 0.75 * k); T.rotation_euler.z = 0.2 * math.sin(t * 5); pose(K, arm_l=-60 * k, arm_r=-85 * k - 10)
        K['root'].rotation_euler.z = 0.1 * math.sin(t * 4)
    UPD.append(f); c = cam_rig(28); cam_path(c, (0.6, -7.6, 3.9), (0.3, -6.4, 3.8), (0, 0, 3.7), (0, 0, 3.6), dur, shake=0.01)

@shot
def SE_02(dur):   # Mia grabs the phone while water rises through the shop
    shop("shock"); M = char((0, -0.7, 0.1), rot_z=0, **dict(MIA, face="shock"))
    P = box((0, 0, 0), (0.5, 0.1, 0.9), mat("phoneb", (0.03, 0.03, 0.05), 0.2), 0.04, parent=M['shs'][1]); P.location = (0, -0.1, -2.3)
    w = box((0, -2, 0), (14.6, 15, 0.1), mat("flood", (0.1, 0.5, 0.95), 0.08), 0)
    ducks = [(sph((x, y, 0), 0.32, mat("duck", (1, 0.85, 0.1), 0.35)), sph((x, y, 0), 0.2, mat("duck", (1, 0.85, 0.1), 0.35)), x, y) for x, y in ((-2.1, -2.4), (2.2, -1.9), (3.4, -3.0))]
    def f(t):
        z = 0.1 + 1.75 * ease((t - dur * 0.45) / (dur * 0.4)); w.location.z = z + 0.05 * math.sin(t * 6)
        for i, (a, b, x, y) in enumerate(ducks): q = z + 0.2 + 0.08 * math.sin(t * 6 + i); a.location.z = q; b.location = (x + 0.12, y - 0.1, q + 0.38)
        pose(M, arm_l=-150 + 12 * math.sin(t * 9), arm_r=-165)
    UPD.append(f); c = cam_rig(27); cam_path(c, (-0.9, -8.0, 4.4), (-0.4, -6.9, 4.4), (0, 0, 3.6), (0, 0, 3.8), dur, shake=0.012)

@shot
def SE_03(dur):   # the mayor's hair flies off, a red car waits behind him
    shop("happy"); crowd("shock", 2, 0.0); t0 = dur * 0.72
    M = char((0, -1.0, 0.1), rot_z=0, **dict(MAYOR, hair="none", face="shock"))
    W = empty((0, 0, 0), parent=M['root']); hm = mat("wig", (0.35, 0.18, 0.07), 0.8)
    for x, y, z, r in ((0, 0.05, 5.35, 0.55), (-0.4, -0.15, 5.3, 0.3), (0.4, -0.15, 5.3, 0.3), (0, -0.4, 5.42, 0.32), (0, 0.4, 5.15, 0.42)): sph((x, y, z), r, hm, parent=W)
    sph((0.18, -0.35, 5.2), 0.09, mat("shine", (1, 1, 1), 0.1, emit=3), parent=M['root'], scale=(1, 1, 0.4))
    def f(t):
        a = max(0, t - t0); W.location = (0.9 * a, -0.4 * a, 5.0 * a - 5.0 * a * a); W.rotation_euler = (0, 2.2 * a, 3 * a)
        pose(M, arm_l=-20 - 150 * ease((a - 0.1) / 0.2), arm_r=-20 - 150 * ease((a - 0.1) / 0.2)); M['root'].rotation_euler.z = 0.05 * math.sin(t * 4)
    UPD.append(f); poof((0, -1.2, 5.4), t0, n=8, seed=4, size=0.6)
    c = cam_rig(28); cam_path(c, (0.5, -7.6, 4.6), (0.2, -6.0, 4.8), (0, 0, 4.2), (0, 0, 4.7), dur, shake=0.01)

@shot
def SE_04(dur):   # quiet: over the counter, Grandma walks up, everyone holds their breath
    shop("smug"); crowd("shock", 2, 0.6)
    G = char((0, -5, 0.1), rot_z=180, **dict(GRANNY, face="smug")); walk(G, [(0, -4.6, 0.1), (0, -0.4, 0.1)], speed=2.6)
    c = cam_rig(26); cam_path(c, (1.6, -9.0, 4.6), (1.0, -7.0, 4.4), (0, 1, 3.3), (0, 1.5, 3.5), dur, shake=0.004)

@shot
def SE_05(dur):   # Grandma behind the counter in a crown, the town throws its keys at her
    shop(keeper=False); G = char((0, 3.3, 0.5), rot_z=0, **dict(GRANNY, face="smug")); r = G['root']; g = mat("gold", (1.0, 0.7, 0.1), 0.25, metal=0.6)
    cylz((0, 0, 5.55), 0.62, 0.3, g, 0.02, parent=r)
    for i in range(7): a = i / 7 * 2 * math.pi; sph((0.55 * math.sin(a), 0.55 * math.cos(a), 5.85), 0.13, g, parent=r)
    badge("GRANDMA'S TOWN", (0, 1.0, 1.05), 0.55, GOLD)
    for i, x in enumerate((-3.0, 3.0, -4.6, 4.6)):
        P = char((x, -0.6 - 0.9 * (i // 2), 0.1), rot_z=180 - x * 5, **dict(TEEN if i else dict(MAYOR, hair="none"), top=CROWD[i], face="shock")); UPD.append(lambda t, P=P, i=i: (pose(P, arm_l=-168 + 8 * math.sin(t * 8 + i), arm_r=-168 - 8 * math.sin(t * 8 + i)), setattr(P['root'].rotation_euler, 'x', math.radians(-14 + 12 * math.sin(t * 5 + i)))))
    UPD.append(lambda t: pose(G, arm_l=-25, arm_r=-150 + 14 * math.sin(t * 7)))
    c = cam_rig(31); cam_path(c, (0.8, -8.6, 4.4), (0.3, -6.6, 4.5), (0, 3, 3.6), (0, 3, 3.9), dur, shake=0.02)
