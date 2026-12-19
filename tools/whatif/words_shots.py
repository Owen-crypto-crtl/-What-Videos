# In This Town: YOU ONLY GET 10,000 WORDS FOR YOUR WHOLE LIFE (19 Dec, format v2 7-beat story, ~55 s).
# Mayor spent his on one speech; babies are "millionaires"; Grandma has 3 left and won't say what for.
# Narrator has 41 left and wants to ask Mia to the dance: silent dinner, the sneeze, practising in the mirror.
# The whole school watches; Mia says nothing... Grandma spends her last 3: "Say yes, Mia." Mia: "Yes." (9,999 left)
# Flip: Mia had never said a word in her life — she was saving them for him.
import math, random
import bpy
from kit2 import *
import toy
from patrick_shots import room, text3d, S, ME, GRAN, CROWD
from snow_shots import town
from gta_shots import couch, arms, sit, person
from reflect_shots import mirror
from pay_shots import poof

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn

NAR = dict(ME, face="happy")
MIA = dict(skin="tan", top=(0.95, 0.42, 0.62), pants=(0.2, 0.2, 0.3), hair="long", hair_col=(0.22, 0.13, 0.08), face="smile", hood=False, scale=S)
GRANNY = dict(GRAN, face="happy")
MAYOR = dict(skin="light", top=(0.22, 0.24, 0.32), pants=(0.18, 0.18, 0.24), hair="fade", hair_col=(0.7, 0.7, 0.72), face="happy", hood=False, scale=S * 1.08)
GOLD, RED_, ORANGE, GREEN = (1, 0.84, 0.1), (1, 0.3, 0.25), (1, 0.6, 0.2), (0.4, 1, 0.5)

def wbadge(text, loc, size=0.42, col=GOLD):
    """floating word counter: dark pill with a little speech-bubble tail + big number."""
    r = empty(loc); o = text3d(text, (0, -0.09, 0), size, col, extrude=0.01); o.parent = r
    bpy.context.view_layer.update(); w = o.dimensions.x + size * 1.3
    m = mat("wbadge", (0.08, 0.08, 0.11), 0.4)
    box((0, 0, 0), (w, 0.14, size * 1.7), m, min(0.28, size * 0.7), parent=r)
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=size * 0.35, depth=0.1, location=(-w * 0.25, 0, -size * 1.0), rotation=(math.radians(90), 0, math.radians(180)))
    tl = bpy.context.object; tl.data.materials.append(m); tl.parent = r
    def f(t): r.location.z = loc[2] + 0.05 * math.sin(t * 2.2 + loc[0])
    UPD.append(f); return r

def over(P, dz=0.75):
    r = P['root']; return (r.location.x, r.location.y - 0.3, r.location.z + 5.6 * r.scale.z + dz)

def wseq(loc, seq, size=0.42):
    """counter that changes value: seq = [(t_from, text, col)]; a small pop on each change."""
    bs = [(t0, wbadge(tx, loc, size, col)) for t0, tx, col in seq]
    def f(t):
        act = max([i for i, (t0, _) in enumerate(bs) if t >= t0] or [None]) if any(t >= t0 for t0, _ in bs) else None
        for i, (t0, b) in enumerate(bs):
            if i == act:
                a = t - t0; k = 1.0 + (0.3 * math.exp(-a * 8) * math.cos(a * 25) if a < 0.6 else 0)
                b.location.x, b.location.y = loc[0], loc[1]; b.scale = (k, k, k)
            else: b.location.x, b.location.y = 999, 999
    UPD.append(f); return bs

