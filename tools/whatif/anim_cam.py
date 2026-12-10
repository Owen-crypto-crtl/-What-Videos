# Roblox-style limb animation + real 3D camera moves for one town shot.
# Usage: python3 anim_cam.py <shot> <seconds> <move> [fps] [outdir]
import sys, math
sys.path.insert(0, '/home/claude/space')
import toy
from mathutils import Vector, Matrix
shot, secs, move = sys.argv[1], float(sys.argv[2]), sys.argv[3]
FPS = int(sys.argv[4]) if len(sys.argv) > 4 else 15
OUT = sys.argv[5] if len(sys.argv) > 5 else '/home/claude/space/cam'
CAM = {}
_orig = toy.camera
def cam_wrap(loc, target, lens=32):
    c = _orig(loc, target, lens); CAM.update(obj=c, loc=Vector(loc), tgt=Vector(target)); return c
toy.camera = cam_wrap
src = open('/home/claude/space/town_toy.py').read().rsplit("s.render.filepath", 1)[0]
sys.argv = ['town_toy.py', shot]
g = {'__name__': 'scene'}; exec(compile(src, 'town_toy.py', 'exec'), g)
bpy = g['bpy']; s = bpy.context.scene
s.render.resolution_x, s.render.resolution_y = 540, 960
s.cycles.samples = 6; s.cycles.use_denoising = True
s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 1; s.cycles.transparent_max_bounces = 2
N = max(2, int(round(secs * FPS)))
P = max(6, int(round(0.67 * FPS)))          # limb cycle length (~0.67 s)
s.frame_start, s.frame_end = 1, N
roots = [o for o in s.objects if o.type == 'EMPTY' and o.parent is None and any(c.type == 'EMPTY' for c in o.children)]
for ci, r in enumerate(roots):
    hips = sorted([c for c in r.children if c.type == 'EMPTY' and abs(c.location.z - 2.0) < 0.01], key=lambda c: c.location.x)
    shs = sorted([c for c in r.children if c.type == 'EMPTY' and abs(c.location.z - 3.85) < 0.01], key=lambda c: c.location.x)
    walk = bool(hips) and abs(hips[0].rotation_euler.x) > 0.1
    amp_leg = math.radians(32) if walk else math.radians(5)
    amp_arm = math.radians(38) if walk else math.radians(9)
    ph = ci * 1.7; z0 = r.location.z
    arm0 = [a.rotation_euler.x for a in shs]
    for f in range(1, N + 1):
        t = 2 * math.pi * (f - 1) / P + ph; sw = math.sin(t)
        for k, h in enumerate(hips):
            h.rotation_euler.x = (1 if k == 0 else -1) * amp_leg * sw
            h.keyframe_insert('rotation_euler', index=0, frame=f)
        for k, a in enumerate(shs):
            b = arm0[k]
            a.rotation_euler.x = b + (-1 if k == 0 else 1) * (math.radians(2) if abs(b) > 1.0 else amp_arm) * sw
            a.keyframe_insert('rotation_euler', index=0, frame=f)
        r.location.z = z0 + (0.12 * abs(math.sin(t)) if walk else 0.04 * (1 + math.sin(2 * t)))
        r.keyframe_insert('location', index=2, frame=f)
# ---- camera move ----
c, L0, T = CAM['obj'], CAM['loc'], CAM['tgt']
fwd = (T - L0); up = Vector((0, 0, 1)); right = fwd.cross(up).normalized()
def ease(u): return u * u * (3 - 2 * u)
def rotz(v, a): return Matrix.Rotation(a, 3, 'Z') @ v
for f in range(1, N + 1):
    u = ease((f - 1) / max(1, N - 1)); tg = T.copy()
    if move == 'push':    loc = L0 + fwd * 0.30 * u
    elif move == 'pushfast': loc = L0 + fwd * 0.45 * ease(min(1, (f - 1) / max(1, 0.35 * N)))
    elif move == 'pull':  loc = L0 + fwd * 0.30 * (1 - u)
    elif move == 'orbitL': loc = T + rotz(L0 - T, math.radians(14) * u) + fwd * 0.10 * u
    elif move == 'orbitR': loc = T + rotz(L0 - T, -math.radians(14) * u) + fwd * 0.10 * u
    elif move == 'crane': loc = L0 + Vector((0, 0, 1.4)) * u + fwd * 0.12 * u; tg = T + Vector((0, 0, -0.3)) * u
    elif move == 'dolly': loc = L0 + right * 1.6 * (u - 0.5); tg = T + right * 0.6 * (u - 0.5)
    else: loc = L0
    tt = (f - 1) / FPS   # tiny handheld drift so nothing is ever perfectly still
    loc = loc + Vector((0.025 * math.sin(tt * 1.7), 0.02 * math.sin(tt * 1.3 + 1), 0.02 * math.sin(tt * 2.1 + 2)))
    c.location = loc; c.rotation_euler = (tg - loc).to_track_quat('-Z', 'Y').to_euler()
    c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_euler', frame=f)
import os; os.makedirs(OUT, exist_ok=True)
s.render.filepath = f'{OUT}/{shot}_'
s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 90
if len(sys.argv) > 1 and sys.argv[-1] == 'test':
    pass
bpy.ops.render.render(animation=True)
