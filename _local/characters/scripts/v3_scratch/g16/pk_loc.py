import bpy, sys, numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g16")
import g16lib as G
bpy.ops.wm.open_mainfile(filepath=G.P+"export/garments/v15/v15_work.blend")
arm=bpy.data.objects["root"]; S=-0.05525
ob={k:bpy.data.objects[n] for k,n in (("body","Body"),("blouse","Blouse"),("cardigan","Cardigan"),("trousers","Trousers"))}
for o in ob.values(): o.hide_viewport=False; o.hide_set(False)
G.C.reset_pose(arm); bpy.context.view_layer.update()
R={k:G.arrays(ob[k])[0] for k in ob}
BV=R["body"]
for tag in ("trousers","cardigan","blouse"):
    V=R[tag]; H=(V[:,2]-S)*100
    for pose in ("rest","test","test2"):
        G.set_named_pose(arm,pose)
        d,_=G.poke(ob[tag],ob["body"]); d*=100
        m=~np.isnan(d)&(d<0)&(d>-3)
        if not m.any(): print("PL",tag,pose,0); continue
        x=V[m,0]*100; y=V[m,1]*100; h=H[m]
        # angle around trunk centre (y=-5)
        ang=np.degrees(np.arctan2(np.abs(x),-(y+5)))  # 0=front,180=back
        hb=np.histogram(h,bins=[0,40,60,70,80,90,100,110,120,130,160])[0]
        ab=np.histogram(ang,bins=[0,45,90,135,180])[0]
        print("PL",tag,pose,int(m.sum()),"min %.2f"%d[m].min(),"h",hb.tolist(),"ang F/FS/BS/B",ab.tolist(),"|x|med %.1f"%np.median(np.abs(x)))
        if pose=="test2" and tag!="trousers":
            pit=m&(H>100)&(H<125)&(np.abs(V[:,0])>0.12)
            for s,sg in (("L",1),("R",-1)):
                pp=pit&(np.sign(V[:,0])==sg)
                print("PIT",tag,s,int(pp.sum()), "min %.2f"%(d[pp].min() if pp.any() else 0))
    G.C.reset_pose(arm)
