import bpy, sys
import numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1])
for o in bpy.data.objects:
    s = o.type+" "+o.name
    if o.type=='MESH':
        me=o.data
        s += " v%d f%d tris%d mats=%s vg=%d mods=%s parent=%s" % (len(me.vertices), len(me.polygons), sum(len(p.vertices)-2 for p in me.polygons), [m.name if m else None for m in me.materials], len(o.vertex_groups), [(m.type, getattr(m,'object',None) and m.object.name) for m in o.modifiers], o.parent and o.parent.name)
        s += " uv=%s scale=%s" % ([u.name for u in me.uv_layers], tuple(o.scale))
        mi = np.zeros(len(me.polygons), int); me.polygons.foreach_get("material_index", mi)
        s += " matcounts=%s" % np.bincount(mi).tolist()
        co = np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co", co); co=co.reshape(-1,3)
        s += " bbox=%s %s" % (co.min(0).round(3).tolist(), co.max(0).round(3).tolist())
        s += " attrs=%s" % [a.name for a in me.attributes]
    print("OBJ", s)