def hall(seed=1):
    """school dance hall: dark purple walls, SCHOOL DANCE sign, disco ball, colour-cycling lights."""
    room(w=16, d=12, h=8, wall=(0.28, 0.18, 0.38), window=False)
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.data.energy *= 0.35
    text3d("SCHOOL DANCE", (0, 5.85, 6.0), 1.0, (1, 0.4, 0.75), extrude=0.03)
    for o in bpy.data.objects:
        if o.name.startswith("Text") and o.location.z > 5.5:
            for sl in o.material_slots: sl.material = mat("neon", (1, 0.35, 0.75), 0.3, emit=4)
    db = sph((0, 0, 7.0), 0.55, mat("disco", (0.9, 0.9, 0.95), 0.05, metal=1))
    cols = [(1, 0.3, 0.7), (0.3, 0.5, 1), (1, 0.85, 0.2), (0.3, 1, 0.6)]; Ls = []
    for i, (x, y) in enumerate(((-5, 0), (5, 0), (-2, -4), (2, -4))):
        bpy.ops.object.light_add(type='POINT', location=(x, y, 6.5)); L = bpy.context.object; L.data.energy = 520; Ls.append(L)
    def f(t):
        db.rotation_euler.z = t * 0.8
        for i, L in enumerate(Ls):
            c = cols[(i + int(t * 2.0)) % 4]; L.data.color = c
    UPD.append(f)

def kids_circle(n=10, r=5.0, cx=0, cy=0.5, seed=3, face="happy", gap=(215, 325)):
    rnd = random.Random(seed); out = []
    for i in range(n):
        a = math.radians(rnd.uniform(0, 360)) if False else math.radians(gap[1] + i * (360 - (gap[1] - gap[0])) / max(1, n - 1))
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        rz = math.degrees(math.atan2(cy - y, cx - x)) + 90
        P = char((x, y, 0.1), rot_z=rz, **person(rnd.randrange(999), face)); idle(P, sway=0.5); out.append(P)
    return out

# ---------- shots ----------
@shot
def WD_00(dur):   # the rule: a town square where everyone has a floating word counter
    town(seed=3, n=4, trees=False)
    spots = [(-2.6, -1.0, "9,812", GOLD), (0.2, -2.4, "27", RED_), (2.8, -0.6, "4,005", ORANGE), (-0.6, 1.8, "6,140", GOLD)]
    for i, (x, y, txt, col) in enumerate(spots):
        P = char((x, y, 0.1), rot_z=[15, 0, -15, 5][i], **person(70 + i, ["happy", "sad", "smug", "happy"][i])); idle(P, sway=0.5, talk=(i != 1))
        wbadge(txt, over(P), 0.4, col)
    c = cam_rig(24); cam_path(c, (0.2, -11.0, 3.2), (0.1, -9.4, 3.4), (0, -0.5, 3.4), (0, -0.6, 3.5), dur, shake=0.012)

@shot
def WD_01(dur):   # the mayor spent his on one speech; now he just waves (0 WORDS)
    town(seed=5, n=4, trees=False)
    box((0, 0.6, 0.8), (1.6, 1.0, 1.6), mat("podium", (0.45, 0.28, 0.15), 0.6), 0.05)
    M = char((0, 1.4, 0.1), rot_z=0, **MAYOR); idle(M, wave=True)
    box((0.35, 0.83, 3.2), (0.35, 0.05, 2.2), mat("sash", (0.85, 0.08, 0.1), 0.5), 0.02, rot=(0, math.radians(35), 0))
    wbadge("0 WORDS", over(M), 0.42, RED_)
    for i, (x, y) in enumerate(((-4.0, -1.2), (-3.0, -2.6), (3.0, -2.6), (4.0, -1.2))):
        P = char((x, y, 0.1), rot_z=(150 if x < 0 else 210), **person(80 + i)); idle(P, sway=0.4)
    c = cam_rig(26); cam_path(c, (0.3, -10.5, 4.6), (0.2, -9.4, 4.6), (0, 1, 3.4), (0, 1, 3.5), dur, shake=0.01)

