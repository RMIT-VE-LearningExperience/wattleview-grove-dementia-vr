import bpy, sys, numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g15")
import g15lib as G
bpy.ops.wm.open_mainfile(filepath="C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/garments/v14/v14_final.blend")
for n in ("Body","Blouse","Cardigan","Trousers","FitBody"):
    o=bpy.data.objects[n]; print("PRB2", n, [(m.type, m.show_viewport, m.show_render) for m in o.modifiers], o.hide_viewport, o.hide_get())
S=-0.05525; zw=lambda h:S+h/100
for n in ("Blouse","Cardigan"):
    V,T=G.arrays(bpy.data.objects[n])
    print("PRB2", n, "z range", round(G.cm(V[:,2].min()-S),1), round(G.cm(V[:,2].max()-S),1))
    for h in range(80,122,3):
        b=(np.abs(V[:,2]-zw(h))<0.008)&(V[:,1]<-0.05)
        xs=np.sort(V[b,0]); 
        # x coverage in 1cm bins
        cov=''.join('#' if ((xs>x/100-0.005)&(xs<x/100+0.005)).any() else '.' for x in range(-20,21))
        print("PRB2", n, h, cov)
o=bpy.data.objects["Cardigan"]
print("PRB2 groups", [g.name for g in o.vertex_groups][:65])
