"""bodyio.py (Unreal): measures(char) lists the body measures; setm(char,{name:cm}) changes them (use on a COPY); dump(label,tag) writes the shape and joints of the placed character to /tmp/star3/<tag>.npz.json"""
import unreal,json,studio
S=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem); Q=unreal.GeometryScript_MeshQueries
def measures(c): return {str(k.name):(round(k.target_measurement,1),k.is_active,round(k.min_measurement,1),round(k.max_measurement,1)) for k in S.get_body_constraints(c)}
def setm(c,want):
    L=S.get_body_constraints(c)
    for i in range(len(L)):
        k=L[i]; n=str(k.name)
        if n in want:
            k.is_active=want[n] is not None   # None = free: the body model picks the value
            if want[n] is not None: k.target_measurement=want[n]
            L[i]=k
    S.set_body_constraints(c,L); S.commit_body_state(c)
def dump(label,tag):
    a=studio.find_actor(label); out={}
    for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
        n=c.get_name()
        if n not in('Body','Face'): continue
        dm=unreal.DynamicMesh(); unreal.GeometryScript_SceneUtils.copy_mesh_from_component(c,dm,unreal.GeometryScriptCopyMeshFromComponentOptions(),False)
        k=Q.get_vertex_count(dm); f=lambda p:(p[0] if isinstance(p,tuple) else p); out[n]=[[v.x,v.y,v.z] for v in (f(Q.get_vertex_position(dm,i)) for i in range(k))]
        if n=='Body':
            out['bones']={}
            for i in range(c.get_num_bones()):
                b=c.get_bone_name(i); t=c.get_socket_transform(b,unreal.RelativeTransformSpace.RTS_COMPONENT); out['bones'][str(b)]=[t.translation.x,t.translation.y,t.translation.z,t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w]
    json.dump(out,open('/tmp/star3/%s.json'%tag,'w')); print('DUMP',tag,{k:len(v) for k,v in out.items()})
