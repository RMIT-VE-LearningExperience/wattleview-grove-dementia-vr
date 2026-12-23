"""formon.py (Unreal): on(label,path) : move the wrist points of the placed body to the corrected form, on a copy of its body mesh (/Game/Stage1/Bodies/SK_<person>_Body); the person asset stays as it is.
The body mesh of a placed person is temporary and has an /Engine/ path, so the engine refuses a direct write.
Not used: conform_body on a rigged person (it also moved the head 2.2 cm down, and the saved rig replaces the form at each opening)."""
import unreal,json,studio
def on(label,path,new=False):
    M=json.load(open(path)); c={k.get_name():k for k in studio.find_actor(label).get_components_by_class(unreal.SkeletalMeshComponent)}['Body']; src=c.get_skinned_asset(); AT=unreal.AssetToolsHelpers.get_asset_tools(); EA=unreal.EditorAssetLibrary; nm='SK_%s_Body'%label.split('_')[0]; MT=[c.get_material(i) for i in range(c.get_num_materials())]; pt='/Game/Stage1/Bodies/'+nm
    if src.get_path_name().startswith('/Game/'): print('FORM is on already'); return
    old=EA.does_asset_exist(pt)
    if old and not new: sk=unreal.load_asset(pt); c.set_skinned_asset_and_update(sk,False); [c.set_material(i,m) for i,m in enumerate(MT) if m]; print('FORM on (saved copy)',pt); return
    if old: assert EA.delete_asset(pt),'old copy is in use: restart first'
    sk=AT.duplicate_asset(nm,'/Game/Stage1/Bodies',src); assert sk,'no copy'
    A=unreal.GeometryScript_AssetUtils; Q=unreal.GeometryScript_MeshQueries; E=unreal.GeometryScript_MeshEdits; dm=unreal.DynamicMesh(); lod=unreal.GeometryScriptMeshReadLOD()
    A.copy_mesh_from_skeletal_mesh(sk,dm,unreal.GeometryScriptCopyMeshFromAssetOptions(),lod); n=Q.get_vertex_count(dm); H={}
    for p,q in M['move']: H.setdefault(tuple(round(x*20) for x in p),[]).append((p,q))
    f=lambda r:(r[0] if isinstance(r,tuple) else r); K=0; ids=[]
    for i in range(Q.get_num_vertex_i_ds(dm)):
        if not Q.is_valid_vertex_id(dm,i): continue
        v=f(Q.get_vertex_position(dm,i)); b=None
        if abs(v.x)<20: continue
        k=[round(x*20) for x in(v.x,v.y,v.z)]
        for dx in(-1,0,1):
            for dy in(-1,0,1):
                for dz in(-1,0,1):
                    for p,q in H.get((k[0]+dx,k[1]+dy,k[2]+dz),()):
                        d=(p[0]-v.x)**2+(p[1]-v.y)**2+(p[2]-v.z)**2
                        if b is None or d<b[0]: b=(d,q)
        if b and b[0]<.0004: E.set_vertex_position(dm,i,unreal.Vector(*b[1]),True); ids.append(i); K+=1
    s=unreal.GeometryScript_MeshSelection; sel=[x for x in s.convert_index_array_to_mesh_selection(dm,ids,unreal.GeometryScriptMeshSelectionType.VERTICES) if isinstance(x,unreal.GeometryScriptMeshSelection)][0]; unreal.GeometryScript_Normals.recompute_normals_for_mesh_selection(dm,sel,unreal.GeometryScriptCalculateNormalsOptions())
    o=unreal.GeometryScriptCopyMeshToAssetOptions(); o.set_editor_property('enable_recompute_normals',False); o.set_editor_property('enable_recompute_tangents',True); o.set_editor_property('emit_transaction',False); o.set_editor_property('defer_mesh_post_edit_change',False)
    r=A.copy_mesh_to_skeletal_mesh(dm,sk,o,unreal.GeometryScriptMeshWriteLOD()); EA.save_loaded_asset(sk); c.set_skinned_asset_and_update(sk,False); [c.set_material(i,m) for i,m in enumerate(MT) if m]; print('FORM',label,'points',n,'moved',K,'of',len(M['move']),str(r)[-60:])
