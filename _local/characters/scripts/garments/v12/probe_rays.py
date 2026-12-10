"""Probe: front rays over the cardigan hem region of v10_finish.blend (rest). Which object is hit first?"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
import v8common as C
OUT = os.path.join(C.CHAR, "garments", "v10")
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, sys.argv[sys.argv.index("--") + 1]))
if "--noarm" in sys.argv:
    for o in bpy.data.objects:
        for md in o.modifiers:
            if md.type == "ARMATURE":
                md.show_viewport = False
    bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
sc = bpy.context.scene
for o in bpy.data.objects:
    if o.type == 'MESH':
        print("OBJ", o.name, o.hide_render, o.hide_viewport, o.hide_get())
hits = {}
for az in (0, 180, 90, -90):
    import math
    a = math.radians(az)
    d = Vector((-math.sin(a), math.cos(a), 0))
    for z in np.arange(0.80, 1.30, 0.002):
        for t in np.arange(-0.25, 0.25, 0.002):
            side = Vector((math.cos(a), math.sin(a), 0))
            o = Vector((0, 0, z)) - d * 1.0 + side * t
            r = sc.ray_cast(dg, o, d)
            if r[0] and r[4].name in ("Trousers", "Blouse", "Trouser_waistband"):
                if r[4].name == "Blouse" and z > 1.0 and az == 0 and abs(t) < 0.14:
                    continue          # the V
                hits.setdefault((az, r[4].name), []).append((round(z * 100, 1), round(t * 100, 1), r[3]))
for k, v in hits.items():
    zs = sorted(set(h[0] for h in v))
    print("HIT", k, len(v), "z cm:", zs[:40], "faces:", sorted(set(h[2] for h in v))[:20])
# multi-hit listing along the front rays that hit the trousers above 85 cm
for (az, name), v in hits.items():
    if az != 0 or name != "Trousers":
        continue
    for z, t, f in v:
        if z < 85:
            continue
        o = Vector((t / 100, -1.0, z / 100)); seq = []
        for _ in range(6):
            r = sc.ray_cast(dg, o, Vector((0, 1, 0)))
            if not r[0]:
                break
            seq.append((r[4].name, round(r[1].y * 100, 2), round(r[2].y, 2)))
            o = r[1] + Vector((0, 1e-4, 0))
        print("SEQ", z, t, seq)
        break
