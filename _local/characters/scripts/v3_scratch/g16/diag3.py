import bpy, sys, numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g16")
import g16lib as G
bpy.ops.wm.open_mainfile(filepath=G.P+"export/garments/v15/v15_work.blend")
arm=bpy.data.objects["root"]; S=-0.05525
print("ARM", arm.scale[:], arm.location[:], arm.matrix_world.to_scale()[:])
b=bpy.data.objects["Body"]
for pose in ("rest","test","test2","rest"):
    G.set_named_pose(arm,pose)
    V,_=G.arrays(b,posed=True)
    print("BB",pose, np.round(V.min(0)*100,1), np.round(V.max(0)*100,1), np.round(V.mean(0)*100,2))
    for n in ("pelvis","spine_03","spine_05","neck_01","upperarm_l","hand_l","foot_l"):
        print("  BONE",n,np.round(G.bone_posed(arm,n)*100,1))
