import unreal
at=unreal.AssetToolsHelpers.get_asset_tools(); EAL=unreal.EditorAssetLibrary
ar=unreal.AssetRegistryHelpers.get_asset_registry()
pre=[a for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/MetaHumanCharacter','MetaHumanCharacter'),True)]
print('CLAUDE_RESULT presets',len(pre),[str(a.package_name) for a in pre][:80])
w=[a for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/MetaHumanCharacterPalette','MetaHumanWardrobeItem'),True)]
print('WARD',len(w),[str(a.package_name).split('/')[-1] for a in w][:120])
p='/Game/Stage1/MHC_Stock'
c=EAL.load_asset(p) if EAL.does_asset_exist(p) else at.create_asset('MHC_Stock','/Game/Stage1',unreal.MetaHumanCharacter,unreal.MetaHumanCharacterFactoryNew())
s=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
print('EDIT',s.try_add_object_to_edit(c)); print('CAN',s.can_build_meta_human(c)); print(s.request_auto_rigging.__doc__[:600]); print(s.request_texture_sources.__doc__[:500])
EAL.save_loaded_asset(c)
