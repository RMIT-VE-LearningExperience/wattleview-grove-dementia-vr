"""seen.py: Blender -b --factory-startup -P seen.py -- FRAMES.npz OUTDIR [z0 z1] : pictures of all sides; RED = skin (or under-layer) that must be covered and is visible. Prints the number of red pixels for each picture."""
import bpy,sys,math,os,numpy as np
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; D=np.load(A[0],allow_pickle=True); out=A[1]; os.makedirs(out,exist_ok=True); S=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
z0,z1=(float(A[2]),float(A[3])) if len(A)>3 else (0,1.8); mt={}
def mat(n,c): m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); return m
RED,SK,CL=mat('red',(1,0,0)),mat('skin',(.45,.45,.45)),[mat('c%d'%i,c) for i,c in enumerate([(.1,.2,.4),(.25,.35,.3),(.2,.3,.6),(.3,.5,.5),(.5,.55,.3),(.4,.45,.6)])]; ob={}; i=0
for k in [k[:-2] for k in D.files if k.endswith('.F')]:
    F=D[k+'.F'][:,::-1]; me=bpy.data.meshes.new(k); me.from_pydata(D[f"{k}.P{D['frames'][0]}"].tolist(),[],F.tolist()); o=bpy.data.objects.new(k,me); S.collection.objects.link(o); ob[k]=o
    if k in('Body','FaceHead'): me.materials.append(SK)
    else: me.materials.append(CL[i%6]); i+=1
    me.materials.append(RED)
    if k+'.cov' in D.files: me.polygons.foreach_set('material_index',D[k+'.cov'][F].all(1).astype(np.int32))
S.render.engine='BLENDER_WORKBENCH'; S.display.shading.light='FLAT'; S.display.shading.color_type='MATERIAL'; S.display.shading.show_cavity=True; S.display.render_aa='OFF'; S.view_settings.view_transform='Standard'; S.render.resolution_x=560; S.render.resolution_y=900
cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=(z1-z0)*1.03; cm=bpy.data.objects.new('c',cd); S.collection.objects.link(cm); S.camera=cm; tot=[]
for f in D['frames']:
    for k,o in ob.items(): o.data.vertices.foreach_set('co',D[f'{k}.P{f}'].astype(np.float32).ravel()); o.data.update()
    for a in range(0,360,45):
        r=math.radians(a); cm.location=Vector((5*math.sin(r),-5*math.cos(r),(z0+z1)/2)); cm.rotation_euler=(math.pi/2,0,r); p=f'{out}/f{f:03d}_{a:03d}.png'; S.render.filepath=p; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(p); q=np.array(im.pixels[:]).reshape(-1,4); n=int(((q[:,0]>.6)&(q[:,1]<.25)&(q[:,2]<.25)).sum()); tot.append((n,int(f),a)); bpy.data.images.remove(im)
print('SEEN total',sum(t[0] for t in tot),'worst',sorted(tot,reverse=True)[:8])
