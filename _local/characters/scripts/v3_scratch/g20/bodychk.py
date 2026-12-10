import bpy, sys, numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g20")
import g20lib as L
bpy.ops.wm.open_mainfile(filepath=L.P + "export/garments/v16/v16_work.blend")
B = L.coords(bpy.data.objects["Body"])
before = set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=L.P + "export/MariaElder_R3N_body.fbx", use_anim=False)
m = max((o for o in bpy.data.objects if o not in before and o.type == 'MESH'), key=lambda o: len(o.data.vertices))
for md in m.modifiers: md.show_viewport = False
bpy.context.view_layer.update()
R = L.coords(m)
print("BC", len(B), len(R), "maxdiff cm" , np.abs(B - R).max() * 100 if len(B) == len(R) else "n/a", "zmax", B[:, 2].max(), R[:, 2].max())
