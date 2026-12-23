import unreal
s=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
c=unreal.EditorAssetLibrary.load_asset('/Game/Stage1/MHC_Stock')
if not s.is_object_added_for_editing(c): s.try_add_object_to_edit(c)
print('CLAUDE_RESULT saved',unreal.EditorAssetLibrary.save_loaded_asset(c,False),'can_build',s.can_build_meta_human(c,True))
print('RIG',[ (x,str(getattr(c,x))[:80]) for x in dir(c) if 'rig' in x.lower() and not callable(getattr(c,x))])
p=unreal.MetaHumanCharacterTextureRequestParams() if hasattr(unreal,'MetaHumanCharacterTextureRequestParams') else None
print('PARAMS',p,[x for x in dir(p) if not x.startswith('_')][-6:])
s.request_texture_sources(c,p) if p else print([n for n in dir(unreal) if 'TextureRequest' in n or 'DownloadTexture' in n])
