"""garmform.py (Unreal): put(asset, OUT.json) : moves the rest points of a clothes asset (working sets only) by the offsets of clearfit.py. The normals stay."""
import unreal,json
APPROVED=('S82zc','SDs','SEs','SGd')
def put(path,js):
    assert not any('SK_%s_'%a in path for a in APPROVED),'approved set'
    M=json.load(open(js)); sk=unreal.load_asset(path); A=unreal.GeometryScript_AssetUtils; Q=unreal.GeometryScript_MeshQueries; E=unreal.GeometryScript_MeshEdits; dm=unreal.DynamicMesh(); A.copy_mesh_from_skeletal_mesh(sk,dm,unreal.GeometryScriptCopyMeshFromAssetOptions(),unreal.GeometryScriptMeshReadLOD()); f=lambda r:(r[0] if isinstance(r,tuple) else r); n=Q.get_vertex_count(dm); assert n==M['n'],(n,M['n'])
    for i,x,y,z in M['off']: v=f(Q.get_vertex_position(dm,i)); E.set_vertex_position(dm,i,unreal.Vector(v.x+x,v.y+y,v.z+z),True)
    o=unreal.GeometryScriptCopyMeshToAssetOptions(); o.set_editor_property('enable_recompute_normals',False); o.set_editor_property('enable_recompute_tangents',False); o.set_editor_property('emit_transaction',False); o.set_editor_property('defer_mesh_post_edit_change',False)
    r=A.copy_mesh_to_skeletal_mesh(dm,sk,o,unreal.GeometryScriptMeshWriteLOD()); unreal.EditorAssetLibrary.save_loaded_asset(sk); print('GARMFORM',path,len(M['off']),'of',n,str(r)[-50:])
