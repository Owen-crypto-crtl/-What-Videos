# "In this town, your phone battery is your actual life." — Roblox-like toy scenes. Usage: python3 town_toy.py t1
import sys, math, random
sys.path.insert(0, '/home/claude/space')
import toy
from toy import bpy, box, cylz, sph, mat, blocky, camera, sun, house, palm, tree, car, road, ground
random.seed(11)
shot = sys.argv[1]
s = toy.reset()

ME = dict(skin="brown", top=(1.0, 0.78, 0.05), pants=(0.15, 0.2, 0.45), hair="fade")
CRUSH = dict(skin="tan", top=(1.0, 0.35, 0.65), pants=(0.95, 0.95, 0.97), hair="blond", hair_col=(0.18, 0.08, 0.04), hood=False)
GRANNY = dict(skin="light", top=(0.55, 0.35, 0.75), pants=(0.3, 0.3, 0.35), hair="blond", hair_col=(0.85, 0.85, 0.88), hood=False)
TOPS = [(0.2, 0.5, 1.0), (0.9, 0.2, 0.2), (0.2, 0.8, 0.4), (1, 0.55, 0.1), (0.6, 0.3, 0.9), (0.1, 0.8, 0.85)]
SKINS = ["light", "tan", "brown", "dark"]

def battery(loc, pct, s=1.0):
    """Floating phone-battery bar above a head. pct 0..1."""
    x, y, z = loc
    col = (0.1, 0.95, 0.2) if pct > 0.5 else (1.0, 0.8, 0.0) if pct > 0.15 else (1.0, 0.1, 0.1)
    box((x, y, z), (1.6 * s, 0.25 * s, 0.7 * s), mat("batframe", (0.05, 0.05, 0.05), 0.4), 0.08 * s)
    box((x + 0.86 * s, y, z), (0.14 * s, 0.25 * s, 0.32 * s), mat("batframe", (0.05, 0.05, 0.05)), 0.03 * s)
    w = max(0.06, 1.38 * pct) * s
    box((x - 0.69 * s + w / 2, y - 0.14 * s, z), (w, 0.05 * s, 0.5 * s), mat("bat%s" % str(col), col, 0.3, emit=2.5), 0.02 * s)

def town(n_houses=8, y0=-6):
    ground(); road(0)
    for i, y in enumerate(range(y0, y0 + 14 * n_houses, 14)):
        house((-14, y, 0), wall=[(1, .95, .85), (.7, .85, 1), (1, .8, .85)][i % 3], roof=[(.85, .2, .15), (.2, .35, .8), (.3, .6, .3)][i % 3], rot_z=-90)
        house((14, y + 6, 0), wall=[(.95, .9, .6), (1, .95, .85), (.75, 1, .8)][i % 3], roof=[(.2, .35, .8), (.85, .2, .15), (.9, .5, .1)][i % 3], rot_z=90)
        palm((-8.5, y + 6), 1.0); tree((8.5, y), 0.9)

def park():
    ground((0.35, 0.8, 0.3))
    for i in range(14):
        a = i * 6.28 / 14; tree((math.cos(a) * 22, math.sin(a) * 22 + 10), random.uniform(0.9, 1.3))
    cylz((0, 10, 0.05), 6, 0.1, mat("path", (0.55, 0.5, 0.42), 0.8), 0.02)

def charger(loc):
    x, y, z = loc
    cylz((x, y, 0.6), 0.9, 1.2, mat("pedestal", (0.95, 0.95, 0.97), 0.3), 0.08)
    box((x, y, 1.5), (0.7, 0.45, 0.6), mat("plug", (0.98, 0.98, 1.0), 0.25), 0.12)
    for sx in (-0.15, 0.15): box((x + sx, y, 1.95), (0.08, 0.08, 0.3), mat("prong", (0.8, 0.8, 0.82), 0.2, metal=1), 0.01)
    cylz((x, y, 2.6), 0.03, 1.2, mat("cable", (0.1, 0.1, 0.1)), 0)
    sph((x, y, 3.4), 0.5, mat("glow", (1.0, 0.95, 0.4), emit=8))
    bpy.ops.object.light_add(type='POINT', location=(x, y - 0.5, 3.2)); l = bpy.context.object; l.data.energy = 250; l.data.color = (1, 0.9, 0.5)

def cash(loc, n=6):
    m = mat("bill", (0.35, 0.75, 0.3), 0.5)
    for i in range(n): box((loc[0] + random.uniform(-0.3, 0.3), loc[1] + random.uniform(-0.3, 0.3), loc[2] + i * 0.12), (1.2, 0.6, 0.1), m, 0.02, rot=(0, 0, random.uniform(-0.3, 0.3)))

