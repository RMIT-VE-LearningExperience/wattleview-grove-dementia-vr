import bpy, sys, numpy as np
SC = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/"
sys.path.insert(0, SC + "g17"); sys.path.insert(0, SC + "g21")
import g17lib as G, g21lib as L
bpy.ops.wm.open_mainfile(filepath=G.P + "export/garments/v17/v17_work.blend")
arm = bpy.data.objects["root"]; o = bpy.data.objects["Cardigan"]
V0 = np.array([v.co[:] for v in o.data.vertices]); H0 = (V0[:, 2] + 0.05525) * 100
w = np.load(SC + "g17/v17_w.npy")
L.set_ue_pose(arm, 150); P, _ = G.arrays(o, posed=True)
ph = (P[:, 2] + 0.05525) * 100
for xc, hc in ((-4, 107), (-4, 103), (4, 107), (-9, 106)):
    m = (np.abs(P[:, 0] * 100 - xc) < 0.5) & (np.abs(ph - hc) < 0.5) & (w > 0)
    i = np.where(m)[0]; o_ = np.argsort(P[i, 1])
    print("P5", xc, hc, [(round(-P[k, 1] * 100, 2), round(H0[k], 1), round(float(w[k]), 2)) for k in i[o_]])
