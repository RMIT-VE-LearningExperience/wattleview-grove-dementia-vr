import unreal
B={}
def f(dt):
    if B.get('x'): return
    B['x']=1; unreal.unregister_slate_post_tick_callback(B['h']); o='/path/to/CharacterDesign/Saved/motion.status'
    try:
        t=unreal.AssetImportTask(); [t.set_editor_property(k,v) for k,v in dict(filename='/tmp/s16/imp/T_G_photo.png',destination_path='/Game/Stage1/Garden',destination_name='T_G_photo',replace_existing=True,automated=True,save=True,factory=unreal.TextureFactory()).items()]
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); a=unreal.load_asset('/Game/Stage1/Garden/T_G_photo'); open(o,'w').write('DONE tex %s'%a.blueprint_get_size_x())
    except Exception as e: open(o,'w').write('DONE rror %s'%e)
B['h']=unreal.register_slate_post_tick_callback(f)
