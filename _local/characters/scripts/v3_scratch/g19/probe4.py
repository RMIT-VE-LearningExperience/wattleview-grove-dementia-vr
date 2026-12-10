import bpy, sys, numpy as np
SC = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/"
sys.path.insert(0, SC + "g17"); sys.path.insert(0, SC + "g19")
import g17lib as G, g19lib as L
EX = G.P + "export/garments/"
T = np.load(SC + "g19/t_target_f150.npy")
out = {}
for k in ("v17", "v19"):
    bpy.ops.wm.open_mainfile(filepath=EX + k + "/" + k + "_work.blend")
    arm = bpy.data.objects["root"]; o = bpy.data.objects["Cardigan"]
    L.set_ue_pose(arm, 150); bpy.context.view_layer.update()
    out[k], _ = G.arrays(o, posed=True)
out["tgt"] = T
w = np.load(SC + "g17/v17_w.npy")
for xc in (5.0, 8.0):
    print("P4 column x=%.0f cm   h : front(-y cm) v17 / target / v19" % xc)
    for h in np.arange(94, 112.1, 1.0):
        row = []
        for k in ("v17", "tgt", "v19"):
            P = out[k]; ph = (P[:, 2] + 0.05525) * 100
            m = (np.abs(P[:, 0] * 100 - xc) < 0.6) & (np.abs(ph - h) < 0.5) & (w > 0.3) & (P[:, 1] < -0.05)
            row.append(round(float((-P[m, 1]).max() * 100), 2) if m.any() else None)
        print("P4", h, row)
