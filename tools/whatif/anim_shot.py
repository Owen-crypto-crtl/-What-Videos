# Roblox-style limb animation loop for a town shot. Usage: python3 anim_shot.py t1 [frames]
import sys, math
shot = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 12
src = open('/home/claude/space/town_toy.py').read().rsplit("s.render.filepath", 1)[0]
sys.argv = ['town_toy.py', shot]
g = {'__name__': 'scene'}; exec(compile(src, 'town_toy.py', 'exec'), g)
bpy = g['bpy']; s = bpy.context.scene
s.render.resolution_x, s.render.resolution_y = 540, 960
s.cycles.samples = 10; s.cycles.use_denoising = True
s.frame_start, s.frame_end = 1, N
roots = [o for o in s.objects if o.type == 'EMPTY' and o.parent is None and any(c.type == 'EMPTY' for c in o.children)]
for ci, r in enumerate(roots):
    hips = sorted([c for c in r.children if c.type == 'EMPTY' and abs(c.location.z - 2.0) < 0.01], key=lambda c: c.location.x)
    shs = sorted([c for c in r.children if c.type == 'EMPTY' and abs(c.location.z - 3.85) < 0.01], key=lambda c: c.location.x)
    base_leg = abs(hips[0].rotation_euler.x) if hips else 0
    walk = base_leg > 0.1
    amp_leg = math.radians(32) if walk else math.radians(5)
    amp_arm = math.radians(38) if walk else math.radians(9)
    ph = ci * 1.7; z0 = r.location.z
    for f in range(1, N + 2):
        t = 2 * math.pi * (f - 1) / N + ph; sw = math.sin(t)
        for k, h in enumerate(hips):
            sgn = 1 if k == 0 else -1
            h.rotation_euler.x = (0 if walk else h.rotation_euler.x * 0) + sgn * amp_leg * sw
            h.keyframe_insert('rotation_euler', index=0, frame=f)
        for k, a in enumerate(shs):
            if not hasattr(a, '_b'): pass
            sgn = -1 if k == 0 else 1
            b = a.get('b0', a.rotation_euler.x); a['b0'] = b
            a.rotation_euler.x = b + sgn * (math.radians(2) if abs(b) > 1.0 else amp_arm) * sw
            a.keyframe_insert('rotation_euler', index=0, frame=f)
        r.location.z = z0 + (0.12 * abs(math.sin(t)) if walk else 0.04 * (1 + math.sin(2 * t)))
        r.keyframe_insert('location', index=2, frame=f)
s.render.filepath = f'/home/claude/space/anim/{shot}_'
s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 92
bpy.ops.render.render(animation=True)
