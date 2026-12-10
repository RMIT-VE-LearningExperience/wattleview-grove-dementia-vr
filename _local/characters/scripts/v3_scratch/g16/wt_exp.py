import bpy, sys, numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g16")
import g16lib as G
A = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=G.P+"export/garments/v15/v15_work.blend")
arm=bpy.data.objects["root"]; S=-0.05525
ob={k:bpy.data.objects[n] for k,n in (("body","Body"),("blouse","Blouse"),("cardigan","Cardigan"),("trousers","Trousers"))}
for o in ob.values(): o.hide_viewport=False; o.hide_set(False)
G.C.reset_pose(arm); bpy.context.view_layer.update()
BV,BT=G.arrays(ob["body"]); bt=G.bvh(BV,BT)
def stats(tag):
    out=[]
    for pose in ("rest","test","test2"):
        G.set_named_pose(arm,pose)
        d,_=G.poke(ob[tag],ob["body"])
        d=d*100; ok=~np.isnan(d)&(d>-3)
        out.append("%s n=%d min=%.2f"%(pose,int((d[ok]<0).sum()),np.nanmin(d[ok])))
    G.C.reset_pose(arm); bpy.context.view_layer.update()
    return out
for tag in ("trousers","cardigan"):
    print("BASE",tag,stats(tag))
mode=A[0] if A else "full"
for tag in ("trousers","cardigan"):
    o=ob[tag]; V=G.arrays(o)[0]
    W0,gn=G.weight_matrix(o)
    Wt,dist=G.transfer_body_weights(arm,ob["body"],BV,BT,bt,o,V)
    H=(V[:,2]-S)*100
    if tag=="trousers":
        al=np.ones(len(V)) if mode=="full" else G.np.clip((H-55)/6,0,1)
    else:
        al=1-np.clip((np.nan_to_num(dist,nan=1)-0.025)/0.02,0,1)
    al=al*(Wt.sum(1)>0.5)
    W=G.limit_norm(al[:,None]*Wt+(1-al[:,None])*W0,4)
    rows=np.where(al>0)[0]
    G.set_weights(o,W,rows)
    print("XFER",tag,len(rows))
    print("NEW",tag,stats(tag))
