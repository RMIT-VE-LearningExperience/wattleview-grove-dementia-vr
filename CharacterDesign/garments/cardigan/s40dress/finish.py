"""finish.py: Blender -b --factory-startup -P finish.py -- DRESS.blend OUTDIR : hide masks body.png / face.png (black = hidden) and Maria_Dress.fbx (centimetres, same options as ../export.py)"""
import bpy,sys,os,numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; D=O['Maria_Dress']; d=D.data; DV=[v.co.copy() for v in d.vertices]; dt=BVHTree.FromPolygons(DV,[tuple(p.vertices) for p in d.polygons]); hem=min(v.z for v in DV)
B0=bpy.data.meshes['Bodice']; ev=[B0.vertices[i].co for k in('neck','armL','armR') for i,x in enumerate(B0.attributes['loop_'+k].data) if x.value>=0]; kd=KDTree(len(ev)); [kd.insert(p,i) for i,p in enumerate(ev)]; kd.balance()
def bind_face(O):   # FaceHead has no weights in s40.blend: take them from FitBody (nearest surface)
    F,B=O['FaceHead'],O['FitBody']
    if len(F.vertex_groups): return
    for g in B.vertex_groups: F.vertex_groups.new(name=g.name)
    t=BVHTree.FromPolygons([v.co for v in B.data.vertices],[tuple(p.vertices) for p in B.data.polygons])
    for v in F.data.vertices:
        c,_,fi,_=t.find_nearest(v.co); W={}; tot=0
        for i in B.data.polygons[fi].vertices:
            k=1/((B.data.vertices[i].co-c).length+1e-5); tot+=k
            for g in B.data.vertices[i].groups: W[g.group]=W.get(g.group,0)+k*g.weight
        for g,w in W.items():
            if w/tot>1e-4: F.vertex_groups[g].add([v.index],w/tot,'REPLACE')
    m=F.modifiers.new('a','ARMATURE'); m.object=O['root']
bind_face(O)
def mask(n,out,mi=None):
    me=O[n].data; V=[v.co for v in me.vertices]; N=[v.normal for v in me.vertices]; good={v for p in me.polygons if mi is None or p.material_index==mi for v in p.vertices}; hid=np.zeros(len(V),bool); names={g.index:g.name for g in O[n].vertex_groups}
    arm_=np.array([sum(w.weight for w in v.groups if 'upperarm' in names[w.group]) for v in me.vertices]); keep=np.array([a>.02 and v.z>1.2 for a,v in zip(arm_,V)])   # skin that moves with the upper arm stays visible: it slides out from the strap when the arm goes down
    for i in good:
        p,q=V[i],N[i]
        if keep[i]: continue
        if mi is None and sum(w.weight for w in me.vertices[i].groups if any(k in names[w.group] for k in('lowerarm','hand','thumb','index','middle','ring','pinky')))>.2: continue
        if mi is None and hem+.09<p.z<1.03 and abs(p.x)<.22: hid[i]=True; continue
        h=dt.ray_cast(p-q*.010,q,.05); hid[i]=h[0] is not None and p.z>1.0 and kd.find(p)[2]>(.0125 if p.z>1.24 else .020)
    if mi is None:   # no visible island in the middle of the covered skin
        nbr=[[] for _ in V]
        for e in me.edges: a,b=e.vertices; nbr[a].append(b); nbr[b].append(a)
        for _ in range(3): hid=np.array([hid[i] or (not keep[i] and len(nbr[i])>0 and np.mean(hid[nbr[i]])>.6 and kd.find(V[i])[2]>.014) for i in range(len(V))])
    P=np.array([v[:] for v in V]); print('Q',n,'hidden',hid.sum(),'z',*(P[hid,2].min().round(3),P[hid,2].max().round(3)) if hid.any() else ('none',)); S=1024; K=2; T=S*K; im=np.ones((T,T),np.float32); me.calc_loop_triangles(); uu=np.array([u.uv[:] for u in me.uv_layers[0].data])
    for t in me.loop_triangles:
        if not hid[list(t.vertices)].all() or t.vertices[0] not in good: continue
        q=(uu[list(t.loops)]%1.0001)*T; lo=np.floor(q.min(0)).astype(int).clip(0,T-1); hi=np.ceil(q.max(0)).astype(int).clip(0,T-1); X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5); a,b,c=q; dd=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(dd)<1e-9: continue
        w1=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/dd; w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/dd; m=(w1>-.05)&(w2>-.05)&(w1+w2<1.05); s=im[lo[1]:hi[1]+1,lo[0]:hi[0]+1]; s[m]=0
    im=(im.reshape(S,K,S,K).mean((1,3))>.5).astype(np.float32); g=bpy.data.images.new('m',S,S); g.pixels=np.dstack([im,im,im,np.ones_like(im)]).ravel(); g.filepath_raw=os.path.join(A[1],out); g.file_format='PNG'; g.save()
mask('Body','body.png'); mask('FaceHead','face.png',0)
S_=Matrix.Scale(100,4); bpy.context.scene.unit_settings.scale_length=.01; arm=O['root']; D.parent=None; D.data.transform(S_); arm.data.transform(S_); bpy.context.view_layer.update(); D.parent=arm; D.matrix_parent_inverse=Matrix()
for x in O: x.select_set(False)
for x in(D,arm): x.hide_set(False); x.hide_viewport=False; x.select_set(True)
bpy.context.view_layer.objects.active=arm; print('Q mats',[m.name for m in D.data.materials],'maxinf',max(len(v.groups) for v in D.data.vertices),'no weight',sum(not v.groups for v in D.data.vertices),'dims cm',D.dimensions[:],'bones',len(arm.data.bones))
bpy.ops.export_scene.fbx(filepath=os.path.join(A[1],'Maria_Dress.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',global_scale=1.0,add_leaf_bones=False,bake_anim=False,use_armature_deform_only=False,mesh_smooth_type='FACE',use_tspace=True,path_mode='STRIP',embed_textures=False,primary_bone_axis='Y',secondary_bone_axis='X',axis_forward='-Z',axis_up='Y')
