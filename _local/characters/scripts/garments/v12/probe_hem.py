"""Probe: render the cardigan hem crop of v10_final.blend with the trousers / blouse hidden, to find the dark dashes."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import v8common as C
OUT = os.path.join(C.CHAR, "garments", "v10")
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "v10_final.blend"))
C.setup_render("WORKBENCH", 900, 1.0)
names = [o.name for o in bpy.data.objects if o.type == 'MESH']
h0 = {o.name: o.hide_render for o in bpy.data.objects}
print("MESHES", [(n, h0[n]) for n in names])
for tag, hide in (("all", []), ("notr", ["Trousers"]), ("nobl", ["Blouse"]), ("onlycar", [n for n in names if n != "Cardigan"])):
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.hide_render = h0[o.name] or o.name in hide
    C.shoot(os.path.join(OUT, "renders", "probe_hem_%s.png" % tag), 0, (0.0, 0, 0.93), 0.30, 600, 1.0)
