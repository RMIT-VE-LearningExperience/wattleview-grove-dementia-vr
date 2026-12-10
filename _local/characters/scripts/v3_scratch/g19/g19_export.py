import bpy, sys, os
SC = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/"
sys.path.insert(0, SC + "g17")
import g17lib as G
OUTD = G.P + "export/garments/v19/"
bpy.ops.wm.open_mainfile(filepath=OUTD + "v19_work.blend")
arm = bpy.data.objects["root"]; o = bpy.data.objects["Cardigan"]
G.C.reset_pose(arm); bpy.context.view_layer.update()
G.C.export_fbx(arm, [o], OUTD + "MariaElder_Cardigan_v19.fbx")
print("G19 EXPORT DONE")
