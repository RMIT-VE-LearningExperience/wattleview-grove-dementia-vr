import bpy, sys, numpy as np, json
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g16")
import g16lib as G
bpy.ops.wm.open_mainfile(filepath=G.P+"export/garments/v15/v15_work.blend")
arm=bpy.data.objects["root"]; S=-0.05525
ob={k:bpy.data.objects[n] for k,n in (("body","Body"),("blouse","Blouse"),("cardigan","Cardigan"),("trousers","Trousers"))}
for o in ob.values(): o.hide_viewport=False; o.hide_set(False)
for pose in ("rest","test","test2"):
    info=G.set_named_pose(arm,pose)
    objs={k:G.arrays(o,posed=True) for k,o in ob.items()}
    BV,BT=objs["body"]; tr=G.bvh(BV,BT)
    print("POSE",pose,info)
    for tag in ("cardigan","trousers","blouse"):
        V=objs[tag][0]
        d,_,_=G.signed_dist(tr,V,0.05); d=d*100
        neg=np.where(d<0)[0]
        H=(V[neg,2]-S)*100
        # cluster summary by h band and side
        bins={}
        for i,h in zip(neg,H):
            k=(int(h//5)*5, 'L' if V[i,0]>0.02 else ('R' if V[i,0]<-0.02 else 'C'), 'B' if V[i,1]>0 else 'F')
            b=bins.setdefault(k,[0,0.0]); b[0]+=1; b[1]=min(b[1],d[i])
        print("NEG",pose,tag,len(neg),"min %.2f"%np.nanmin(d), sorted([(k,v[0],round(v[1],2)) for k,v in bins.items()], key=lambda t:-t[1])[:14])
