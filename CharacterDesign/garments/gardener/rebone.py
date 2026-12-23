"""rebone.py: Blender -b --factory-startup -P rebone.py -- IN.blend OUT.blend work/GA.json : the rest skeleton becomes the gardener's own (same skin as Enzo, other joint places). The hat moves with the head joint."""
import bpy,sys,json; from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; G=json.load(open(A[2]))['bones']; arm=[o for o in O if o.type=='ARMATURE'][0]; bpy.context.view_layer.objects.active=arm; [x.select_set(x is arm) for x in O]; I=arm.matrix_world.inverted(); bpy.ops.object.mode_set(mode='EDIT'); E=arm.data.edit_bones; mx=0; hd=None
for b in E: b.use_connect=False
T={}
for b in E:
    if b.name in G: x,y,z=G[b.name][:3]; w=Vector((x/100,-y/100,z/100)); d=(I@w)-b.head; T[b.name]=d
hw=arm.matrix_world.to_3x3()@T['head']
for n,d in T.items(): b=E[n]; r=b.roll; h,t=b.head.copy(),b.tail.copy(); b.head=h+d; b.tail=t+d; b.roll=r; mx=max(mx,d.length)
bpy.ops.object.mode_set(mode='OBJECT'); h=O['Enzo_Hat']; mi=h.matrix_world.inverted().to_3x3()@hw
for v in h.data.vertices: v.co+=mi
print('Q bones',len(T),'max move',round(mx,4),'hat moved',[round(q*1000,1) for q in hw]); bpy.ops.wm.save_as_mainfile(filepath=A[1],copy=True)
