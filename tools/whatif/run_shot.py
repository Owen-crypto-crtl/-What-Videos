import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
key, dur, out = args[0], float(args[1]), args[2]
res = (int(args[3]), int(args[4])) if len(args) > 4 else (540, 960); spp = int(args[5]) if len(args) > 5 else 5
frame = float(args[6]) if len(args) > 6 else None
import kit2; kit2.FPS = int(os.environ.get('FPS', '24'))
import importlib; SHOTS = importlib.import_module(os.environ.get('SHOTMOD', 'patrick_shots')).SHOTS
import bpy
t = time.time(); s = kit2.setup(res, spp, kit2.FPS); SHOTS[key](dur); print('BUILD', key, round(time.time() - t, 1))
os.makedirs(out, exist_ok=True)
if frame is not None:
    f = max(1, int(frame * kit2.FPS)); s.frame_set(f); s.render.filepath = os.path.join(out, key + '.jpg'); bpy.ops.render.render(write_still=True)
else:
    s.render.use_overwrite = False          # resume: skip frames already on disk
    kit2.render(out, dur, kit2.FPS)
print('DONE', key, round(time.time() - t, 1))
