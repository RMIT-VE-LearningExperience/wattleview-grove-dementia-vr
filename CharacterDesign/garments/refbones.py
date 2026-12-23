"""refbones.py (Unreal): joints of the reference pose of the body of a placed person -> json {bone:[x,y,z,qx,qy,qz,qw]} (component space, cm)"""
import unreal,json
def go(label,out):
    import studio; path=label; m=[c for c in studio.find_actor(label).get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name()=='Body'][0].get_skeletal_mesh_asset(); dm=unreal.DynamicMesh(); G=unreal.GeometryScript_AssetUtils; G.copy_mesh_from_skeletal_mesh(m,dm,unreal.GeometryScriptCopyMeshFromAssetOptions(),unreal.GeometryScriptMeshReadLOD()); r=unreal.GeometryScript_BoneWeights.get_all_bones_info(dm); r=r[-1] if isinstance(r,tuple) else r; D={}
    for b in r: t=b.world_transform; D[str(b.name)]=[t.translation.x,t.translation.y,t.translation.z,t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w]
    json.dump(D,open(out,'w')); print('REF',path,len(D),D['pelvis'][:3])
