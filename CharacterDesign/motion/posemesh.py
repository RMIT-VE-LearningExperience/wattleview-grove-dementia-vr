"""posemesh.py (Unreal): dump(out,[component owners]) = world points, triangles, uv of posed meshes; put(json) = posed garments as still meshes (for the photograph only)."""
import unreal,studio,json
Q=unreal.GeometryScript_MeshQueries; LL=unreal.EditorLevelLibrary
def grab(c,world=True):
    dm=unreal.DynamicMesh(); r=unreal.GeometryScript_SceneUtils.copy_mesh_from_component(c,dm,unreal.GeometryScriptCopyMeshFromComponentOptions(),world); return dm
def comps():
    D={}
    for a in LL.get_all_level_actors():
        l=a.get_actor_label()
        for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
            if c.get_name() in('Body','Face') or l.startswith(('PM_','PE_')): D[l+('.'+c.get_name() if not l.startswith('P') else '')]=c
    return D
def live(c,on):
    """the live face stays in the scene (the hair needs it), but the picture does not show it"""
    c.set_visibility(True); c.set_render_in_main_pass(on); c.set_render_in_depth_pass(on); c.set_cast_shadow(on)
def solo():
    """the garments play the pose themselves (a follower gives an empty copy)"""
    [live(c,True) for n,c in comps().items() if n.endswith('.Face')]
    for n,c in comps().items():
        if n.startswith('P'): c.set_leader_pose_component(None); c.set_update_animation_in_editor(True); c.set_editor_property('visibility_based_anim_tick_option',unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES); c.play_animation(unreal.load_asset('/Game/Stage1/Motion/AS_%s_Body'%('PhotoM' if n.startswith('PM') else 'PhotoE')),False); c.set_play_rate(0.); c.set_position(.03,False)
def dump(out,skip=('Shoes',)):
    D={}
    for n,c in comps().items():
        if any(s in n for s in skip): continue
        dm=grab(c); first=lambda p:[x for x in(p if isinstance(p,tuple) else (p,)) if 'List' in type(x).__name__][0]
        P=first(Q.get_all_vertex_positions(dm,False)); P=unreal.GeometryScript_List.convert_vector_list_to_array(P); T=first(Q.get_all_triangle_indices(dm,False)); T=unreal.GeometryScript_List.convert_triangle_list_to_array(T)
        D[n]=dict(V=[(v.x,v.y,v.z) for v in P],F=[(t.x,t.y,t.z) for t in T]); print('MESH',n,len(P),len(T))
    json.dump(D,open(out,'w'))
def put(js,mats=None):
    """js: name -> new world points in the same order; the skinned garment is hidden, a dynamic mesh with the same materials takes its place"""
    J=json.load(open(js)); C=comps()
    for a in LL.get_all_level_actors():
        if a.get_actor_label().startswith('Still_'): LL.destroy_actor(a)
    for n,V in J.items():
        c=C[n]; dm=grab(c); L=unreal.GeometryScript_List.convert_array_to_vector_list([unreal.Vector(*v) for v in V]); unreal.GeometryScript_MeshEdits.set_all_mesh_vertex_positions(dm,L); (None if n.endswith('.Face') else unreal.GeometryScript_Normals.recompute_normals(dm,unreal.GeometryScriptCalculateNormalsOptions()))
        a=LL.spawn_actor_from_class(unreal.DynamicMeshActor,unreal.Vector(0,0,0)); a.set_actor_label('Still_'+n); k=a.dynamic_mesh_component; k.set_dynamic_mesh(dm); k.set_cast_shadow(True)
        for i in range(c.get_num_materials()): k.set_material(i,c.get_material(i))
        live(c,False) if n.endswith('.Face') else c.set_visibility(False); print('PUT',n,len(V))
def rest(out):
    """the garments in the shape in which they were made (pattern of the cloth)"""
    for n,c in comps().items():
        c.set_leader_pose_component(None); c.stop(); c.set_animation(None); c.set_force_ref_pose(True) if hasattr(c,'set_force_ref_pose') else None
    dump(out)
