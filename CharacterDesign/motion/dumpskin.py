"""dumpskin.py (Unreal): the true posed shape of the person and the clothes, as Unreal draws them (all corrective joints). go(LABEL,TAKE,[frames at 30 fps],OUTDIR,[G_ names]) writes NAME_FFF.f32 (x,y,z in cm, world) and NAME.i32 (triangles). Read with motion/truth.py."""
import unreal,runpy,array,os,time,traceback
R='/path/to/CharacterDesign/'; M=runpy.run_path(R+'motion/motion.py'); ST=R+'Saved/motion.status'; import studio
Q=unreal.GeometryScript_MeshQueries; L=unreal.GeometryScript_List
def grab(c):
    m=unreal.DynamicMesh(); unreal.GeometryScript_SceneUtils.copy_mesh_from_component(c,m,unreal.GeometryScriptCopyMeshFromComponentOptions(),True); return m
def put(c,name,f,out,tri):
    m=grab(c); r=Q.get_all_vertex_positions(m,False); v=[x for x in (r if isinstance(r,tuple) else (r,)) if isinstance(x,unreal.GeometryScriptVectorList)][0]; a=array.array('f'); [a.extend((p.x,p.y,p.z)) for p in L.convert_vector_list_to_array(v)]; open(out+'/%s_%03d.f32'%(name,f),'wb').write(a.tobytes())
    if tri: r=Q.get_all_triangle_indices(m,False); v=[x for x in (r if isinstance(r,tuple) else (r,)) if isinstance(x,unreal.GeometryScriptTriangleList)][0]; a=array.array('i'); [a.extend((p.x,p.y,p.z)) for p in L.convert_triangle_list_to_array(v)]; open(out+'/%s.i32'%name,'wb').write(a.tobytes())
def go(label,take,frames,out,garments,wait=8):
    os.makedirs(out,exist_ok=True); b,f=M['start'](label); M['_now'].clear(); M['_now']['lead']=True; B='/Game/Stage1/Motion/AS_%s_Body'%take; C=dict(Body=b,FaceHead=f)
    for g in garments: C[g]=studio.find_actor(g).skeletal_mesh_component
    s=dict(i=0,n=0,t=time.time()); open(ST,'w').write('RUN')
    def end(m): unreal.unregister_slate_post_tick_callback(s['h']); open(ST,'w').write(m)
    def tick(dt):
        try:
            if s['i']>=len(frames): end('DONE dump %d in %.0f s'%(len(frames),time.time()-s['t'])); return
            fr=frames[s['i']]
            if s['n']==0: M['pose'](b,f,dict(body=(B,fr/30.),face=(B.replace('Body','Face'),fr/30.)))
            s['n']+=1
            if s['n']<wait+(8 if s['i']==0 else 0): unreal.EditorLevelLibrary.editor_invalidate_viewports(); return
            for n,c in C.items(): put(c,n,fr,out,s['i']==0)
            s['i']+=1; s['n']=0
        except Exception: end('FAIL '+traceback.format_exc())
    s['h']=unreal.register_slate_post_tick_callback(tick); print('QUEUED')
