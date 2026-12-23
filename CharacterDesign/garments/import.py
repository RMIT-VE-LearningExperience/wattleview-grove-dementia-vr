"""import.py: import the garment FBX files and the fabric maps, make the materials, save. Runs on the next Slate tick (an import inside a script call can close the editor).
runpy.run_path(import.py)['go']() ; read the result in /tmp/wg_garments.log"""
import unreal,traceback,glob,os
R='/path/to/CharacterDesign/garments/cardigan/fbx6/'; F='/path/to/cast-review/Wardrobe/Study 05/Fabrics/'
V='_v6'   # new version = new name: a re-import over an old mesh opens a file window that blocks the editor
D='/Game/Stage1/Garments'; EA=unreal.EditorAssetLibrary; AT=unreal.AssetToolsHelpers.get_asset_tools(); ME=unreal.MaterialEditingLibrary
SK='/MetaHumanCharacter/Female/Medium/NormalWeight/Body/metahuman_base_skel'
def log(*a): open('/tmp/wg_garments.log','a').write(' '.join(map(str,a))+'\n')
def task(fn,name,dst,fac,opt=None):
    t=unreal.AssetImportTask()
    for k,v in dict(filename=fn,destination_path=dst,destination_name=name,automated=True,replace_existing=True,save=False,factory=fac).items(): t.set_editor_property(k,v)
    if opt: t.set_editor_property('options',opt)
    AT.import_asset_tasks([t]); return unreal.load_asset(dst+'/'+name)
def mesh(n):
    ui=unreal.FbxImportUI()
    for k,v in dict(import_mesh=True,import_as_skeletal=True,mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH,skeleton=unreal.load_asset(SK),import_animations=False,create_physics_asset=False,import_materials=False,import_textures=False).items(): ui.set_editor_property(k,v)
    s=ui.skeletal_mesh_import_data
    for k,v in dict(import_uniform_scale=1.0,convert_scene=True,force_front_x_axis=False,import_morph_targets=False,normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items(): s.set_editor_property(k,v)
    return task(R+n+'.fbx','SK_'+n+V,D,unreal.FbxFactory(),ui)
def textures():
    unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.PNG 0')
    for f in sorted(glob.glob(F+'*.png')):
        n=os.path.basename(f)[:-4]
        if n.split('_')[0] not in('Rose','Rib','Ivory','Charcoal'): continue
        if EA.does_asset_exist(D+'/Textures/T_'+n): continue
        x=task(f,'T_'+n,D+'/Textures',unreal.TextureFactory())
        if n.endswith('NormalDX'): x.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP); x.set_editor_property('srgb',False)
        elif n.endswith('Surface'): x.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_MASKS); x.set_editor_property('srgb',False)
        EA.save_loaded_asset(x); log('tex',n,x.blueprint_get_size_x())
def outfit(st_,folder,files,masks={},texs=()):
    """outfit('S82_v8','.../s82',['Maria_Cardigan',..],{'Body':'body.png','Face':'face.png'},[(png,name,kind)]): meshes SK_<set>_<part>, masks T_<set>_BodyHide / FaceHide, more fabric maps T_<name>"""
    open('/tmp/wg_garments.log','w').write(''); st={'i':0}; X=lambda k:unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.%s 0'%k); X('FBX'); X('PNG')
    def me(f):
        ui=unreal.FbxImportUI()
        for k,v in dict(import_mesh=True,import_as_skeletal=True,mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH,skeleton=unreal.load_asset(SK),import_animations=False,create_physics_asset=False,import_materials=False,import_textures=False).items(): ui.set_editor_property(k,v)
        d=ui.skeletal_mesh_import_data
        for k,v in dict(import_uniform_scale=1.0,convert_scene=True,force_front_x_axis=False,import_morph_targets=False,normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items(): d.set_editor_property(k,v)
        x=task(folder+'/'+f+'.fbx','SK_%s_%s'%(st_,f.split('_')[-1]),D,unreal.FbxFactory(),ui); EA.save_loaded_asset(x); log('mesh',f,x is not None)
    def tx(png,n,kind):
        x=task(png,'T_'+n,D+'/Textures',unreal.TextureFactory())
        if kind=='N': x.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP)
        elif kind=='M': x.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_MASKS)
        x.set_editor_property('srgb',kind=='C'); EA.save_loaded_asset(x); log('tex',n)
    jobs=[lambda f=f: me(f) for f in files]+[lambda k=k,p=p: tx(folder+'/'+p,'%s_%sHide'%(st_,k),'M') for k,p in masks.items()]+[lambda q=q: tx(*q) for q in texs]
    def tick(dt):
        if st.get('busy'): return
        i=st['i']; st['i']+=1; st['busy']=True
        if i>=len(jobs): unreal.unregister_slate_post_tick_callback(st['h']); log('DONE'); return
        try: jobs[i]()
        except Exception: log(traceback.format_exc())
        st['busy']=False
    st['h']=unreal.register_slate_post_tick_callback(tick)
def go():
    open('/tmp/wg_garments.log','w').write('')
    st={'i':0}; unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0'); jobs=[textures]+[lambda n=n: log('mesh',mesh(n)) for n in('Maria_Cardigan','Maria_Blouse','Maria_Trousers')]
    def tick(dt):
        if st.get('busy'): return   # an import can run ticks itself
        i=st['i']; st['i']+=1; st['busy']=True
        if i>=len(jobs): unreal.unregister_slate_post_tick_callback(st['h']); log('DONE'); return
        try: jobs[i]()
        except Exception: log(traceback.format_exc())
        st['busy']=False
    st['h']=unreal.register_slate_post_tick_callback(tick)

def hide(png,name):
    """import a body hide mask (black = hidden) as T_<name>"""
    unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.PNG 0'); st={}
    def tick(dt):
        if st.get('b'): return
        st['b']=True; unreal.unregister_slate_post_tick_callback(st['h'])
        try:
            x=task(png,'T_'+name,D+'/Textures',unreal.TextureFactory()); x.set_editor_property('srgb',False); x.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_MASKS); EA.save_loaded_asset(x); log('HIDE',name,x.blueprint_get_size_x())
        except Exception: log(traceback.format_exc())
    st['h']=unreal.register_slate_post_tick_callback(tick)
