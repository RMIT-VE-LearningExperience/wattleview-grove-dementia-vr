"""posed.py: posed meshes of the placed person and the clothes, as the editor shows them now -> npz-like json. dump(label,out,parts): Face, Body and each clothes actor; component space of the person (cm)."""
import unreal,studio,json,traceback
def grab(c,faces=True):
    dm=unreal.DynamicMesh(); o=unreal.GeometryScriptCopyMeshFromComponentOptions(); lod=unreal.GeometryScriptMeshReadLOD(); 
    try: o.set_editor_property('requested_lod',lod)
    except Exception: pass
    unreal.GeometryScript_SceneUtils.copy_mesh_from_component(c,dm,o,True)
    Q=unreal.GeometryScript_MeshQueries; f=lambda r:next((x for x in r if not isinstance(x,(bool,unreal.DynamicMesh))),None) if isinstance(r,tuple) else r; vl=f(Q.get_all_vertex_positions(dm,False)); 
    P=f(unreal.GeometryScript_List.convert_vector_list_to_array(vl))
    d=dict(V=[(round(p.x,4),round(p.y,4),round(p.z,4)) for p in P])
    if faces:
        tl=f(Q.get_all_triangle_indices(dm,False)); T=unreal.GeometryScript_List.convert_triangle_list_to_array(tl); T=f(T); d['T']=[(t.x,t.y,t.z) for t in T]
    return d
def dump(label,out,faces=True):
    a=studio.find_actor(label); R={}
    for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
        if c.get_name() in('Face','Body'): R[c.get_name()]=grab(c,faces)
    for b in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if b==a: continue
        for c in b.get_components_by_class(unreal.SkeletalMeshComponent):
            m=c.get_skinned_asset()
            if m and '/Garments' in m.get_path_name(): R[m.get_name()]=grab(c,faces)
    json.dump(R,open(out,'w')); print('POSED',{k:(len(v['V']),len(v.get('T',[]))) for k,v in R.items()})
def weights(path,out,box=None):
    """rest points, triangles, weights and reference joints of a clothes asset (it follows the Body, so its posed mesh cannot be read: plain skin calculation instead)"""
    sk=unreal.load_asset(path); dm=unreal.DynamicMesh(); unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(sk,dm,unreal.GeometryScriptCopyMeshFromAssetOptions(),unreal.GeometryScriptMeshReadLOD()); Q=unreal.GeometryScript_MeshQueries; B=unreal.GeometryScript_BoneWeights
    f=lambda r:next((x for x in r if not isinstance(x,(bool,unreal.DynamicMesh))),None) if isinstance(r,tuple) else r; LU=unreal.GeometryScript_List; P=f(LU.convert_vector_list_to_array(f(Q.get_all_vertex_positions(dm,False)))); T=f(LU.convert_triangle_list_to_array(f(Q.get_all_triangle_indices(dm,False)))); W=[]
    for i,p in enumerate(P):
        if box and p.z<box: W.append([]); continue
        r=B.get_vertex_bone_weights(dm,i); w=next(x for x in r if isinstance(x,(list,unreal.Array))); W.append([(x.bone_index,round(x.weight,5)) for x in w])
    N=[]; bi=f(B.get_all_bones_info(dm)); bi=bi if bi is not None else []
    for x in bi: N.append((x.index,str(x.name),[x.world_transform.translation.x,x.world_transform.translation.y,x.world_transform.translation.z,x.world_transform.rotation.x,x.world_transform.rotation.y,x.world_transform.rotation.z,x.world_transform.rotation.w]))
    json.dump(dict(V=[(p.x,p.y,p.z) for p in P],T=[(t.x,t.y,t.z) for t in T],W=W,B=N),open(out,'w')); print('WEIGHTS',path,len(P),len(T),len(N),N[:1])
def joints(label,out):
    c={k.get_name():k for k in studio.find_actor(label).get_components_by_class(unreal.SkeletalMeshComponent)}['Body']; f=lambda t:[t.translation.x,t.translation.y,t.translation.z,t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w]
    json.dump({str(c.get_bone_name(i)):f(c.get_socket_transform(c.get_bone_name(i),unreal.RelativeTransformSpace.RTS_COMPONENT)) for i in range(c.get_num_bones())},open(out,'w'))
def uvs(label,out,part='Face'):
    dm=unreal.DynamicMesh(); c={k.get_name():k for k in studio.find_actor(label).get_components_by_class(unreal.SkeletalMeshComponent)}[part]; unreal.GeometryScript_SceneUtils.copy_mesh_from_component(c,dm,unreal.GeometryScriptCopyMeshFromComponentOptions(),True); Q=unreal.GeometryScript_MeshQueries; o=[]
    for t in range(Q.get_num_triangle_i_ds(dm)):
        u=[x for x in Q.get_triangle_u_vs(dm,0,t) if isinstance(x,unreal.Vector2D)]; o.append([(round(x.x,5),round(x.y,5)) for x in u])
    json.dump(o,open(out,'w')); print('UVS',len(o))
