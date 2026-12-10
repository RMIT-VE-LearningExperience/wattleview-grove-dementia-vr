import bpy, sys, numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g16")
import g16lib as G
bpy.ops.wm.open_mainfile(filepath=G.P+"export/garments/v15/v15_work.blend")
arm=bpy.data.objects["root"]; S=-0.05525
ob={k:bpy.data.objects[n] for k,n in (("body","Body"),("blouse","Blouse"),("cardigan","Cardigan"),("trousers","Trousers"))}
for o in ob.values(): o.hide_viewport=False; o.hide_set(False)
WB,bn=G.weight_matrix(ob["body"])
ag=[i for i,n in enumerate(bn) if any(n.startswith(p) for p in ("upperarm","lowerarm","hand","thumb","index","middle","ring","pinky"))]
barm=WB[:,ag].sum(1)
for tag in ("trousers","cardigan"):
    W,gn=G.weight_matrix(ob[tag]); gag=[i for i,n in enumerate(gn) if any(n.startswith(p) for p in ("upperarm","lowerarm","hand"))]
    gsl=W[:,gag].sum(1)>0.5
    for pose in ("rest","test","test2"):
        G.set_named_pose(arm,pose)
        PB,PT=G.arrays(ob["body"],posed=True); tr=G.bvh(PB,PT)
        PV=G.arrays(ob[tag],posed=True)[0]
        neg=[];
        cnt={"g-sleeve/b-arm":0,"g-sleeve/b-trunk":0,"g-trunk/b-arm":0,"g-trunk/b-trunk":0}; mins={k:0 for k in cnt}
        for i,p in enumerate(PV):
            loc,n,fi,dd=tr.find_nearest(p,0.05)
            if loc is None: continue
            s=(np.array(p)-np.array(loc[:]))@np.array(n[:])
            if s>=0 or dd>0.03: continue
            ba=barm[PT[fi]].mean()>0.5
            k=("g-sleeve" if gsl[i] else "g-trunk")+"/"+("b-arm" if ba else "b-trunk")
            cnt[k]+=1; mins[k]=min(mins[k],-dd*100)
        print("WHO",tag,pose,cnt,{k:round(v,2) for k,v in mins.items()})
    G.C.reset_pose(arm)
