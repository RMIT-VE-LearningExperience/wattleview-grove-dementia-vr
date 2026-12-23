#!/bin/zsh
# lines.sh NAME PNG : put an own face normal image (fine age lines, from _facefit/lines.py) on a character, as a skin texture override. Then save.
cd /path/to/CharacterDesign
./ue.sh "import unreal,round1,traceback
try:
    unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.PNG 0')  # Interchange closes the editor in a script call
    t=unreal.AssetImportTask(); t.set_editor_property('factory',unreal.TextureFactory())
    for k,v in dict(filename='$2',destination_path='/Game/MetaHumans/Src/Skin',destination_name='T_$1_FaceNormal',automated=True,replace_existing=True,save=False).items(): t.set_editor_property(k,v)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); x=unreal.load_asset('/Game/MetaHumans/Src/Skin/T_$1_FaceNormal')
    for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_NORMALMAP,lod_group=unreal.TextureGroup.TEXTUREGROUP_CHARACTER_NORMAL_MAP).items(): x.set_editor_property(k,v)
    unreal.EditorAssetLibrary.save_loaded_asset(x)
    c=round1.editable(unreal.load_asset('/Game/MetaHumans/Src/$1')); s=c.get_editor_property('skin_settings').copy(); o=s.texture_overrides.copy()
    f=o.face; f[unreal.FaceTextureType.NORMAL]=x; o.set_editor_property('face',f); s.set_editor_property('texture_overrides',o); s.set_editor_property('enable_texture_overrides',True)
    S=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem); S.commit_skin_settings(c,s)
    q=c.get_editor_property('skin_settings'); print('OVR',q.enable_texture_overrides,q.texture_overrides.face, q.skin.face_texture_index, 'SAVED',unreal.EditorAssetLibrary.save_asset('/Game/MetaHumans/Src/$1',only_if_is_dirty=False))
except Exception: print(traceback.format_exc())"