@shot
def WD_02(dur):   # babies don't talk till two: basically millionaires (10,000 each, gold)
    room(w=12, d=10, h=7, wall=(0.98, 0.9, 0.75), window=False)
    box((0, -0.2, 0.08), (7.0, 3.2, 0.06), mat("rug", (0.55, 0.75, 0.95), 0.9), 0.02)
    for i, x in enumerate((-2.2, 0, 2.2)):
        B = char((x, 0, 0.12), rot_z=0, **dict(person(90 + i, ["smug", "happy", "smug"][i], scale=S * 0.5), hair="fade"))
        sit(B); idle(B, sway=0.8)
        wbadge("10,000", (x, -0.3, 3.0), 0.38, GOLD)
    bm = mat("bottle", (0.95, 0.95, 1.0), 0.2)
    cylz((2.9, -0.6, 0.45), 0.18, 0.7, bm, 0.05)
    c = cam_rig(24); cam_path(c, (0.2, -5.6, 2.0), (0.1, -4.8, 2.0), (0, 0, 1.6), (0, 0, 1.7), dur, shake=0.01)

@shot
def WD_03(dur):   # Grandma: 3 words left, won't say what they're for (finger to lips)
    town(seed=7, n=3, trees=False)
    box((0, 0.4, 0.6), (3.2, 1.2, 0.3), mat("bench", (0.5, 0.32, 0.18), 0.7), 0.05)
    G = char((0, 0.4, 0.45), rot_z=0, **dict(GRANNY, face="smug")); sit(G)
    def f(t): arms(G, -10, -150 + 4 * math.sin(t * 2))
    UPD.append(f)
    wbadge("3 WORDS", over(G, 0.5), 0.45, GOLD)
    c = cam_rig(28); cam_path(c, (0.3, -8.2, 2.6), (0.2, -7.0, 2.6), (0, 0.4, 2.4), (0, 0.4, 2.5), dur, shake=0.008)

@shot
def WD_04(dur):   # "Me? I talk a lot. I've got 41 words left."
    town(seed=9, n=4, trees=False)
    N = char((0, -1.0, 0.1), rot_z=0, **dict(NAR, face="smug")); idle(N, sway=0.5, talk=True)
    wbadge("41", over(N), 0.5, ORANGE)
    c = cam_rig(28); cam_path(c, (0.2, -8.4, 2.8), (0.1, -7.2, 2.9), (0, -1, 3.0), (0, -1, 3.1), dur, shake=0.01)

@shot
def WD_05(dur):   # "Tomorrow I'm asking Mia to the dance." — he watches Mia across the street; a DANCE poster
    town(seed=11, n=4, trees=False)
    N = char((-2.4, -2.6, 0.1), rot_z=-40, **dict(NAR, face="happy")); idle(N, sway=0.3)
    Mi = char((2.6, 1.4, 0.1), rot_z=200, **MIA); idle(Mi, sway=0.4)
    pb = empty((0.6, 5.8, 3.2)); box((0, 0, 0), (2.4, 0.1, 3.0), mat("poster", (0.3, 0.15, 0.5), 0.6), 0.04, parent=pb)
    o = text3d("DANCE", (0, -0.08, 0.6), 0.55, (1, 0.4, 0.75), extrude=0.01); o.parent = pb
    o2 = text3d("FRIDAY", (0, -0.08, -0.4), 0.4, (1, 1, 1), extrude=0.01); o2.parent = pb
    hm = mat("heart", (1, 0.15, 0.3), 0.3, emit=2.0); hr = empty((-2.4, -2.9, 4.4))
    for sx in (-0.2, 0.2): sph((sx, 0, 0.1), 0.24, hm, parent=hr)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.38, depth=0.5, location=(0, 0, -0.18), rotation=(math.radians(180), 0, math.radians(45)))
    cn = bpy.context.object; cn.data.materials.append(hm); cn.parent = hr; cn.scale = (1, 0.45, 1)
    def fh(t): s = 1 + 0.12 * abs(math.sin(t * 5)); hr.scale = (s, s, s)
    UPD.append(fh)
    c = cam_rig(24); cam_path(c, (-4.4, -10.0, 2.8), (-3.6, -9.2, 3.0), (0, 0, 2.8), (0.3, 0, 2.9), dur, shake=0.012)

