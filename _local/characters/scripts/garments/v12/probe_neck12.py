import bpy, sys, bmesh, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1])
arm=bpy.data.objects["root"]
def bh(n): return arm.matrix_world @ arm.data.bones[n].head_local
for n in ("spine_05","neck_01","neck_02","head","clavicle_l","upperarm_l"):
    print("BONE",n,[round(c,3) for c in bh(n)])
O=bh("neck_01"); A=(bh("neck_02")-O).normalized(); print("AXIS",[round(c,3) for c in A])
body=bpy.data.objects["Body"]
bm=bmesh.new(); bm.from_mesh(body.data); bvh=BVHTree.FromBMesh(bm)
up=Vector((0,0,1)); 
def dirs(th):
    t=math.radians(th); d=Vector((math.sin(t),-math.cos(t),0)); d=(d-A*d.dot(A)).normalized(); return d
for h in (-0.03,-0.015,0,0.015,0.03,0.05):
    row=[]
    for th in (0,45,90,135,180):
        p=O+A*h; loc,n,i,dist=bvh.ray_cast(p+dirs(th)*0.3,-dirs(th))
        row.append(round((loc-p).length*100,1) if loc else None)
    print("BODYR h=%.3f"%h,row)
def polar(o, matname):
    me=o.data; mi=[p.material_index for p in me.polygons]
    names=[m.name for m in me.materials]
    vs=set()
    for p in me.polygons:
        if names[p.material_index]==matname: vs.update(p.vertices)
    out={}
    for vi in vs:
        q=me.vertices[vi].co-O; h=q.dot(A); r=q-A*h
        th=math.degrees(math.atan2(r.x,-r.y)); b=int(round(th/45))*45
        if abs(th-b)<8: out.setdefault(abs(b),[]).append((h,r.length))
    for b in sorted(out):
        a=np.array(out[b]); print("POL",o.name,matname,b,"h",a[:,0].min().round(3),a[:,0].max().round(3),"r",a[:,1].min().round(3),a[:,1].max().round(3))
polar(bpy.data.objects["Blouse"],"M_collar")
polar(bpy.data.objects["Blouse"],"M_blouse")
# cardigan boundary near the neck
car=bpy.data.objects["Cardigan"]; bm2=bmesh.new(); bm2.from_mesh(car.data)
for v in bm2.verts:
    if v.is_boundary and v.co.z>1.10:
        q=v.co-O; h=q.dot(A); r=q-A*h; th=math.degrees(math.atan2(r.x,-r.y))
        if any(abs(abs(th)-b)<3 for b in (0,30,60,90,120,150,180)): print("CB th%.0f h%.3f r%.3f z%.3f"%(th,h,r.length,v.co.z))
