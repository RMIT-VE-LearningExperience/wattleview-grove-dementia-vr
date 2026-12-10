import bpy, numpy as np
P="C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/"
O=P+"scripts/v3_scratch/g16/"
for tag,f in (("v14",P+"garments/v14/v14_final.blend"),("v15",P+"export/garments/v15/v15_work.blend")):
    bpy.ops.wm.open_mainfile(filepath=f)
    for n in ("Blouse","Cardigan","Trousers"):
        o=bpy.data.objects[n]
        np.save(O+"%s_%s.npy"%(tag,n),np.array([v.co[:] for v in o.data.vertices]))
        print("DUMP",tag,n,len(o.data.vertices),[m.name for m in o.data.materials],len(o.vertex_groups), np.array(o.matrix_world).round(3).tolist()==np.eye(4).tolist())
