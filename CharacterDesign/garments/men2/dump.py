"""dump.py: Blender -b --factory-startup -P dump.py -- WHO_base.blend work/WHO.npz : body, head, weights and joints for the garment tools (which run outside Blender)."""
import bpy,sys,numpy as np
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; R={}
arm=[o for o in O if o.type=='ARMATURE'][0]; B=list(arm.data.bones); ix={b.name:i for i,b in enumerate(B)}
R['bones']=np.array([b.name for b in B]); R['parent']=np.array([ix[b.parent.name] if b.parent else -1 for b in B]); R['head']=np.array([(arm.matrix_world@b.head_local)[:] for b in B]); R['tail']=np.array([(arm.matrix_world@b.tail_local)[:] for b in B])
def mesh(o,key,ok=None):
    me=o.data; me.calc_loop_triangles(); V=np.array([(o.matrix_world@v.co)[:] for v in me.vertices]); T=[t for t in me.loop_triangles if ok is None or ok(me.materials[t.material_index].name)]
    F=np.array([t.vertices[:] for t in T]); R[key+'V'],R[key+'F']=V,F
    if me.uv_layers: u=np.array([x.uv[:] for x in me.uv_layers[0].data]); R[key+'UV']=u[np.array([t.loops[:] for t in T])]
    if o.vertex_groups:
        gm=[ix.get(g.name,-1) for g in o.vertex_groups]; W=np.zeros((len(V),len(B)),np.float32)
        for i,v in enumerate(me.vertices):
            for g in v.groups:
                if gm[g.group]>=0: W[i,gm[g.group]]+=g.weight
        R[key+'W']=W/np.maximum(W.sum(1,keepdims=True),1e-9); print('Q',key,'no weight',(W.sum(1)<1e-6).sum())
mesh(O['Body'],'B'); mesh(O['FaceHead'],'H',lambda n:'Skin_Head_UI_LOD0' in n); mesh(O['FitBody'],'C')
np.savez_compressed(A[1],**R); print('Q saved',A[1],{k:v.shape for k,v in R.items()})
