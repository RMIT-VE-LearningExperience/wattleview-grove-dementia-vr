import bpy, sys, numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g19")
import g19lib as L
bpy.ops.wm.open_mainfile(filepath=L.P + "export/garments/v17/v17_work.blend")
arm = bpy.data.objects["root"]
S = L.set_ue_pose(arm, 150)
print("P1 pose_err", L.check_pose(arm, S))
h = arm.matrix_world @ arm.pose.bones["head"].head
print("P1 head blender->UE cm", h.x * 100, -h.y * 100, h.z * 100)
# numpy LBS vs evaluated armature modifier on Cardigan
o = bpy.data.objects["Cardigan"]
V = np.array([v.co[:] for v in o.data.vertices]); gi = {g.index: g.name for g in o.vertex_groups}
X = np.zeros((len(V), 3)); ws = np.zeros(len(V))
for v in o.data.vertices:
    for g in v.groups:
        n = gi[g.group]
        if n in S and g.weight > 0:
            X[v.index] += g.weight * (S[n][:3, :3] @ V[v.index] + S[n][:3, 3]); ws[v.index] += g.weight
X /= ws[:, None]
dg = bpy.context.evaluated_depsgraph_get(); m = o.evaluated_get(dg).to_mesh()
E = np.array([v.co[:] for v in m.vertices])
print("P1 lbs_vs_eval_cm", np.abs(E - X).max() * 100)
