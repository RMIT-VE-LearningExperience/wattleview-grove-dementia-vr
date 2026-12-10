"""Probe the body FBX: hierarchy, scales, bounds, bones, boundary loops, edge lengths.
Run: blender -b -P probe_body.py -- <body.fbx>"""
import bpy, sys, bmesh, statistics
from mathutils import Vector
path = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=path, use_anim=False)
for o in bpy.data.objects:
    print("OBJ", o.name, o.type, "parent", o.parent.name if o.parent else None, "scale", tuple(round(s, 4) for s in o.scale),
          "loc", tuple(round(s, 4) for s in o.location), "rot", tuple(round(s, 4) for s in o.rotation_euler))
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
body = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.vertices))
print("bones", len(arm.data.bones), "verts", len(body.data.vertices), "faces", len(body.data.polygons),
      "vgroups", len(body.vertex_groups), "mats", [m.name for m in body.data.materials])
mw = body.matrix_world
P = [mw @ v.co for v in body.data.vertices]
for i, n in enumerate("xyz"):
    print("bound", n, round(min(p[i] for p in P), 4), round(max(p[i] for p in P), 4))
AW = arm.matrix_world
for n in ["root", "pelvis", "spine_01", "spine_03", "spine_05", "neck_01", "neck_02", "head", "clavicle_l", "upperarm_l",
          "lowerarm_l", "hand_l", "middle_01_l", "thigh_l", "calf_l", "foot_l", "ball_l", "clavicle_r", "upperarm_r", "lowerarm_r", "hand_r"]:
    b = arm.data.bones.get(n)
    if b:
        print("BONE", n, "head", tuple(round(c, 4) for c in AW @ b.head_local), "tail", tuple(round(c, 4) for c in AW @ b.tail_local),
              "parent", b.parent.name if b.parent else None)
print("root bones", [b.name for b in arm.data.bones if b.parent is None])
bm = bmesh.new(); bm.from_mesh(body.data); bm.transform(mw)
el = [e.calc_length() for e in bm.edges]
print("edge len median %.4f p10 %.4f p90 %.4f" % (statistics.median(el), sorted(el)[len(el)//10], sorted(el)[len(el)*9//10]))
print("face sides", {k: sum(1 for f in bm.faces if len(f.verts) == k) for k in (3, 4, 5)})
bnd = [e for e in bm.edges if e.is_boundary]
print("boundary edges", len(bnd))
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0002 * 100)
bnd = [e for e in bm.edges if e.is_boundary]
# loops
seen = set(); loops = []
for e in bnd:
    if e in seen: continue
    stack = [e]; comp = []
    while stack:
        x = stack.pop()
        if x in seen: continue
        seen.add(x); comp.append(x)
        for v in x.verts:
            for y in v.link_edges:
                if y.is_boundary and y not in seen: stack.append(y)
    vs = {v for x in comp for v in x.verts}
    loops.append((len(comp), min(v.co.z for v in vs), max(v.co.z for v in vs), min(v.co.y for v in vs), max(v.co.y for v in vs), min(v.co.x for v in vs), max(v.co.x for v in vs)))
print("boundary after weld", len(bnd), "loops", len(loops))
for l in sorted(loops, key=lambda l: -l[0])[:10]:
    print("LOOP n %d z %.2f..%.2f y %.2f..%.2f x %.2f..%.2f" % l)
# front neck: lowest front-centre vertex top
fr = [p for p in P if abs(p.x) < 2 and p.y < 0 and p.z > 120]
print("front centre top z", max(p.z for p in fr) if fr else None)
bk = [p for p in P if abs(p.x) < 2 and p.y > 0 and p.z > 120]
print("back centre top z", max(p.z for p in bk) if bk else None)
print("vg sample", [vg.name for vg in body.vertex_groups][:60])
