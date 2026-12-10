import bpy, sys, numpy as np
from mathutils import Vector
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g16")
import g16lib as G
bpy.ops.wm.open_mainfile(filepath=G.P+"export/garments/v15/v15_work.blend")
arm=bpy.data.objects["root"]; S=-0.05525
b=bpy.data.objects["Body"]; b.hide_viewport=False; b.hide_set(False)
WB,bn=G.weight_matrix(b)
ag=[i for i,n in enumerate(bn) if any(n.startswith(p) for p in ("upperarm","lowerarm","hand","thumb","index","middle","ring","pinky"))]
barm=WB[:,ag].sum(1)
RV,RT=G.arrays(b); H=(RV[:,2]-S)*100
for pose in ("rest","test","test2"):
    G.set_named_pose(arm,pose)
    PB,PT=G.arrays(b,posed=True)
    armT=PT[barm[PT].mean(1)>0.5]
    tr=G.bvh(PB,armT)
    # trunk vertex normals approx: posed mesh normals
    dg=bpy.context.evaluated_depsgraph_get(); e=b.evaluated_get(dg); me=e.to_mesh()
    N=np.array([v.normal[:] for v in me.vertices]); e.to_mesh_clear()
    for s,sg in (("L",1),("R",-1)):
        sel=np.where((barm<0.05)&(np.sign(RV[:,0])==sg)&(H>88)&(H<118)&(sg*N[:,0]>0.7))[0]
        g=[]
        for i in sel:
            loc,n,fi,d=tr.ray_cast(Vector(PB[i]+N[i]*1e-4),Vector(N[i]),0.10)
            g.append(d*100 if loc is not None else np.nan)
        g=np.array(g); hs=H[sel]
        for lo,hi in ((110,118),(102,110),(94,102),(88,94)):
            m=(hs>=lo)&(hs<hi)&~np.isnan(g)
            print("GAP2",pose,s,"h%d-%d"%(lo,hi),"n",int(m.sum()),"min %.2f p10 %.2f med %.2f"%(g[m].min(),np.percentile(g[m],10),np.median(g[m])) if m.any() else "-")
    G.C.reset_pose(arm)
for s in "lr":
    print("ARMANG",s)
