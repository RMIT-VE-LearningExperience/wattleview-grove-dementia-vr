"""build.py: Blender -b --factory-startup -P build.py -- WHO_base.blend OUT.blend work/A.npz ... : make the garment objects (rest pose, weights, materials, UV) in the blend; remove the old clothes."""
import bpy,sys,os,json,numpy as np
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; S=bpy.context.scene; arm=[o for o in O if o.type=='ARMATURE'][0]
for o in list(O):
    if o.type in('LIGHT','CAMERA') or o.name in('Maria_Cardigan','Maria_Blouse','Trousers','FaceRef','FitBody'): O.remove(o)
w=os.path.basename(A[0]).split('_')[0]; z=os.path.join(os.path.dirname(os.path.abspath(__file__)),'work',w+'.npz'); z=np.load(z)
if 'headfix' in z.files:   # the head of the base file did not sit on the body: use the healed points (headfix.py)
    for n,k in(('Body','BV'),('FaceHead','HV')):
        o=O[n]; mi=o.matrix_world.inverted(); o.data.vertices.foreach_set('co',np.array([mi@__import__('mathutils').Vector(p) for p in z[k]],np.float32).ravel()); o.data.update()
for f in A[2:]:
    d=np.load(f); n=os.path.basename(f)[:-4]; me=bpy.data.meshes.new(n); F=d['F']; fl=[tuple(int(i) for i in q if i>=0) for q in F]; me.from_pydata(d['R'].tolist(),[],fl)
    for m in d['mats']: me.materials.append(bpy.data.materials.get(str(m)) or bpy.data.materials.new(str(m)))
    me.polygons.foreach_set('material_index',d['M'].astype(np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(fl),bool)); u=me.uv_layers.new(name='UVMap'); q=F>=0; u.data.foreach_set('uv',d['U'][q].astype(np.float32).ravel()); assert not me.validate(verbose=True); me.update()
    o=O.new(n,me); S.collection.objects.link(o); W=d['W']; bn=[str(b) for b in d['bones']]
    for b in np.where(W.sum(0)>0)[0]:
        g=o.vertex_groups.new(name=bn[b]); 
        for i in np.where(W[:,b]>0)[0]: g.add([int(i)],float(W[i,b]),'REPLACE')
    if 'sharp' in d.files:   # crisp edges as split normals
        pass
    o.modifiers.new('Armature','ARMATURE').object=arm; o.parent=arm; o.matrix_parent_inverse=arm.matrix_world.inverted(); print('Q',n,'points',len(me.vertices),'tris',sum(len(p.vertices)-2 for p in me.polygons),'max influences',int((W>0).sum(1).max()),'mats',list(d['mats']))
bpy.ops.wm.save_as_mainfile(filepath=A[1],copy=True)