def crowd(n, cx, cy, spread, face="shock", run=False, face_dir=0):
    for i in range(n):
        x = cx + random.uniform(-spread, spread); y = cy + random.uniform(0, spread * 1.5)
        blocky((x, y, 0), rot_z=face_dir + random.uniform(-25, 25), skin=random.choice(SKINS), top=random.choice(TOPS),
               pants=(0.15, 0.15, 0.2), hair=random.choice(["fade", "blond"]), hair_col=random.choice([(0.05, 0.03, 0.02), (0.9, 0.7, 0.3), (0.4, 0.2, 0.08)]),
               face=face, leg_swing=(30 if run else 0) * random.choice([1, -1]), arm_l=(-50 if run else 0), arm_r=(40 if run else 0), scale=random.uniform(0.9, 1.05))

if shot in ("t1", "t14"):
    town()
    blocky((0.5, 0, 0), rot_z=6, face="smug", arm_r=-20, **ME); battery((0.5, 0, 6.3), 0.9)
    for (x, y, p) in [(-3.5, 6, 0.7), (3.8, 9, 0.35), (-1.5, 15, 0.12)]:
        blocky((x, y, 0), rot_z=random.uniform(-20, 20), skin=random.choice(SKINS), top=random.choice(TOPS), face="happy")
        battery((x, y, 6.3), p)
    sun(e=5); camera((3.0, -11, 4.6), (0, 3, 3.8), 30)
elif shot == "t2":
    town(4)
    for sx in (-0.5, 0.5): box((sx, 0, 0.16), (1.0, 1.15, 0.32), mat("shoe_w", (1, 1, 1), 0.4), 0.1)
    smoke = mat("smoke", (0.9, 0.9, 0.92), 0.9)
    for i in range(22): sph((random.uniform(-1.6, 1.6), random.uniform(-1, 1), random.uniform(0.6, 5)), random.uniform(0.4, 0.9), smoke)
    battery((0, 0, 6.3), 0.0)
    blocky((-3.5, 3, 0), rot_z=30, face="shock", skin="light", top=(0.2, 0.5, 1.0), arm_l=-80, arm_r=-80)
    sun(e=5); camera((1.5, -9, 3.8), (0, 1, 2.8), 32)
elif shot == "t3":
    town(4)
    blocky((0, 0, 0), rot_z=-5, face="smug", arm_r=-80, **GRANNY)
    box((0.6, -1.1, 3.3), (0.6, 0.1, 1.0), mat("phone", (0.05, 0.05, 0.08), 0.2), 0.08, rot=(math.radians(15), 0, 0))
    battery((0, 0, 6.3), 1.0)
    sun(e=5); camera((1.2, -7.5, 4.6), (0, 0, 4.0), 32)
elif shot == "t4":
    town(3)
    blocky((0, 0, 0), rot_z=0, face="sad", **ME); battery((0, 0, 5.95), 0.06, 0.55)
    sw = mat("sweat", (0.6, 0.85, 1.0), 0.05)
    for p in [(0.55, -0.62, 5.0), (-0.6, -0.6, 4.9), (0.7, -0.5, 4.6)]: sph(p, 0.07, sw, scale=(1, 1, 1.5))
    sun(e=4.5); camera((0, -3.6, 4.9), (0, 0, 4.85), 50)
elif shot == "t5":
    town(4)
    blocky((0, 0, 0), rot_z=-8, face="happy", arm_r=-80, leg_swing=15, **CRUSH)
    box((0.6, -1.1, 3.3), (0.6, 0.1, 1.0), mat("phone", (0.05, 0.05, 0.08), 0.2), 0.08, rot=(math.radians(15), 0, 0))
    battery((0, 0, 6.3), 0.95)
    sun(e=5); camera((-1.5, -9, 4.2), (0, 0, 3.6), 32)
elif shot == "t6":
    town(3)
    blocky((0, 0, 0), rot_z=0, face="shock", arm_r=-85, arm_l=-85, **ME)
    box((0, -1.25, 3.25), (0.9, 0.12, 1.5), mat("phone", (0.05, 0.05, 0.08), 0.2), 0.1, rot=(math.radians(10), 0, 0))
    battery((0, 0, 6.3), 0.04)
    sun(e=4.5); camera((0.3, -6.0, 4.4), (0, 0, 4.0), 40)
