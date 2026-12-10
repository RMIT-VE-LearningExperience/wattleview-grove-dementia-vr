import bpy, sys, numpy as np
from mathutils import Vector
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g16")
import g16lib as G
P=G.P
bpy.ops.wm.open_mainfile(filepath=P+"export/garments/v15/v15_work.blend")
for o in bpy.data.objects:
    extra=""
    if o.type=='MESH':
        extra="v=%d f=%d mats=%s vg=%d mods=%s"%(len(o.data.vertices),len(o.data.polygons),[m.name if m else None for m in o.data.materials],len(o.vertex_groups),[m.type for m in o.modifiers])
    print("PRB",o.name,o.type,o.hide_render,extra)
S=-0.05525
o=bpy.data.objects["Cardigan"]
V,T=G.arrays(o); tr=G.bvh(V,T)
# count layer hits along rays from back at several x,h
for h in (100,110,115,120,124,128,132):
    row=[]
    for x in (0,0.05,0.10,0.14,0.17):
        p=Vector((x,1.0,S+h/100)); n=0; ys=[]
        while True:
            loc,nr,fi,d=tr.ray_cast(p,Vector((0,-1,0)),3.0)
            if loc is None or loc.y<0: break
            ys.append(round(loc.y*100,1)); p=loc+Vector((0,-1e-4,0)); n+=1
            if n>8: break
        row.append((x,ys))
    print("LAY",h,row)
print("GRP",[g.name for g in o.vertex_groups])
