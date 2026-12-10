import unreal, sys, json, traceback
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
J=r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/k/'
L=[];out={}
def T(t):
    q=t.rotation; l=t.translation; s=t.scale3d
    return [l.x,l.y,l.z,q.x,q.y,q.z,q.w,s.x,s.y,s.z]
try:
    r3=animtest.actor('R3')
    comps={c.get_name():c for c in r3.get_components_by_class(unreal.SkeletalMeshComponent)}
    BW=unreal.GeometryScript_BoneWeights
    for k in ('Face','Body'):
        c=comps[k]; d={}
        for n in c.get_all_socket_names():
            d[str(n)]=T(c.get_socket_transform(n, unreal.RelativeTransformSpace.RTS_WORLD))
        out[k+'_pose']=d
        m=c.get_skinned_asset(); dm=unreal.DynamicMesh()
        unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(m, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
        bi=BW.get_all_bones_info(dm); bi=[x for x in (bi if isinstance(bi,(list,tuple)) else [bi]) if isinstance(x,(list,unreal.Array))][0]
        if k=='Face': L.append(str(dir(bi[0])))
        out[k+'_ref']={str(b.name):T(b.world_transform) for b in bi}
        out[k+'_comp']=T(c.get_world_transform())
        lp=c.get_editor_property('leader_pose_component') if hasattr(c,'leader_pose_component') or True else None
        L.append('%s sockets %d bones %d leader %s animmode %s abp %s'%(k,len(d),len(bi),lp.get_name() if lp else None,c.get_animation_mode(),c.get_anim_instance()))
except Exception:
    L.append(traceback.format_exc())
json.dump(out,open(J+G_OUT+'.json','w'))
open(J+G_OUT+'.txt','w').write('\n'.join(L))