elif shot == "t7":
    park(); charger((0, 10, 0))
    sun(e=3.0); camera((0.8, 4.5, 2.8), (0, 10, 2.4), 32)
elif shot == "t8":
    park(); charger((0, 14, 0))
    crowd(9, 0, -2, 5, face="shock", face_dir=180)
    sun(e=4.5); camera((0, 22, 5.5), (0, 0, 3), 32)
elif shot == "t9":
    park(); charger((0, 30, 0))
    blocky((0, 0, 0), rot_z=180, face="shock", leg_swing=40, arm_l=-70, arm_r=50, **ME)
    crowd(10, 0, -9, 6, face="shock", run=True, face_dir=180)
    sun(e=4.5); camera((2.5, 8, 4.5), (0, -3, 3.0), 30)
elif shot == "t10":
    park(); charger((1.8, 1.2, 0))
    blocky((-0.6, 0, 0), rot_z=-20, face="happy", arm_r=-70, **ME); battery((-0.6, 0, 6.3), 0.6)
    cylz((0.6, 0.6, 2.6), 0.04, 1.6, mat("cable", (0.1, 0.1, 0.1)), 0, rot=(0, math.radians(70), 0))
    sun(e=4.5); camera((0.5, -8, 4.3), (0.3, 0.5, 3.4), 32)
elif shot == "t11":
    park(); charger((-2.0, 2, 0))
    blocky((0.5, 0, 0), rot_z=-30, face="smug", arm_r=-80, **ME); battery((0.5, 0, 6.3), 1.0)
    box((0.5, -1.6, 1.2), (3.2, 1.2, 2.4), mat("stand", (0.85, 0.3, 0.2), 0.6), 0.08)
    cash((1.2, -1.6, 2.5), 8)
    for i in range(6):
        blocky((3 + i * 1.9, 3 + i * 2.2, 0), rot_z=150, skin=random.choice(SKINS), top=random.choice(TOPS), face="sad", scale=0.95)
        battery((3 + i * 1.9, 3 + i * 2.2, 6.0), random.uniform(0.02, 0.12), 0.9)
    sun(e=4.5); camera((-2.5, -10, 5.0), (1.5, 2, 3.4), 30)
elif shot == "t12":
    town(4)
    blocky((0, 0, 0), rot_z=10, face="smug", arm_l=-40, arm_r=-95, top=(1.0, 0.82, 0.1), skin="brown", pants=(0.1, 0.1, 0.12), hair="fade")
    bpy.ops.mesh.primitive_torus_add(location=(0, -0.52, 3.5), major_radius=0.55, minor_radius=0.07, rotation=(math.radians(80), 0, 0))
    o = bpy.context.object; o.data.materials.append(mat("gold", (1.0, 0.75, 0.15), 0.15, metal=1))
    box((0, -0.62, 4.82), (1.15, 0.08, 0.28), mat("shades", (0.02, 0.02, 0.02), 0.1), 0.06)
    for x, y in [(-2.2, -0.5), (2.4, 0.2), (-1.8, 1.5), (2.0, 1.8)]: cash((x, y, 0.1), 12)
    blocky((3.6, 2.5, 0), rot_z=-140, face="smug", skin="light", top=(0.12, 0.14, 0.2), pants=(0.12, 0.14, 0.2), hair="blond", hair_col=(0.6, 0.6, 0.62), arm_r=-80, hood=False)
    cylz((3.6, 2.5, 5.9), 0.55, 1.0, mat("tophat", (0.05, 0.05, 0.05), 0.4), 0.05)
    sun(e=5); camera((-1.5, -10, 4.4), (0.8, 1, 3.6), 30)
elif shot == "t13":
    town(3)
    blocky((0, 0, 0), rot_z=-10, face="smug", arm_r=-85, **ME); battery((0, 0, 6.3), 1.0)
    box((0.55, -1.2, 3.35), (0.6, 0.1, 1.0), mat("phone", (0.05, 0.05, 0.08), 0.2), 0.08, rot=(math.radians(15), 0, 0))
    box((0.55, -1.27, 3.35), (0.5, 0.02, 0.85), mat("screen", (0.4, 0.75, 1.0), emit=2), 0.04, rot=(math.radians(15), 0, 0))
    blocky((-3.2, 4, 0), rot_z=20, face="shock", **CRUSH); battery((-3.2, 4, 6.3), 0.03)
    sun(e=4.5); camera((1.5, -8.5, 4.6), (-0.6, 1, 3.9), 32)
s.render.filepath = f'/home/claude/space/town_{shot}.png'
bpy.ops.render.render(write_still=True)
