import bpy, sys, numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g16")
import g16lib as G
bpy.ops.wm.open_mainfile(filepath=G.P+"export/garments/v15/v15_work.blend")
arm=bpy.data.objects["root"]; S=-0.05525
b=bpy.data.objects["Body"]; b.hide_viewport=False; b.hide_set(False)
WB,bn=G.weight_matrix(b)
ag=[i for i,n in enumerate(bn) if any(n.startswith(p) for p in ("upperarm","lowerarm","hand","thumb","index","middle","ring","pinky"))]
barm=WB[:,ag].sum(1)
RV,RT=G.arrays(b)
for pose in ("rest","test","test2"):
    G.set_named_pose(arm,pose)
    PB,PT=G.arrays(b,posed=True)
    trunkT=PT[barm[PT].mean(1)<0.5]
    tr=G.bvh(PB,trunkT)
    H=(RV[:,2]-S)*100
    for s,sg in (("L",1),("R",-1)):
        sel=np.where((barm>0.5)&(np.sign(RV[:,0])==sg)&(H>70)&(H<120))[0]
        d,_,_=G.signed_dist(tr,PB[sel],0.1); d*=100
        for lo,hi in ((100,120),(85,100),(70,85)):
            m=(H[sel]>=lo)&(H[sel]<hi)&~np.isnan(d)
            if m.any(): print("GAP",pose,s,"h%d-%d"%(lo,hi),"min %.2f"%d[m].min(),"n<0",int((d[m]<0).sum()),"n<2",int((d[m]<2).sum()))
    G.C.reset_pose(arm)