@shot
def WD_06(dur):   # DAY 1: family dinner, everyone talking, he sits silent with a hand over his mouth
    room(w=12, d=10, h=7, wall=(0.9, 0.85, 0.75), window=False)
    box((0, 0.6, 1.4), (5.0, 2.0, 0.15), mat("table", (0.45, 0.3, 0.18), 0.6), 0.03)
    for lx, ly in ((-2.2, -0.2), (2.2, -0.2), (-2.2, 1.4), (2.2, 1.4)): cylz((lx, ly, 0.7), 0.1, 1.4, mat("table", (0.45, 0.3, 0.18), 0.6), 0)
    for k in range(4): cylz((-1.8 + k * 1.2, 0.3, 1.52), 0.35, 0.06, mat("plate", (1, 1, 1), 0.3), 0.01)
    fam = [(-2.0, 2.0, 180, dict(person(101, "happy", S * 1.05))), (0.0, 2.1, 180, dict(person(102, "smile", S * 1.05))), (2.0, 2.0, 180, dict(person(103, "smug", S * 0.8)))]
    for x, y, rz, d in fam:
        P = char((x, y, -0.2), rot_z=rz + 180, **d); idle(P, sway=0.6, talk=True)
    N = char((0.0, -1.0, -0.2), rot_z=0, **dict(NAR, face="sad"))
    def f(t): arms(N, -150, -8)
    UPD.append(f)
    wbadge("41", over(N, 0.35), 0.45, ORANGE)
    c = cam_rig(26); cam_path(c, (0.3, -8.0, 3.2), (0.2, -7.0, 3.1), (0, 0.4, 2.4), (0, 0.4, 2.5), dur, shake=0.01)

@shot
def WD_07(dur):   # DAY 2: his friend sneezes (lurches forward), he slaps a hand over his mouth
    town(seed=13, n=3, trees=False)
    Fr = char((1.4, -0.6, 0.1), rot_z=-30, **person(111, "closed"))
    N = char((-1.4, -0.8, 0.1), rot_z=30, **dict(NAR, face="shock"))
    ts = dur * 0.35
    def f(t):
        a = t - ts; Fr['root'].rotation_euler.x = math.radians(25 * math.exp(-a * 6) if a > 0 else -6 * min(1, t / ts))
        arms(N, -150 if t > ts + 0.25 else -8, -8)
    UPD.append(f)
    poof((1.2, -1.6, 3.0), ts)
    wbadge("41", over(N, 0.45), 0.45, ORANGE)
    c = cam_rig(28); cam_path(c, (0.0, -8.0, 2.8), (0.0, -7.2, 2.9), (0, -0.7, 2.8), (0, -0.7, 2.9), dur, shake=0.015)

@shot
def WD_08(dur):   # DAY 3: practising in the mirror, in his head (we see him over his shoulder + reflection)
    room(w=10, d=8, h=7, wall=(0.8, 0.88, 0.92), window=False)
    mirror((0, 3.85, 1.4), w=3.0, h=3.6)
    box((0, 3.3, 1.0), (2.8, 1.2, 0.2), mat("sink", (0.95, 0.95, 0.97), 0.2), 0.08)
    N = char((0, 1.6, 0.1), rot_z=180, **dict(NAR, face="smug"))
    def f(t): arms(N, -8, -60 + 25 * math.sin(t * 3))
    UPD.append(f)
    c = cam_rig(26); cam_path(c, (1.4, -3.2, 3.4), (1.1, -2.6, 3.4), (0, 3.8, 3.0), (0, 3.8, 3.0), dur, shake=0.008)

