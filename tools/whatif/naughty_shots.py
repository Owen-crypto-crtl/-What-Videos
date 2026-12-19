# In This Town: "Santa's naughty list goes up on a billboard" (Christmas Eve, 19 Dec overnight). ~22 s, twist ending.
# Mayor #1 six years running; brother for eating Santa's cookies; me #2 this year... #1? SANTA. For breaking into everyone's house.
import math, random
from kit2 import *
from patrick_shots import text3d, S, ME, CROWD
from santa_shots import santa, MAYOR, BRO, present
from snow_shots import town, xmas_tree
from gta_shots import arms

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn

NAR = dict(ME, face="shock")

def billboard(loc, rows, title="NAUGHTY LIST", flash_row=None, t_flash=0.0):
    """big street billboard: red header, white board, numbered rows (list of str)."""
    b = empty(loc)
    for sx in (-4.2, 4.2): cylz((sx, 0.3, -4.6), 0.25, 9.2, mat("iron", (0.1, 0.1, 0.12), 0.4, metal=0.6), 0, parent=b)
    box((0, 0, 0), (10.4, 0.35, 6.4), mat("bbframe", (0.08, 0.08, 0.1), 0.4), 0.1, parent=b)
    box((0, -0.2, 2.35), (10.0, 0.1, 1.4), mat("bbhead", (0.85, 0.08, 0.1), 0.5, emit=0.4), 0.02, parent=b)
    box((0, -0.2, -0.75), (10.0, 0.1, 4.6), mat("bbbody", (1, 1, 1), 0.5, emit=0.35), 0.02, parent=b)
    t = text3d(title, (0, -0.3, 2.35), 0.95, (1, 1, 1), extrude=0.02); t.parent = b
    objs = []
    for i, row in enumerate(rows):
        z = 0.85 - i * 1.05
        o = text3d(f"#{i + 1}  {row}", (0, -0.3, z), 0.72, (0.1, 0.1, 0.12) if i != flash_row else (0.85, 0.08, 0.1), extrude=0.02); o.parent = b; objs.append(o)
    if flash_row is not None:
        o = objs[flash_row]; o.hide_render = True
        def f(t): o.hide_render = t < t_flash
        UPD.append(f)
    return b

ROWS_FULL = ["SANTA", "ME", "MAYOR", "MY BROTHER"]
ROWS_OLD = ["MAYOR", "MY BROTHER", "MR. JENKINS", "THE DOG"]

def snow_town():
    town(seed=5, n=4)
    for x in (-13, 13): xmas_tree((x, 3, 0.1), 1.1, int(abs(x)))

@shot
def NL_00(dur):   # COLD OPEN: the billboard, town gathered under it, gasping (row #1 hidden — "?")
    snow_town(); billboard((0, 4.0, 8.2), ["?", "ME", "MAYOR", "MY BROTHER"])
    crowd = []
    for i, x in enumerate((-4.5, -2.7, -0.9, 0.9, 2.7, 4.5)):
        P = char((x, -1.5 + 0.5 * (i % 2), 0.1), rot_z=180, **dict(skin=["light", "tan", "brown", "dark"][i % 4], top=CROWD[i], pants=(0.15, 0.2, 0.4), hair="fade", face="shock", hood=False, scale=S)); crowd.append((P, i))
    def point(t):
        for P, i in crowd: arms(P, -10, -120 + 10 * math.sin(t * 5 + i))
    UPD.append(point)
    c = cam_rig(22); cam_path(c, (0.3, -13.0, 1.2), (0.2, -11.5, 1.3), (0, 3.0, 6.0), (0, 3.0, 6.4), dur, shake=0.012)

@shot
def NL_01(dur):   # "The mayor's been number one for six years." — old list, mayor proudly in front of it
    snow_town(); billboard((0, 4.0, 6.4), ROWS_OLD)
    M = char((1.8, -1.0, 0.1), rot_z=-10, **MAYOR); idle(M, talk=True)
    box((0, 3.75, 10.4), (7.4, 0.15, 1.3), mat("signbk", (0.08, 0.08, 0.1), 0.5), 0.05)
    text3d("6 YEARS IN A ROW", (0, 3.6, 10.4), 0.85, (1, 0.85, 0.1))
    c = cam_rig(22); cam_path(c, (0.6, -12.0, 2.0), (0.4, -10.8, 2.0), (0.4, 2.0, 6.0), (0.4, 2.0, 6.2), dur, shake=0.012)

