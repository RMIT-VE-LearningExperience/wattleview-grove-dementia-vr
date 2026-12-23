"""drapepic.py: Blender -b --factory-startup -P drapepic.py -- POSED.npz OUT.png [z0 z1] : workbench pictures (front, 45, side, back) of the posed clothes"""
import bpy,sys,math,numpy as np,subprocess
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; D=np.load(A[0],allow_pickle=True); S=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
C=dict(polo=(.07,.11,.28),trous=(.2,.22,.26),belt=(.25,.12,.05),buckle=(.8,.8,.75),shoe=(.3,.15,.07),card=(.75,.45,.5),rib=(.7,.4,.45),blouse=(.9,.88,.82),apron=(.35,.27,.17),shirt=(.25,.4,.6),glove=(.6,.45,.25),hat=(.75,.62,.4),lany=(.8,.8,.8)); lo=1e9
for k in [k[:-2] for k in D.files if k.endswith('.P')]:
    F=D[k+'.F']; V=D[k+'.P']; me=bpy.data.meshes.new(k); me.from_pydata(V.tolist(),[],F[:,::-1].tolist()); o=bpy.data.objects.new(k,me); S.collection.objects.link(o)
    for n in D[k+'.m']: m=bpy.data.materials.new(str(n)); m.diffuse_color=(*next((c for q,c in C.items() if q in str(n).lower()),(.8,.6,.5)),1); me.materials.append(m)
    me.polygons.foreach_set('material_index',D[k+'.Fm']); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.update()
z0,z1=(float(A[2]),float(A[3])) if len(A)>3 else (0,1.8)
S.render.engine='BLENDER_WORKBENCH'; S.display.shading.light='STUDIO'; S.display.shading.color_type='MATERIAL'; S.display.shading.show_cavity=True; S.display.shading.show_shadows=True; S.display.shading.show_specular_highlight=False; S.render.resolution_x=640; S.render.resolution_y=1000
cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=(z1-z0)*1.04; cm=bpy.data.objects.new('c',cd); S.collection.objects.link(cm); S.camera=cm; f=[]
for i,a in enumerate((0,-45,-90,180) if len(A)<5 else map(float,A[4].split(','))): r=math.radians(a); cm.location=Vector((5*math.sin(r),-5*math.cos(r),(z0+z1)/2)); cm.rotation_euler=(math.pi/2,0,r); S.render.filepath=A[1].replace('.png','_%d.png'%i); f.append(S.render.filepath); bpy.ops.render.render(write_still=True)
subprocess.run(['/opt/homebrew/bin/ffmpeg','-v','error','-y']+sum([['-i',x] for x in f],[])+['-filter_complex','hstack=%d'%len(f),A[1]])