@shot
def WD_09(dur):   # dance night: the whole school watching (circle of kids, disco)
    hall()
    kids_circle(11, 5.2, 0, 0.6, seed=4, face="happy", gap=(215, 325))
    N = char((0, -2.6, 0.1), rot_z=180, **dict(NAR, face="happy")); idle(N, sway=0.3)
    Mi = char((0, 2.4, 0.1), rot_z=0, **MIA); idle(Mi, sway=0.4)
    c = cam_rig(18); cam_path(c, (0, -5.6, 5.6), (0, -5.3, 4.8), (0, 0.8, 2.4), (0, 0.8, 2.4), dur, shake=0.01)

@shot
def WD_10(dur):   # he walks up to Mia
    hall()
    kids_circle(9, 5.2, 0, 0.6, seed=5, face="shock", gap=(215, 325))
    N = char((0, -3.0, 0.1), rot_z=180, **dict(NAR, face="happy")); walk(N, [(0, -3.0, 0.1), (0, 0.9, 0.1)], speed=2.2, face_end=180)
    Mi = char((0, 2.4, 0.1), rot_z=0, **MIA); idle(Mi, sway=0.3)
    c = cam_rig(26); cam_path(c, (0.6, -8.5, 3.2), (0.4, -5.8, 3.2), (0, 0.5, 2.8), (0, 1.4, 2.8), dur, shake=0.012)

@shot
def WD_11(dur):   # "Mia. Will you go to the dance with me?" — his counter drops 41 -> 32 as he asks
    hall()
    N = char((-1.2, 0.2, 0.1), rot_z=68, **dict(NAR, face="happy")); idle(N, sway=0.2, talk=True)
    Mi = char((1.3, 0.4, 0.1), rot_z=-68, **MIA); idle(Mi, sway=0.2)
    wseq(over(N, 0.45), [(0.0, "41", ORANGE), (dur * 0.85, "32", ORANGE)], 0.45)
    c = cam_rig(28); cam_path(c, (0.0, -7.2, 3.0), (0.0, -6.4, 3.0), (0, 0.3, 2.9), (0, 0.3, 2.9), dur, shake=0.008)

@shot
def WD_12(dur):   # she didn't say anything — silence, the crowd leans in
    hall()
    kids_circle(9, 4.4, 0, 0.6, seed=6, face="shock", gap=(215, 325))
    N = char((-1.2, 0.2, 0.1), rot_z=68, **dict(NAR, face="sad")); idle(N, sway=0.1)
    Mi = char((1.3, 0.4, 0.1), rot_z=-68, **MIA)
    wbadge("32", over(N, 0.45), 0.45, ORANGE)
    c = cam_rig(26); cam_path(c, (1.2, -9.0, 4.4), (0.6, -7.0, 3.6), (0.4, 0.4, 2.6), (0.6, 0.4, 2.7), dur, shake=0.006)

@shot
def WD_13(dur):   # then Grandma stood up (she's a chaperone by the punch bowl)
    hall()
    box((3.0, 3.6, 1.0), (3.0, 1.2, 2.0), mat("punchtable", (0.95, 0.95, 0.95), 0.5), 0.04)
    sph((3.0, 3.6, 2.3), 0.5, mat("punch", (0.9, 0.15, 0.3), 0.1), scale=(1, 1, 0.6))
    G = char((1.4, 3.0, 0.1), rot_z=-10, **dict(GRANNY, face="smug"))
    def f(t): k = ease(t / 0.8); G['root'].location.z = -0.5 + 0.6 * k; G['root'].scale = (S * (0.92 + 0.08 * k),) * 3
    UPD.append(f)
    wbadge("3 WORDS", (1.4, 2.6, 3.9), 0.42, GOLD)
    c = cam_rig(26); cam_path(c, (0.6, -4.8, 2.2), (0.8, -4.2, 2.4), (1.4, 3.0, 2.4), (1.4, 3.0, 2.8), dur, shake=0.01)

