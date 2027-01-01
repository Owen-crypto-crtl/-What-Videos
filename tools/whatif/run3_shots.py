# Grandma on the Run, Part 3 (1 Jan, EXP-005): the taxi has stopped. One Grandma hangs in the windscreen, another stands in the headlights.
import os
os.environ['RUN'] = 'run3'
from run1_shots import *
from run1_shots import SHOTS
SHOTS.clear()

def locket(g):
    """the goat's medal opens like a locket: returns the lid hinge (rotate z from 0 to -2.1). A glowing key is inside."""
    G, K = mat("gold", (1.0, 0.7, 0.1), 0.25, metal=0.6), mat("keyglow", (0.3, 1.0, 0.95), 0.3, emit=2.5); R = (math.radians(90), 0, 0)
    cylz((0, -0.475, 0.36), 0.2, 0.02, mat("lockin", (0.05, 0.02, 0.06), 0.7), 0.0, parent=g, rot=R)
    bpy.ops.mesh.primitive_torus_add(location=(0, -0.5, 0.45), rotation=R, major_radius=0.055, minor_radius=0.018); o = bpy.context.object; o.data.materials.append(K); o.parent = g
    box((0, -0.5, 0.31), (0.034, 0.03, 0.18), K, 0.005, parent=g)
    for z in (0.23, 0.28): box((0.035, -0.5, z), (0.06, 0.03, 0.025), K, 0.003, parent=g)
    h = empty((-0.25, -0.54, 0.36), parent=g)
    cylz((0.25, 0, 0), 0.25, 0.03, G, 0.01, parent=h, rot=R); text3d("1", (0.25, -0.025, 0), 0.28, (0.5, 0.3, 0.02), extrude=0.01).parent = h
    return h

def cab(reg):
    night(); toy.ground((0.08, 0.15, 0.11), 400); box((0, 50, 0.02), (9.5, 170, 0.04), mat("tar", (0.1, 0.1, 0.13), 0.9), 0)
    t0 = 0.0; s0, s1, s2, s3, s4, s5, s6, s7, s8 = (ST['GR3_0%d' % i] for i in range(9))
    mv = houses(lambda T: 15 * 0.4 * (1 - math.exp(-T / 0.4))); reg(mv)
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
    B = goat((0.05, 0.55, 2.3), rot_z=50, s=0.8, ringing=True, legs=False)
    LID = locket(B['root'])
    U = char((1.35, 4.15, 9.0), rot_z=0, **dict(GRANNY, face="smug")); U['root'].rotation_euler = (0, math.radians(180), 0)
    pose(U, arm_l=-10, arm_r=-10)
    c = cam_rig(14.5); c.data.clip_start = 0.02
    HANDS = empty((1.7, 1.75, 2.95))                                                   # your hands, on the wheel
    LEFT = empty((0, 0, 0), parent=HANDS)                                                # the left one lets go to touch the phone
    for sx in (-1, 1):
        limb((sx * 0.95, -2.2, -0.75), (sx * 0.62, -0.28, 0.0), 0.2, mat("sleeve", SLEEVE, 0.7), LEFT if sx < 0 else HANDS); sph((sx * 0.6, -0.1, 0.08), 0.2, mat("myskin", SKIN, 0.45), parent=LEFT if sx < 0 else HANDS, scale=(0.9, 1.1, 0.9))
        for j in range(3): limb((sx * 0.6 - 0.1 + j * 0.1, -0.1, 0.18), (sx * 0.6 - 0.1 + j * 0.1, 0.1, 0.2), 0.05, mat("myskin", SKIN, 0.45), LEFT if sx < 0 else HANDS)
    fing = hand(c, -1, (-0.06, -0.4, -1.0), thumb=False); limb((-0.03, -0.32, -1.02), (0.03, -0.13, -1.12), 0.045, mat("myskin", SKIN, 0.45), fing)
    for o_ in (mr, mb, *hl): o_.hide_render = True
    LID.rotation_euler.z = -2.1
    R = char((-2.5, 10.5, 0.1), rot_z=12, **dict(GRANNY, face="shock")); light('AREA', (-1.5, 7, 6.5), 110, (1, 0.93, 0.8), 2)
    phn, wind, road, both = (0.35, 0.55, 2.95), (1.35, 4.2, 4.2), (-2.0, 10.5, 3.6), (0.35, 5.5, 4.0)
    loc = keyed([(0, (1.6, -0.6, 4.05)), (s7 - 0.1, (1.6, -0.6, 4.05)), (s8 - 0.3, (1.45, 0.7, 4.15)), (s8 + 0.1, (1.3, -0.4, 3.6)), (END, (1.1, -0.35, 3.4))])
    gt = s6 - 0.95                                                       # the goat hears its name
    tgt = keyed([(0, both), (s1 - 0.1, both), (s1 + 0.25, wind), (s2, wind), (s2 + 0.35, road), (s2 + 0.75, road), (s2 + 1.1, wind), (s3 - 0.1, wind), (s3 + 0.25, phn), (s4 - 0.15, phn), (s4 + 0.15, wind), (s5 - 0.25, wind), (s5 + 0.1, road),
                 (gt, road), (gt + 0.25, phn), (s6 - 0.1, phn), (s6 + 0.2, wind), (s8 - 0.2, wind), (s8 + 0.1, phn), (END, phn)])
    def f(T):
        look(c, loc(T) + Vector((math.sin(T * 2.1) * 0.02, 0, math.sin(T * 3) * 0.01)), tgt(T))
        gl = lambda u, v: ease((T - u + 0.25) / 0.25) * (1 - ease((T - v + 0.1) / 0.25))
        busy = max(gl(s3, s4), gl(gt + 0.2, s6), gl(s8, END + 9)); LEFT.location = (0, -2.5 * busy, -2.0 * busy); fing.location = (0, -3, 0)
        WH.rotation_euler.z = math.radians(3 * math.sin(T * 2)); HANDS.rotation_euler = (0, -WH.rotation_euler.z * 0.8, 0)
        U['root'].location.z = 9.0; U['root'].location.y = 4.15 - 0.25 * ease((T - s7) / 1.2); U['root'].rotation_euler.z = math.radians(6 * math.sin(T * 4) * (1 - ease((T - s7) / 0.4)))
        sh = 1 if T < s1 or s2 < T < s3 else 0
        pose(R, arm_l=-160 + 22 * math.sin(T * 13) if sh else -20, arm_r=-160 - 22 * math.sin(T * 13) if sh else -20); R['root'].location.z = 0.1 + 0.25 * abs(math.sin(T * 9)) * sh
        k = ease((T - gt - 0.3) / 0.12); B['head'].rotation_euler = (math.radians(5 * math.sin(T * 4) * (1 - k)), 0, math.radians((45 + 12 * math.sin(T * 1.4)) * (1 - k)))
    reg(f)

shoot(cab)(['GR3_0%d' % i for i in range(9)])
