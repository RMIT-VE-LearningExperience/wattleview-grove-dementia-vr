import bpy, sys
for o in bpy.data.objects:
    extra = ""
    if o.type == 'MESH':
        extra = "v=%d mats=%s vg=%d uv=%s mods=%s par=%s" % (len(o.data.vertices), [m.name if m else None for m in o.data.materials], len(o.vertex_groups), [u.name for u in o.data.uv_layers], [(m.type, getattr(m,'object',None) and m.object.name) for m in o.modifiers], o.parent and o.parent.name)
        extra += " sk=%s" % (o.data.shape_keys and [k.name for k in o.data.shape_keys.key_blocks])
    print("PRB", o.name, o.type, tuple(round(s,4) for s in o.scale), o.hide_render, extra)
