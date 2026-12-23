"""importhair.py (Unreal): go(name, abc) imports a hair file as /Game/Stage1/Hair/<name> and makes its binding and wardrobe item WI_<name> (copies of the free M_Layered set-up).
Runs on the next Slate tick; the result is in /tmp/wg_hair.log. A new version needs a new name."""
import unreal,traceback
D='/Game/Stage1/Hair'; EA=unreal.EditorAssetLibrary; AT=unreal.AssetToolsHelpers.get_asset_tools(); B='/MetaHumanCharacter/Optional/Grooms/Bindings/Hair/'
def log(*a): open('/tmp/wg_hair.log','a').write(' '.join(map(str,a))+'\n')
def make(name,abc,width,like,rot):
    o=unreal.GroomImportOptions(); c=o.get_editor_property('conversion_settings'); c.set_editor_property('rotation',unreal.Vector(*rot)); c.set_editor_property('scale',unreal.Vector(1,1,1)); o.set_editor_property('conversion_settings',c)
    t=unreal.AssetImportTask()
    for k,v in dict(filename=abc,destination_path=D,destination_name=name,automated=True,replace_existing=True,save=False,factory=unreal.HairStrandsFactory(),options=o).items(): t.set_editor_property(k,v)
    AT.import_asset_tasks([t]); g=unreal.load_asset(D+'/'+name); log('GROOM',g)
    src=unreal.load_asset('/MetaHumanCharacter/Optional/Grooms/GroomAssets/Hair/%s/%s'%(like,like))
    ma=src.get_editor_property('hair_groups_materials'); g.set_editor_property('hair_groups_materials',ma)
    rs=list(g.get_editor_property('hair_groups_rendering')); log('GROUPS',len(rs))
    sr=list(src.get_editor_property('hair_groups_rendering'))[0]
    for i,r in enumerate(rs):
        r.import_text(sr.export_text()); q=r.get_editor_property('geometry_settings'); q.set_editor_property('hair_width',width); q.set_editor_property('hair_width_override',True); r.set_editor_property('geometry_settings',q); rs[i]=r
    g.set_editor_property('hair_groups_rendering',rs)
    ph=list(g.get_editor_property('hair_groups_physics'))
    for p in ph: q=p.get_editor_property('solver_settings'); q.set_editor_property('enable_simulation',False); p.set_editor_property('solver_settings',q)
    g.set_editor_property('hair_groups_physics',ph); EA.save_loaded_asset(g)
    b=EA.duplicate_asset(B+like+'_Binding',D+'/'+name+'_Binding'); b.set_editor_property('groom',g); b.set_editor_property('source_skeletal_mesh',None); EA.save_loaded_asset(b); log('BIND',b.get_editor_property('groom').get_name(),b.get_editor_property('source_skeletal_mesh'))
    w=EA.duplicate_asset(B+'WI_'+like,D+'/WI_'+name); w.set_editor_property('principal_asset',b); EA.save_loaded_asset(w); log('ITEM',w.get_path_name(),w.get_editor_property('principal_asset'))
def go(name,abc,width=.009,like='Hair_M_Layered',rot=(-90,0,0)):
    open('/tmp/wg_hair.log','w').write(''); st={}
    unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.ABC 0')
    def tick(dt):
        if st.get('b'): return
        st['b']=True; unreal.unregister_slate_post_tick_callback(st['h'])
        try: make(name,abc,width,like,rot)
        except Exception: log(traceback.format_exc())
        log('DONE')
    st['h']=unreal.register_slate_post_tick_callback(tick)
