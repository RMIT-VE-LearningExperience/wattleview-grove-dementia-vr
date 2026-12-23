"""on.py (Unreal): imp(png,name) imports the skin map on the next Slate tick; put(label,name) sets it on the Body skin of the placed character (name None = clean)."""
import unreal,studio
D='/Game/Stage1/Skin'
def imp(png,name):
    st={}
    def tick(dt):
        if st.get('b'): return
        st['b']=1; unreal.unregister_slate_post_tick_callback(st['h'])
        try:
            unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.PNG 0'); t=unreal.AssetImportTask()
            for k,v in dict(filename=png,destination_path=D,destination_name=name,automated=True,replace_existing=True,save=False,factory=unreal.TextureFactory()).items(): t.set_editor_property(k,v)
            unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); x=unreal.load_asset(D+'/'+name); s=unreal.load_asset('/MetaHumanCharacter/Optional/BodyTextures/T_Skin_V1_Body_BC_VT')
            for k in('srgb','compression_settings','virtual_texture_streaming','mip_gen_settings','lod_group','address_x','address_y'): x.set_editor_property(k,s.get_editor_property(k))
            print('SKIN MAP',unreal.EditorAssetLibrary.save_loaded_asset(x)); open('/tmp/star5/imp.log','w').write('OK '+name)
        except Exception as e: open('/tmp/star5/imp.log','w').write('ERR '+repr(e))
    st['h']=unreal.register_slate_post_tick_callback(tick)
def put(label,name):
    c=studio.find_actor(label); b=[x for x in c.get_components_by_class(unreal.SkeletalMeshComponent) if x.get_name()=='Body'][0]; m=b.get_material(0); m.set_texture_parameter_value('Basecolor VT',unreal.load_asset(D+'/'+name)); print('BRUISE',m.get_texture_parameter_value('Basecolor VT').get_name())
