"""posedump.py (Unreal): dump(label,file) : the vertices of each skeletal mesh of the placed person AS POSED (cm, component space) + bone positions -> json"""
import unreal,json,studio
Q=unreal.GeometryScript_MeshQueries
def dump(label,file):
    a=studio.find_actor(label); out={}; f=lambda p:(p[0] if isinstance(p,tuple) else p)
    for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
        m=c.get_skeletal_mesh_asset() if hasattr(c,'get_skeletal_mesh_asset') else None; n=c.get_name()+'|'+(m.get_name() if m else '')
        dm=unreal.DynamicMesh(); unreal.GeometryScript_SceneUtils.copy_mesh_from_component(c,dm,unreal.GeometryScriptCopyMeshFromComponentOptions(),False)
        out[n]=[[p.x,p.y,p.z] for p in (f(Q.get_vertex_position(dm,i)) for i in range(Q.get_vertex_count(dm)))]
        if c.get_name()=='Body': out['bones']={str(c.get_bone_name(i)):(lambda t:[t.x,t.y,t.z])(c.get_socket_transform(c.get_bone_name(i),unreal.RelativeTransformSpace.RTS_COMPONENT).translation) for i in range(c.get_num_bones())}
    json.dump(out,open(file,'w')); print('Q',label,{k:len(v) for k,v in out.items()})
