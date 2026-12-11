# What?! Toy-3D kit: Roblox-like blocky characters (our own design) + bright town. Import into scene scripts.
import bpy, math, random
BEVSEG, CYLV, SPHS = 2, 24, 16
from mathutils import Vector

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 20
    s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 2
    s.cycles.transmission_bounces = 4; s.cycles.adaptive_threshold = 0.05; s.cycles.use_denoising = True
    s.render.resolution_x = 1080; s.render.resolution_y = 1920
    s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'Medium High Contrast'; s.view_settings.exposure = 0.15
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; nt = w.node_tree; grad = nt.nodes.new('ShaderNodeTexGradient'); tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Window'], sep.inputs[0]); nt.links.new(sep.outputs['Y'], ramp.inputs[0])
    ramp.color_ramp.elements[0].color = (0.62, 0.85, 1.0, 1); ramp.color_ramp.elements[1].color = (0.12, 0.45, 1.0, 1)
    nt.links.new(ramp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0
    return s

_M = {}
def mat(name, col, rough=0.45, emit=0.0, metal=0.0):
    if name in _M: return _M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    _M[name] = m; return m

def box(loc, size, m, bevel=0.06, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = bpy.context.object
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2); bpy.ops.object.transform_apply(scale=True)
    if bevel:
        md = o.modifiers.new("b", 'BEVEL'); md.width = bevel; md.segments = BEVSEG
    o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o

def cylz(loc, r, d, m, bevel=0.12, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=CYLV); o = bpy.context.object
    if bevel:
        md = o.modifiers.new("b", 'BEVEL'); md.width = bevel; md.segments = BEVSEG + 1
    o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o

def sph(loc, r, m, parent=None, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=SPHS, ring_count=SPHS // 2); o = bpy.context.object
    o.scale = scale; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o

SKINS = {"brown": (0.36, 0.2, 0.12), "tan": (0.72, 0.46, 0.3), "light": (0.88, 0.62, 0.46), "dark": (0.18, 0.1, 0.06)}

def blocky(loc=(0, 0, 0), rot_z=0, skin="brown", top=(1.0, 0.78, 0.05), pants=(0.12, 0.2, 0.45), shoes=(1, 1, 1),
           hair="fade", hair_col=(0.03, 0.02, 0.02), face="happy", arm_l=0, arm_r=0, leg_swing=0, hood=True, scale=1.0, swell=1.0, arm_out=0):
    """Roblox-like character: rounded-cylinder head, box torso, box arms/legs. Faces -Y at rot_z=0. Height ~ 5 units * scale."""
    bpy.ops.object.empty_add(location=loc, rotation=(0, 0, math.radians(rot_z))); root = bpy.context.object
    root.scale = (scale, scale, scale)
    mS = mat("skin_" + skin, SKINS[skin], 0.35); mT = mat("top_%s" % str(top), top, 0.6)
    mP = mat("pants_%s" % str(pants), pants, 0.7); mSh = mat("shoe_%s" % str(shoes), shoes, 0.4)
    mK = mat("ink", (0.01, 0.01, 0.01), 0.3); mW = mat("eyewhite", (1, 1, 1), 0.2); mH = mat("hair_%s" % str(hair_col), hair_col, 0.6)
    # legs (pivot at hip)
    for sx, sw in ((-1, leg_swing), (1, -leg_swing)):
        bpy.ops.object.empty_add(location=(sx * 0.5, 0, 2.0)); hip = bpy.context.object; hip.parent = root
        hip.rotation_euler = (math.radians(sw), 0, 0)
        box((0, 0, -1.0), (0.95 * swell, 0.95 * swell, 2.0), mP, 0.08, parent=hip)
        box((0, -0.08, -1.95), (1.0, 1.15, 0.32), mSh, 0.1, parent=hip)
    # torso
    box((0, 0, 3.0), (2.0 * swell, 1.0 * swell, 2.0), mT, 0.12 * swell, parent=root)
    if hood:
        box((0, 0.45, 3.95), (1.5, 0.35, 0.35), mT, 0.12, parent=root)
        for sx in (-0.25, 0.25): cylz((sx, -0.52, 3.35), 0.04, 0.6, mat("string", (1, 1, 1)), 0, parent=root)
        box((0, -0.52, 2.45), (1.1, 0.06, 0.5), mat("pocket", tuple(c * 0.8 for c in top)), 0.05, parent=root)
    # arms (pivot at shoulder)
    for sx, ang in ((-1, arm_l), (1, arm_r)):
        bpy.ops.object.empty_add(location=(sx * 1.5, 0, 3.85)); sh = bpy.context.object; sh.parent = root
        sh.rotation_euler = (math.radians(ang), sx * math.radians(arm_out), 0); sh.location.x = sx * (1.0 + 0.5 * swell)
        box((0, 0, -0.85), (0.95 * swell, 0.95 * swell, 1.75), mT, 0.1, parent=sh)
        box((0, 0, -1.85), (0.85, 0.85, 0.35), mS, 0.12, parent=sh)
    # head: rounded cylinder (classic toy head)
    head = cylz((0, 0, 4.65), 0.62 * (1 + 0.25 * (swell - 1)), 1.15, mS, 0.18, parent=root)
    # face decal pieces on front (-y)
    fy = -0.6 * (1 + 0.25 * (swell - 1))
    if face == "closed":
        for sx in (-0.24, 0.24): box((sx, fy, 4.76), (0.24, 0.04, 0.045), mK, 0.02, parent=root)
        box((0, fy, 4.47), (0.18, 0.04, 0.04), mK, 0.02, parent=root)
    if face in ("happy", "smile", "shock", "smug", "sad", "puff"):
        for sx in (-0.24, 0.24):
            sph((sx, fy, 4.78), 0.13, mW, parent=root, scale=(1, 0.35, 1.25 if face == "shock" else 1.1))
            sph((sx, fy - 0.035, 4.76 if face != "sad" else 4.72), 0.07, mK, parent=root, scale=(1, 0.4, 1.2))
        if face in ("happy", "smile"):
            bpy.ops.mesh.primitive_torus_add(location=(0, fy - 0.01, 4.5), major_radius=0.2, minor_radius=0.035,
                                             rotation=(math.radians(90), 0, 0)); t = bpy.context.object
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
            for v in t.data.vertices: v.select = v.co.y > -0.02  # top half (rotated)
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='VERT'); bpy.ops.object.mode_set(mode='OBJECT')
            t.data.materials.append(mK); t.parent = root
        elif face == "shock":
            sph((0, fy, 4.42), 0.13, mK, parent=root, scale=(1, 0.35, 1.3))
        elif face == "smug":
            box((0.06, fy, 4.48), (0.32, 0.04, 0.06), mK, 0.02, rot=(0, math.radians(-12), 0), parent=root)
        elif face == "sad":
            box((0, fy, 4.45), (0.3, 0.04, 0.05), mK, 0.02, parent=root)
        elif face == "puff":
            box((0, fy, 4.46), (0.16, 0.04, 0.04), mK, 0.02, parent=root)
            for sx in (-0.42, 0.42): sph((sx, fy + 0.08, 4.5), 0.2, mS, parent=root, scale=(1, 0.8, 0.9))
        for sx in (-0.24, 0.24):  # brows
            box((sx, fy - 0.01, 5.02), (0.26, 0.04, 0.05), mK, 0.02,
                rot=(0, math.radians((-14 if sx < 0 else 14) if face in ("shock", "sad", "puff") else (8 if sx < 0 else -8) if face == "smug" else 0), 0), parent=root)
    # hair
    if hair == "fade":
        cylz((0, 0.04, 5.27), 0.64, 0.22, mH, 0.1, parent=root)
        for i in range(26):  # little curls on top
            a = random.uniform(0, 6.28); r = random.uniform(0, 0.5)
            sph((math.cos(a) * r, math.sin(a) * r + 0.04, 5.42), 0.13, mH, parent=root)
    elif hair == "braids":
        cylz((0, 0.04, 5.25), 0.65, 0.2, mH, 0.1, parent=root)
        for i in range(14):
            a = math.radians(200 + i * 10)
            x, y = math.cos(a) * 0.66, -math.sin(a) * 0.66 * -1
            cylz((x * 1.0, y + 0.05, 4.85), 0.07, 0.95, mH, 0.03, parent=root)
    elif hair == "long":
        cylz((0, 0.04, 5.27), 0.66, 0.25, mH, 0.12, parent=root)
        box((0, 0.32, 4.45), (1.45, 0.45, 1.75), mH, 0.18, parent=root)
        for sx in (-0.66, 0.66): box((sx, 0.0, 4.55), (0.2, 0.75, 1.45), mH, 0.08, parent=root)
    elif hair == "bun":
        cylz((0, 0.04, 5.27), 0.66, 0.22, mH, 0.1, parent=root)
        sph((0, 0.35, 5.55), 0.38, mH, parent=root)
    elif hair == "blond":
        cylz((0, 0.04, 5.27), 0.66, 0.25, mH, 0.12, parent=root)
        box((0.15, -0.45, 5.22), (1.0, 0.35, 0.28), mH, 0.12, rot=(0, math.radians(-10), 0), parent=root)
    return root

def ground(col=(0.35, 0.75, 0.3), size=400):
    box((0, 0, -0.05), (size, size, 0.1), mat("grass", col, 0.9), 0)

def road(x=0, length=400, width=10):
    box((x, 0, 0.01), (width, length, 0.04), mat("road", (0.12, 0.12, 0.14), 0.8), 0)
    for y in range(-length // 2, length // 2, 8): box((x, y, 0.04), (0.35, 3.5, 0.02), mat("line", (1, 1, 1), 0.5), 0)
    for sx in (-1, 1): box((x + sx * (width / 2 + 1.5), 0, 0.15), (3, length, 0.3), mat("walk", (0.75, 0.75, 0.72), 0.7), 0.02)

def house(loc, w=8, d=7, h=6, wall=(1, 0.95, 0.85), roof=(0.85, 0.2, 0.15), rot_z=0):
    bpy.ops.object.empty_add(location=loc, rotation=(0, 0, math.radians(rot_z))); r = bpy.context.object
    box((0, 0, h / 2), (w, d, h), mat("wall%s" % str(wall), wall, 0.8), 0.1, parent=r)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=max(w, d) * 0.78, depth=3.2, location=(0, 0, h + 1.6), rotation=(0, 0, math.radians(45)))
    c = bpy.context.object; c.data.materials.append(mat("roof%s" % str(roof), roof, 0.6)); c.parent = r
    gl = mat("glass", (0.6, 0.85, 1.0), 0.05, emit=0.3)
    for sx in (-w / 4, w / 4): box((sx, -d / 2 - 0.05, h * 0.6), (1.6, 0.1, 1.4), gl, 0.05, parent=r)
    box((0, -d / 2 - 0.05, 1.3), (1.4, 0.1, 2.6), mat("door", (0.45, 0.25, 0.1), 0.6), 0.05, parent=r)
    return r

def tree(loc, s=1.0):
    cylz((loc[0], loc[1], 1.5 * s), 0.35 * s, 3 * s, mat("trunk", (0.4, 0.24, 0.1), 0.8), 0.05)
    for dz, r in ((3.6, 1.8), (4.8, 1.4)): sph((loc[0], loc[1], dz * s), r * s, mat("leaf", (0.2, 0.65, 0.2), 0.7))

def palm(loc, s=1.0):
    for i in range(6): cylz((loc[0] + i * 0.05 * s, loc[1], (0.5 + i) * s), 0.28 * s, 1.05 * s, mat("palmtrunk", (0.6, 0.45, 0.25), 0.8), 0.04)
    for i in range(7):
        a = i * 6.28 / 7
        box((loc[0] + math.cos(a) * 1.4 * s, loc[1] + math.sin(a) * 1.4 * s, 6.1 * s), (3 * s, 0.7 * s, 0.1 * s),
            mat("frond", (0.15, 0.6, 0.2), 0.6), 0.03, rot=(0, math.radians(-18), a))

def car(loc, col=(0.9, 0.1, 0.1), rot_z=0):
    bpy.ops.object.empty_add(location=loc, rotation=(0, 0, math.radians(rot_z))); r = bpy.context.object
    box((0, 0, 0.9), (2.4, 4.6, 1.0), mat("car%s" % str(col), col, 0.25, metal=0.3), 0.25, parent=r)
    box((0, 0.2, 1.75), (2.0, 2.4, 0.9), mat("carglass", (0.15, 0.2, 0.3), 0.05), 0.2, parent=r)
    for sx in (-1.15, 1.15):
        for sy in (-1.5, 1.5): cylz((sx, sy, 0.45), 0.45, 0.35, mat("tyre", (0.03, 0.03, 0.03), 0.8), 0.05, parent=r, rot=(0, math.radians(90), 0))
    return r

def sun(rot=(55, -25, 35), e=4.0):
    bpy.ops.object.light_add(type='SUN', rotation=tuple(math.radians(a) for a in rot)); l = bpy.context.object
    l.data.energy = e; l.data.angle = math.radians(3); return l

def camera(loc, target, lens=32):
    bpy.ops.object.camera_add(location=loc); c = bpy.context.object; c.data.lens = lens
    d = Vector(target) - Vector(loc); c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = c; return c
