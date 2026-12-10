import bpy, sys, numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g16")
import g16lib as G
bpy.ops.wm.open_mainfile(filepath=G.P+"export/garments/v15/v15_work.blend")
arm=bpy.data.objects["root"]; S=-0.05525
ob={k:bpy.data.objects[n] for k,n in (("body","Body"),("blouse","Blouse"),("cardigan","Cardigan"),("trousers","Trousers"))}
for o in ob.values(): o.hide_viewport=False; o.hide_set(False)
G.C.reset_pose(arm); bpy.context.view_layer.update()
for s_ in "lr": print("UA",s_,(G.bone_w(arm,"upperarm_"+s_)*100).round(1))
BV,BT=G.arrays(ob["body"]); bt=G.bvh(BV,BT)
WB,bn=G.weight_matrix(ob["body"])
armg=[i for i,n in enumerate(bn) if any(n.startswith(p) for p in ("upperarm","lowerarm","hand","thumb","index","middle","ring","pinky"))]
bodyarm=WB[:,armg].sum(1)>0.5
def classify(tag,V):
    o=ob[tag]; W,gn=G.weight_matrix(o)
    ag=[i for i,n in enumerate(gn) if any(n.startswith(p) for p in ("upperarm","lowerarm","hand"))]
    return W[:,ag].sum(1)>0.5
def report(tag,lab):
    V=G.arrays(ob[tag])[0]; H=(V[:,2]-S)*100; sl=classify(tag,V)
    G.set_named_pose(arm,"test2")
    PB,PT=G.arrays(ob["body"],posed=True); tr=G.bvh(PB,PT)
    PV=G.arrays(ob[tag],posed=True)[0]
    d,_,near=G.signed_dist(tr,PV,0.05); d*=100
    pit=~np.isnan(d)
    for s,sg in (("L",1),("R",-1)):
        Ap=G.bone_w(arm,"upperarm_"+s.lower())+np.array([-sg*0.025,0,-0.075])
        pp=pit&(np.linalg.norm(V-Ap,axis=1)<0.08)
        for nm,mm in (("sleeve",pp&sl),("trunk",pp&~sl)):
            dd=d[mm]
            if len(dd)==0: continue
            print("PIT",lab,tag,s,nm,int(mm.sum()),"neg",int((dd<0).sum()),"<0.8",int((dd<0.8).sum()),"min %.2f"%dd.min())
    G.C.reset_pose(arm); bpy.context.view_layer.update()
for tag in ("cardigan","blouse"): report(tag,"base")
for k in (4,8):
  for tag in ("cardigan","blouse"):
    o=ob[tag]; V=G.arrays(o)[0]; H=(V[:,2]-S)*100
    W0,gn=G.weight_matrix(o)
    Wt,dist=G.transfer_body_weights(arm,ob["body"],BV,BT,bt,o,V)
    al=np.clip((H-92)/6,0,1)*(1-np.clip((H-128)/4,0,1))*(np.abs(V[:,0])>0.06)*(Wt.sum(1)>0.5)
    W=G.limit_norm(al[:,None]*Wt+(1-al[:,None])*W0,k)
    G.set_weights(o,W,np.where(al>0)[0])
    report(tag,"xfer%d"%k)
  bpy.ops.wm.revert_mainfile() if False else None
  if k==4:
    bpy.ops.wm.open_mainfile(filepath=G.P+"export/garments/v15/v15_work.blend")
    arm=bpy.data.objects["root"]
    ob={k2:bpy.data.objects[n] for k2,n in (("body","Body"),("blouse","Blouse"),("cardigan","Cardigan"),("trousers","Trousers"))}
    for o in ob.values(): o.hide_viewport=False; o.hide_set(False)
