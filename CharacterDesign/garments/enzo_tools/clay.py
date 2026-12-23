"""clay.py: Blender -b -P clay.py -- FILE.blend OUT.png : front, three-quarter and side of the dressed rest pose, workbench, plus points of the clothes inside the skin"""
import bpy,sys,math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; S=bpy.context.scene
for o in O:
    if o.name.startswith('Enzo_'): o.name=o.name.replace('Enzo_Shirt','David_Polo').replace('Enzo_','David_')
C={'Body':(.8,.6,.5),'FaceHead':(.8,.6,.5),'David_Polo':(.10,.14,.30),'David_Trousers':(.22,.23,.26),'David_Shoes':(.35,.17,.08),'David_Badge':(.9,.9,.9)}
bo=O['Body']; bv=BVHTree.FromPolygons([v.co[:] for v in bo.data.vertices],[p.vertices[:] for p in bo.data.polygons])
for g in('David_Polo','David_Trousers'):
    n=0;dm=0;zz=[]
    for v in O[g].data.vertices:
        h=bv.find_nearest(v.co); s=(v.co-h[0]).dot(h[1])*100
        if s<-.05 and s>-4 and not(g=='David_Polo' and v.co.z>1.44): n+=1; dm=min(dm,s); zz.append(v.co.z*100)
    print('Q',g,'points in the skin',n,'deepest %.2f'%dm,'at height',np.histogram(zz,bins=[0,20,50,90,100,110,130,150,170])[0].tolist())
for o in O:
    if o.type=='MESH' and o.name in C: o.color=(*C[o.name],1); o.hide_render=False
    elif o.type in('MESH','LIGHT','CAMERA'): o.hide_render=True
S.render.engine='BLENDER_WORKBENCH'; S.display.shading.light='STUDIO'; S.display.shading.color_type='OBJECT'; S.display.shading.show_cavity=True; S.display.shading.show_shadows=True; S.render.resolution_x=620; S.render.resolution_y=1000; S.render.film_transparent=False
cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=1.98; cm=O.new('c',cd); S.collection.objects.link(cm); S.camera=cm; S.world=S.world or bpy.data.worlds.new('w')
for i,a in enumerate((0,40,90,180)):
    r=math.radians(a); cm.location=Vector((5*math.sin(r),-5*math.cos(r),.93)); cm.rotation_euler=(math.pi/2,0,r); S.render.filepath=A[1].replace('.png','_%d.png'%i); bpy.ops.render.render(write_still=True)
