# N2: read the rest verts + ref bones of the R3N actor meshes (no assembly). Globals: G_OUT (tag)
import unreal, json, traceback
import struct
K=r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/k/n2/'
import os
os.makedirs(K, exist_ok=True)
L=[]
def T(t):
    q=t.rotation; l=t.translation; s=t.scale3d
    return [l.x,l.y,l.z,q.x,q.y,q.z,q.w,s.x,s.y,s.z]
try:
    lab=globals().get('G_ACTOR','R3N')
    act=[a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()==lab][0]
    comps={c.get_name():c for c in act.get_components_by_class(unreal.SkeletalMeshComponent)}
    BW=unreal.GeometryScript_BoneWeights
    out={}
    for k in ('Face','Body'):
        m=comps[k].get_skinned_asset(); dm=unreal.DynamicMesh()
        unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(m, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
        vr=unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dm, False)
        vl=[x for x in vr if isinstance(x, unreal.GeometryScriptVectorList)][0]
        P=[(p.x,p.y,p.z) for p in unreal.GeometryScript_List.convert_vector_list_to_array(vl)]
        fl=[c for p in P for c in p]; open(K+'%s_%s.f64'%(G_OUT,k),'wb').write(struct.pack('<%dd'%len(fl),*fl))
        bi=BW.get_all_bones_info(dm); bi=[x for x in (bi if isinstance(bi,(list,tuple)) else [bi]) if isinstance(x,(list,unreal.Array))][0]
        out[k+'_ref']={str(b.name):T(b.world_transform) for b in bi}
        L.append('%s %s nv %d bones %d'%(k,m.get_path_name(),len(P),len(bi)))
    ss=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    ch=unreal.load_asset('/Game/_Local/MariaElder_R3N')
    out['con']={str(c.name):[bool(c.is_active),float(c.target_measurement)] for c in ss.get_body_constraints(ch)}
    json.dump(out,open(K+'%s_bones.json'%G_OUT,'w'))
    L.append('ok '+G_OUT)
except Exception:
    L.append(traceback.format_exc())
open(K+'read_log.txt','a').write('\n'.join(L)+'\n')
print('\n'.join(L)[-600:])