@shot
def NL_02(dur):   # "My brother's on it for eating Santa's cookies." — brother on the porch with an empty plate, crumbs
    snow_town()
    B = char((-0.9, -1.5, 0.1), rot_z=15, **dict(BRO, face="smug")); idle(B, sway=0.5)
    def rub(t): arms(B, -40 - 15 * abs(math.sin(t * 5)), -10)
    UPD.append(rub)
    wood = mat("tablew", (0.55, 0.33, 0.16), 0.7)
    box((0.9, -1.4, 1.1), (1.4, 1.0, 0.1), wood, 0.03); box((0.9, -1.4, 0.55), (0.15, 0.15, 1.1), wood, 0.01)
    cylz((0.9, -1.5, 1.2), 0.45, 0.05, mat("plate", (1, 1, 1), 0.3), 0.02)
    for i in range(7): sph((0.9 + random.Random(i).uniform(-0.3, 0.3), -1.5 + random.Random(i + 9).uniform(-0.25, 0.25), 1.25), 0.05, mat("crumb", (0.6, 0.38, 0.15), 0.8))
    glass = cylz((1.35, -1.25, 1.4), 0.12, 0.5, mat("milkglass", (0.9, 0.95, 1), 0.05), 0.01)
    box((0.9, -1.05, 1.45), (1.0, 0.05, 0.6), mat("notesign", (1, 0.95, 0.8), 0.6), 0.02)
    text3d("FOR SANTA", (0.9, -1.1, 1.45), 0.2, (0.85, 0.1, 0.1))
    c = cam_rig(30); cam_path(c, (0.2, -7.6, 1.6), (0.1, -6.8, 1.6), (0, -1.3, 1.3), (0, -1.3, 1.3), dur, shake=0.01)

@shot
def NL_03(dur):   # "This year, I was number two." — me in front of the board, jaw on the floor
    snow_town(); billboard((0, 4.0, 8.2), ["?", "ME", "MAYOR", "MY BROTHER"])
    M = char((-2.6, -1.6, 0.1), rot_z=15, **NAR)
    def f(t): arms(M, -150 - 15 * math.sin(t * 8), -150 + 15 * math.sin(t * 8))
    UPD.append(f)
    c = cam_rig(22); cam_path(c, (-0.8, -11.0, 1.0), (-0.8, -10.0, 1.0), (-0.6, 1.0, 5.6), (-0.6, 1.0, 6.0), dur, shake=0.015)

@shot
def NL_04(dur):   # "Number one?" — push in on the board, row #1 flips in: SANTA
    snow_town(); billboard((0, 4.0, 8.2), ROWS_FULL, flash_row=0, t_flash=0.9)
    c = cam_rig(30); cam_path(c, (0.0, -8.0, 8.4), (0.0, -5.0, 8.8), (0, 4.0, 8.8), (0, 4.0, 9.0), dur, shake=0.02)

@shot
def NL_05(dur):   # "Santa. For breaking into everyone's house." — Santa climbing out of a chimney with a sack, caught on camera
    snow_town()
    roof = empty((0, 2.0, 0))
    box((0, 0, 2.5), (8, 6, 5), mat("hwall", (0.95, 0.9, 0.8), 0.8), 0.05, parent=roof)
    box((0, 0, 5.2), (8.6, 6.6, 0.4), mat("hroof", (0.75, 0.2, 0.15), 0.7), 0.05, parent=roof)
    box((1.8, 0.5, 6.4), (1.4, 1.4, 2.4), mat_bricks("chim", (0.7, 0.3, 0.2), (0.65, 0.25, 0.18), (0.8, 0.78, 0.7), 3.0), 0.03, parent=roof)
    Sa = santa((1.8, 2.3, 5.5), rot_z=0, face="shock")
    def climb(t):
        k = ease(t / 1.2); Sa['root'].location.z = 5.5 + 2.4 * k
        arms(Sa, -150, -150 + 20 * math.sin(t * 6))
    UPD.append(climb)
    sack = empty((0, 0, 0), 0, parent=Sa['root']); sph((1.6, 0.6, 3.4), 0.9, mat("sack", (0.55, 0.4, 0.25), 0.9), parent=sack, scale=(1, 1, 1.2))
    bpy.ops.object.light_add(type='SPOT', location=(-3, -6, 9)); L = bpy.context.object; L.data.energy = 3500; L.data.spot_size = 0.5
    L.rotation_euler = (math.radians(45), 0, math.radians(-25))
    c = cam_rig(26); cam_path(c, (-1.5, -8.5, 8.0), (-1.3, -7.8, 8.2), (1.6, 2.0, 7.0), (1.6, 2.0, 7.6), dur, shake=0.025)
