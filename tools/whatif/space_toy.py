# Space-without-a-suit What If in the Roblox-like toy style. Usage: python3 space_toy.py s1
import sys, math, random
sys.path.insert(0, '/home/claude/space')
import toy
from toy import bpy, box, cylz, sph, mat, blocky, camera, sun
random.seed(7)
shot = sys.argv[1]
s = toy.reset()

def space_world(strength=1.0):
    w = s.world; nt = w.node_tree; nt.nodes.clear()
    bg = nt.nodes.new('ShaderNodeBackground'); out = nt.nodes.new('ShaderNodeOutputWorld')
    bg.inputs[0].default_value = (0.004, 0.006, 0.02, 1); bg.inputs[1].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs[0])

def stars(n=400):
    m = mat("star", (1, 1, 1), emit=6)
    for _ in range(n):
        v = [random.gauss(0, 1) for _ in range(3)]; l = math.sqrt(sum(x * x for x in v))
        p = [x / l * 150 for x in v]
        if p[2] < -20: continue
        sph(p, random.uniform(0.15, 0.35), m)

def earth(loc, r):
    m = bpy.data.materials.new("earth"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 0.6 / r * 6; n.inputs["Detail"].default_value = 3
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.5; cr.color_ramp.elements[0].color = (0.03, 0.3, 0.9, 1)
    cr.color_ramp.elements[1].position = 0.52; cr.color_ramp.elements[1].color = (0.15, 0.7, 0.2, 1)
    cr.color_ramp.interpolation = 'CONSTANT'
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"]); nt.links.new(n.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.6
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=96, ring_count=48); o = bpy.context.object
    o.data.materials.append(m); bpy.ops.object.shade_smooth()
    # blocky clouds
    cm = mat("cloud", (1, 1, 1), 0.8)
    for _ in range(40):
        a = random.uniform(0, 6.28); e = random.uniform(0.2, 1.3)
        p = (loc[0] + r * 1.01 * math.cos(e) * math.cos(a), loc[1] + r * 1.01 * math.cos(e) * math.sin(a), loc[2] + r * 1.01 * math.sin(e))
        box(p, (random.uniform(2, 5), random.uniform(2, 4), 0.6), cm, 0.3)
    return o

def station(loc, hatch_open=True):
    bpy.ops.object.empty_add(location=loc); r = bpy.context.object
    cylz((0, 0, 0), 2.2, 9, mat("hull", (0.92, 0.93, 0.95), 0.35), 0.2, parent=r, rot=(0, math.radians(90), 0))
    for x in (-3.5, 0, 3.5): cylz((x, 0, 0), 2.28, 0.35, mat("ring", (0.55, 0.58, 0.62), 0.4), 0.08, parent=r, rot=(0, math.radians(90), 0))
    for sx in (-1, 1):
        box((sx * 9.5, 0, 0), (6, 0.12, 2.6), mat("panel", (0.05, 0.12, 0.45), 0.2, metal=0.6), 0.03, parent=r)
        box((sx * 6, 0, 0), (1.6, 0.25, 0.25), mat("ring", (0.55, 0.58, 0.62)), 0.03, parent=r)
    cylz((1.2, -2.2, 0), 1.0, 0.25, mat("hatch", (1.0, 0.45, 0.05), 0.4), 0.06, parent=r, rot=(math.radians(90), 0, 0))
    if hatch_open:
        cylz((1.2, -2.32, 0), 0.75, 0.1, mat("hole", (0.02, 0.02, 0.02), 0.9), 0, parent=r, rot=(math.radians(90), 0, 0))
        cylz((2.6, -2.9, 0.2), 0.8, 0.15, mat("hatch", (1.0, 0.45, 0.05)), 0.05, parent=r, rot=(math.radians(90), 0, math.radians(-60)))
    return r

def interior(window=True):
    wall = mat("int_wall", (0.95, 0.93, 0.98), 0.6)
    box((0, 0, -0.1), (30, 30, 0.2), mat("int_floor", (0.82, 0.84, 0.9), 0.5), 0)
    box((0, 6, 6), (30, 0.3, 12), wall, 0)
    for sx in (-1, 1): box((sx * 8, 0, 6), (0.3, 30, 12), wall, 0)
    box((0, 0, 11), (30, 30, 0.3), wall, 0)
    cylz((2.5, 5.8, 4.2), 2.2, 0.5, mat("hatch", (1.0, 0.45, 0.05), 0.4), 0.1, rot=(math.radians(90), 0, 0))
    if window:
        cylz((2.5, 5.55, 4.2), 1.5, 0.2, mat("win", (0.15, 0.45, 1.0), 0.1, emit=1.5), 0.05, rot=(math.radians(90), 0, 0))
        sph((3.2, 5.4, 3.6), 0.5, mat("winland", (0.2, 0.8, 0.3), emit=1.0), scale=(1, 0.2, 1))
    box((6.0, 5.6, 4.2), (0.8, 0.3, 1.2), mat("panelbox", (0.3, 0.3, 0.35)), 0.05)
    box((6.0, 5.4, 4.5), (0.35, 0.1, 0.35), mat("redbtn", (1, 0.05, 0.05), emit=3), 0.05)
    for x in (-5, 0, 5):
        bpy.ops.object.light_add(type='AREA', location=(x, 0, 10.6)); l = bpy.context.object; l.data.energy = 220; l.data.size = 4
        l.data.color = (1, 0.92, 0.95)

