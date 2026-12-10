import bpy, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gcommon as G
G.reset_scene()
body, L = G.load_body(os.path.join(G.CHAR, "export", "MariaElder_body.fbx"))
for k, v in sorted(L.items()):
    print("L", k, tuple(round(x, 3) for x in v) if hasattr(v, "x") else round(v, 3))
vs = [v.co for v in body.data.vertices]
for z in [0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 1.00, 1.05, 1.10, 1.13, 1.16, 1.19, 1.22, 1.25]:
    b = [v for v in vs if abs(v.z - z) < 0.004]
    t = [v for v in b if abs(v.x) < 0.24]
    if not b: continue
    xs = sorted(v.x for v in b)
    print("Z %.2f  allx %.3f..%.3f  torso(|x|<.24) x %.3f..%.3f y %.3f..%.3f" % (z, xs[0], xs[-1],
          min(v.x for v in t), max(v.x for v in t), min(v.y for v in t), max(v.y for v in t)))
# torso width excluding arm: x where gap appears
for z in [0.95, 1.00, 1.05, 1.10, 1.15]:
    b = sorted(v.x for v in vs if abs(v.z - z) < 0.004 and v.x > 0)
    gaps = [(b[i], b[i+1]) for i in range(len(b)-1) if b[i+1]-b[i] > 0.01]
    print("gaps +x at", z, [(round(a,3), round(c,3)) for a, c in gaps])
