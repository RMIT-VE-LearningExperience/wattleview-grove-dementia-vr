# G23 export: write v20 rest shape into the v16 Blouse, save v20b_work.blend + MariaElder_Blouse_v20.fbx (v16 export settings).
import bpy, sys, os, numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g23")
import g23lib as L
sys.path.insert(0, L.P + "scripts/garments/v14")
import v8common as C
OUTD = L.P + "export/garments/v20b/"
bpy.ops.wm.open_mainfile(filepath=L.P + "export/garments/v16/v16_work.blend")
arm = bpy.data.objects["root"]; bl = bpy.data.objects["Blouse"]
V2 = np.load(L.G23 + "v20_blouse_rest.npy")
Mi = np.linalg.inv(np.array(bl.matrix_world))
bl.data.vertices.foreach_set("co", np.ascontiguousarray(V2 @ Mi[:3, :3].T + Mi[:3, 3]).ravel()); bl.data.update()
chk = L.coords(bl); print("WRITE err cm", np.abs(chk - V2).max() * 100)
os.makedirs(OUTD, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUTD + "v20b_work.blend", copy=True)
C.export_fbx(arm, [bl], OUTD + "MariaElder_Blouse_v20.fbx")
print("EXPORT DONE")
