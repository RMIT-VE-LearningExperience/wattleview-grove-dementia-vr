import bpy, sys, numpy as np
from collections import Counter
from mathutils.kdtree import KDTree
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g16")
import g16lib as G
bpy.ops.wm.open_mainfile(filepath=G.P+"export/garments/v15/v15_work.blend")
arm=bpy.data.objects["root"]; S=-0.05525
ob={k:bpy.data.objects[n] for k,n in (("body","Body"),("blouse","Blouse"),("cardigan","Cardigan"),("trousers","Trousers"))}
for o in ob.values(): o.hide_viewport=False; o.hide_set(False)
def domg(o):
    names=[g.name for g in o.vertex_groups]
    out=[]
    for v in o.data.vertices:
        gs=sorted(((g.weight,names[g.group]) for g in v.groups),reverse=True)
        out.append(gs[0][1] if gs else "-")
    return out
dB=domg(ob["body"]); 
rest={k:G.arrays(o) for k,o in ob.items()}
kd=KDTree(len(rest["body"][0]))
for i,p in enumerate(rest["body"][0]): kd.insert(p,i)
kd.balance()
ninf=Counter(len(v.groups) for v in ob["cardigan"].data.vertices); print("NINF card",sorted(ninf.items()))
ninf=Counter(len(v.groups) for v in ob["trousers"].data.vertices); print("NINF trou",sorted(ninf.items()))
ninf=Counter(len(v.groups) for v in ob["body"].data.vertices); print("NINF body",sorted(ninf.items()))
for tag in ("cardigan","trousers"):
    dG=domg(ob[tag]); Vr=rest[tag][0]
    for pose in ("test","test2"):
        G.set_named_pose(arm,pose)
        BV,BT=G.arrays(ob["body"],posed=True); tr=G.bvh(BV,BT)
        V=G.arrays(ob[tag],posed=True)[0]
        d,_,_=G.signed_dist(tr,V,0.05); d*=100
        neg=np.where((d<0)&(d>-3))[0]
        c=Counter()
        for i in neg:
            j=kd.find(Vr[i])[1]
            c[(dG[i],dB[j])]+=1
        H=(Vr[neg,2]-S)*100
        print("PK",tag,pose,len(neg),"h range",np.percentile(H,[5,50,95]).round(1) if len(neg) else None, c.most_common(12))