@shot
def WD_14(dur):   # Grandma: "Say yes, Mia." — her counter 3 -> 0
    hall()
    G = char((0, 1.0, 0.1), rot_z=0, **dict(GRANNY, face="smug")); idle(G, sway=0.2, talk=True)
    def f(t): arms(G, -8, -90 + 6 * math.sin(t * 4))
    UPD.append(f)
    wseq(over(G, 0.45), [(0.0, "3", GOLD), (dur * 0.35, "2", GOLD), (dur * 0.55, "1", GOLD), (dur * 0.75, "0", RED_)], 0.5)
    c = cam_rig(28); cam_path(c, (0.2, -6.6, 2.9), (0.1, -5.8, 2.9), (0, 1, 2.9), (0, 1, 3.0), dur, shake=0.008)

@shot
def WD_15(dur):   # Mia: "Yes." — her counter appears for the first time: 9,999
    hall()
    Mi = char((0, 0.6, 0.1), rot_z=0, **dict(MIA, face="happy")); idle(Mi, sway=0.2)
    wseq(over(Mi, 0.45), [(dur * 0.45, "9,999", GREEN)], 0.5)
    poof(over(Mi, 0.45), dur * 0.42)
    c = cam_rig(30); cam_path(c, (0.1, -6.0, 2.8), (0.0, -5.4, 2.9), (0, 0.6, 2.9), (0, 0.6, 3.1), dur, shake=0.006)

@shot
def WD_16(dur):   # "Mia had never said a word in her life." — crowd gasps; push in on her 9,999
    hall()
    kids_circle(9, 4.6, 0, 0.6, seed=7, face="shock", gap=(215, 325))
    N = char((-1.2, 0.2, 0.1), rot_z=68, **dict(NAR, face="shock")); idle(N, sway=0.1)
    Mi = char((1.3, 0.4, 0.1), rot_z=-68, **dict(MIA, face="happy")); idle(Mi, sway=0.2)
    wbadge("9,999", over(Mi, 0.45), 0.5, GREEN); wbadge("32", over(N, 0.45), 0.45, ORANGE)
    c = cam_rig(26); cam_path(c, (0.4, -9.0, 3.6), (1.0, -5.2, 3.6), (0.6, 0.4, 3.0), (1.3, 0.4, 3.6), dur, shake=0.008)

@shot
def WD_17(dur):   # "She was saving them... for me." — they dance under the disco ball, hearts
    hall()
    kids_circle(10, 5.0, 0, 0.6, seed=8, face="happy", gap=(215, 325))
    N = char((-0.7, 0.4, 0.1), rot_z=60, **dict(NAR, face="happy")); Mi = char((0.7, 0.5, 0.1), rot_z=-60, **dict(MIA, face="happy"))
    def f(t):
        for P, ph in ((N, 0), (Mi, 1.5)):
            P['root'].location.z = 0.1 + 0.08 * abs(math.sin(t * 4 + ph)); arms(P, -120 + 20 * math.sin(t * 4 + ph), -30)
    UPD.append(f)
    hm = mat("heart", (1, 0.15, 0.3), 0.3, emit=2.5)
    for k in range(4):
        hr = empty((0, 0, 0))
        for sx in (-0.15, 0.15): sph((sx, 0, 0.08), 0.17, hm, parent=hr)
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.27, depth=0.36, location=(0, 0, -0.13), rotation=(math.radians(180), 0, math.radians(45)))
        cn = bpy.context.object; cn.data.materials.append(hm); cn.parent = hr; cn.scale = (1, 0.45, 1)
        def fh(t, hr=hr, k=k): u = (t * 0.45 + k * 0.25) % 1.0; hr.location = (-0.8 + 0.5 * k, 0.2, 3.4 + 2.5 * u); s = 1 - 0.6 * u; hr.scale = (s, s, s)
        UPD.append(fh)
    c = cam_rig(26); cam_path(c, (0, -8.6, 3.0), (0, -7.4, 3.6), (0, 0.4, 3.0), (0, 0.4, 3.4), dur, shake=0.008)