YH = dict(top=(1.0, 0.78, 0.05), pants=(0.2, 0.35, 0.8), skin="tan", hair="fade", hair_col=(0.25, 0.14, 0.06))

if shot == "s1":
    interior(); blocky((-1.2, 0, 0), rot_z=15, face="smug", arm_r=-70, **YH)
    sun(e=0.6); camera((-1.2, -8.5, 4.4), (0.3, 1.5, 3.9), 30)
elif shot == "s9":
    interior(); blocky((0.6, 1.5, 0), rot_z=-10, face="smug", arm_r=-95, arm_l=5, **YH)
    sun(e=0.6); camera((-1.5, -8, 4.6), (1.2, 3, 4.1), 30)
elif shot in ("s2", "s8"):
    space_world(); stars(); earth((0, 60, -55), 48)
    station((0, 0, 0))
    if shot == "s2":
        blocky((3.2, -5.5, -2.2), rot_z=20, face="shock", arm_l=-150, arm_r=-30, arm_out=30, leg_swing=25, **YH).rotation_euler = (math.radians(-25), math.radians(15), math.radians(20))
    else:
        blocky((1.6, -3.6, -2.0), rot_z=0, face="closed", arm_l=-170, arm_r=-30, **YH).rotation_euler = (math.radians(-60), 0, math.radians(10))
        blocky((1.0, -2.2, -1.2), rot_z=180, face="shock", top=(0.95, 0.95, 0.97), pants=(0.95, 0.95, 0.97), skin="light", hair="blond", hair_col=(0.9, 0.7, 0.3), arm_l=-120, arm_r=-120, scale=0.9).rotation_euler = (0, 0, math.radians(180))
    sun(rot=(40, -20, 60), e=5); camera((10, -22, 4), (1.5, 0, -1), 35)
elif shot in ("s3", "s4"):
    space_world(); stars(250); earth((0, 70, -70), 60)
    blocky((0, 0, 0), rot_z=0, face="puff" if shot == "s3" else "shock", **YH)
    if shot == "s4":
        gl = mat("bubble", (0.85, 0.95, 1.0), 0.02)
        gl.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.9
        for _ in range(14):
            sph((random.uniform(-0.18, 0.18), -0.66 - random.uniform(0, 0.12), 4.42 + random.uniform(-0.1, 0.12)), random.uniform(0.025, 0.06), gl)
    sun(rot=(60, -10, 20), e=4.5); camera((0, -3.3, 4.75), (0, 0, 4.7), 50)
elif shot == "s5":
    space_world(); stars(); earth((0, 55, -50), 45)
    blocky((0, 0, 0), rot_z=10, face="shock", swell=1.4, arm_out=25, arm_l=-10, arm_r=-10, leg_swing=8, **YH).rotation_euler = (math.radians(-10), math.radians(8), math.radians(10))
    sun(rot=(50, -20, 40), e=4.5); camera((1.5, -11, 4), (0, 0, 3.2), 35)
elif shot == "s6":
    space_world(0.4); stars(); earth((0, 55, -50), 45)
    blocky((0, 0, 0), rot_z=40, face="closed", arm_l=-160, arm_r=-150, leg_swing=20, **YH).rotation_euler = (math.radians(-70), math.radians(20), math.radians(30))
    sun(rot=(10, 80, 0), e=1.2); camera((2, -12, 5), (0, 0, 2), 35)
elif shot == "s7":
    wall = mat("ch_wall", (0.6, 0.62, 0.65), 0.5)
    cylz((0, 0, 5), 7, 10, wall, 0.1)
    bpy.data.objects[-1].modifiers.new("solid", 'SOLIDIFY').thickness = 0.3
    bpy.ops.object.mode_set(mode='OBJECT')
    box((0, 0, 0.0), (14, 14, 0.2), mat("ch_floor", (0.45, 0.45, 0.48), 0.6), 0)
    blocky((0, 0, 0.1), rot_z=-15, face="shock", top=(0.93, 0.93, 0.95), pants=(0.93, 0.93, 0.95), skin="light", hair="fade", hair_col=(0.2, 0.15, 0.1), arm_l=-40, arm_r=-80)
    sph((0, 0, 4.7), 1.05, mat("visor", (0.8, 0.9, 1.0), 0.02))
    bpy.data.materials["visor"].node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.92
    box((-1.8, 0.6, 3.2), (2.5, 0.2, 0.2), mat("hose", (0.2, 0.2, 0.2), 0.6), 0.08, rot=(0, math.radians(20), 0))
    bpy.ops.object.light_add(type='AREA', location=(0, -2, 9.5)); l = bpy.context.object; l.data.energy = 1500; l.data.size = 5
    camera((0.5, -5.5, 4.5), (0, 0, 3.6), 30)
s.render.filepath = f'/home/claude/space/toy_{shot}.png'
bpy.ops.render.render(write_still=True)
