"""realdump.py (Unreal): dump(label,file) : the REAL person for the garment tools: skin and bones at rest, then bones and skin in MetaHuman's calm idle pose"""
import unreal,json,studio,runpy
Q=unreal.GeometryScript_MeshQueries; f=lambda p:(p[0] if isinstance(p,tuple) else p); RS=unreal.RelativeTransformSpace.RTS_COMPONENT
G='/path/to/CharacterDesign/garments/'
def verts(c,tri=False):
    dm=unreal.DynamicMesh(); unreal.GeometryScript_SceneUtils.copy_mesh_from_component(c,dm,unreal.GeometryScriptCopyMeshFromComponentOptions(),False)
    V=[[p.x,p.y,p.z] for p in (f(Q.get_vertex_position(dm,i)) for i in range(Q.get_num_vertex_i_ds(dm)))]
    if not tri: return V
    T=[(lambda t:[t.x,t.y,t.z])(f(Q.get_triangle_indices(dm,i))) for i in range(Q.get_num_triangle_i_ds(dm))]; M=[f(unreal.GeometryScript_Materials.get_triangle_material_id(dm,i)) for i in range(len(T))]; return V,T,M
def bones(b): return {str(b.get_bone_name(i)):(lambda t:[t.translation.x,t.translation.y,t.translation.z,t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w])(b.get_socket_transform(b.get_bone_name(i),RS)) for i in range(b.get_num_bones())}
def rest(label,file):
    p='/Game/MetaHumans/Src/'+label
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        l=a.get_actor_label()
        if a.get_components_by_class(unreal.SkeletalMeshComponent): studio.remove('/Game/MetaHumans/Src/'+l,l)
    studio.place(p,label,yaw=0.0); K={c.get_name():c for c in studio.find_actor(label).get_components_by_class(unreal.SkeletalMeshComponent)}
    o={}; o['BV'],o['BT'],_=verts(K['Body'],True); o['HV'],o['HT'],o['HM']=verts(K['Face'],True); o['rest']=bones(K['Body']); json.dump(o,open(file,'w')); print('Q rest',label,len(o['BT']),len(o['HT']))
    runpy.run_path(G+'stand.py')['apply'](label,'/MetaHumanCharacter/Optional/Animation/TemplateAnimations/Technical_Loops/Idle/mhc_mh001_fmn_b_idle',1.0)
def posed(label,file):
    K={c.get_name():c for c in studio.find_actor(label).get_components_by_class(unreal.SkeletalMeshComponent)}; o=json.load(open(file)); o['pose']=bones(K['Body']); o['PV']=verts(K['Body']); json.dump(o,open(file,'w')); print('Q pose',label,len(o['PV']),o['pose']['head'][:3],o['rest']['head'][:3],o['pose']['foot_l'][:3],o['pose']['pelvis'][:3],o['rest']['pelvis'][:3])
