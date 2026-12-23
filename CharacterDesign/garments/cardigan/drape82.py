"""drape82.py: Blender -b --factory-startup -P drape82.py -- IN.blend OUT.blend [long=.022] [wide=.02] [bend=.25] [PNGPREFIX] : Maria's trousers fall as soft cloth. The rest shape is a little longer and wider than the smooth form, the waist is held, and the legs settle on the body and the slippers. Points, weights and UV stay the same."""
import bpy,sys,math,numpy as np
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; g=lambda i,d:float(A[i]) if len(A)>i else d; LO,WI,BE=g(2,.022),g(3,.02),g(4,.25); bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); S=bpy.context.scene; O=bpy.data.objects; o=O['Trousers']; me=o.data
V=np.array([(o.matrix_world@v.co)[:] for v in me.vertices]); I=o.matrix_world.inverted(); sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
c=me.copy(); q=bpy.data.objects.new('sim',c); S.collection.objects.link(q); q.matrix_world=o.matrix_world
if c.shape_keys: q.shape_key_clear()
q.vertex_groups.clear() if q.vertex_groups else None
pin=q.vertex_groups.new(name='pin'); w=sm(.80,.875,V[:,2])
for i in np.where(w>0)[0]: pin.add([int(i)],float(w[i]),'REPLACE')
q.shape_key_add(name='Basis'); k=q.shape_key_add(name='rest'); z=V[:,2]; R=V.copy()
leg=1-sm(.60,.80,z); hemw=1-sm(.05,.20,z); R[:,2]-=LO*(1-sm(.12,.86,z))*1.0
for sg in(1,-1):
    m=V[:,0]*sg>0; zz=np.linspace(z.min(),.75,30); cx=[np.median(V[m&(abs(z-a)<.03)],0) if (m&(abs(z-a)<.03)).any() else np.zeros(3) for a in zz]; cx=np.array(cx); ox=np.stack([np.interp(z,zz,cx[:,j]) for j in(0,1)],1); R[m,:2]+=((V[:,:2]-ox)*(WI*leg)[:,None])[m]
for i,p in enumerate(R): k.data[i].co=I@Vector(p)
k.value=0
for n in('FitBody','Maria_Shoes'):
    b=O[n]; 
    for m in list(b.modifiers): 
        if m.type=='ARMATURE': b.modifiers.remove(m)
    b.hide_viewport=False; b.modifiers.new('Collision','COLLISION'); b.collision.thickness_outer=.003; b.collision.cloth_friction=.5; b.collision.damping=.5
m=q.modifiers.new('Cloth','CLOTH'); s=m.settings; s.quality=8; s.mass=.25/ max(1,1)*.0003*1000/ .25 if 0 else .0003*1000/1000*1; s.mass=.0004; s.tension_stiffness=40; s.compression_stiffness=20; s.shear_stiffness=4; s.bending_stiffness=BE; s.bending_model='ANGULAR'; s.tension_damping=8; s.compression_damping=8; s.shear_damping=8; s.bending_damping=.6; s.air_damping=1.5; s.vertex_group_mass='pin'; s.pin_stiffness=5; sg_=q.vertex_groups.new(name='grow'); [sg_.add([int(i)],float(x),'REPLACE') for i,x in enumerate((1-sm(.70,.86,V[:,2]))) if x>0]; s.vertex_group_shrink='grow'; s.shrink_min=0; s.shrink_max=-LO
cs=m.collision_settings; cs.collision_quality=4; cs.distance_min=.003; cs.use_self_collision=False; cs.self_distance_min=.003; cs.self_friction=1
F=70; S.frame_start=1; S.frame_end=F; m.point_cache.frame_start=1; m.point_cache.frame_end=F
P0=V
for f in range(1,F+1):
    S.frame_set(f)
    if f in(10,30,50,F):
        e=q.evaluated_get(bpy.context.evaluated_depsgraph_get()); X=np.array([(e.matrix_world@v.co)[:] for v in e.data.vertices]); print('Q frame',f,'hem %.3f'%X[:,2].min(),'move mm max %.1f'%(np.linalg.norm(X-V,axis=1).max()*1000),'step %.2f'%(np.linalg.norm(X-P0,axis=1).max()*1000)); P0=X
for i,p in enumerate(X): me.vertices[i].co=I@Vector(p)
bpy.data.objects.remove(q)
if len(A)>5:
    S.render.engine='BLENDER_WORKBENCH'; sh=S.display.shading; sh.light='STUDIO'; sh.color_type='SINGLE'; sh.single_color=(.35,.38,.5); sh.show_cavity=True; S.render.resolution_x=420; S.render.resolution_y=700
    for n in O.keys(): O[n].hide_render=n not in('Trousers','Maria_Shoes')
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=1.0
    for a in(0,40,90,180):
        r=math.radians(a); d=Vector((math.sin(r),-math.cos(r),0)); cam.location=d*3+Vector((0,-.02,.46)); cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); S.render.filepath=f'{A[5]}_{a}.png'; bpy.ops.render.render(write_still=True)
    for n in O.keys(): O[n].hide_render=False
for n in('FitBody','Maria_Shoes'):
    b=O[n]; [b.modifiers.remove(m) for m in list(b.modifiers) if m.type=='COLLISION']; a=b.modifiers.new('Armature','ARMATURE'); a.object=O['root']
bpy.ops.wm.save_as_mainfile(filepath=A[1],copy=True)
