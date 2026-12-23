#!/bin/zsh
# hires.sh NAME : download the 2k skin images from Epic (needs the saved sign-in) and wait. Then save the asset.
cd /path/to/CharacterDesign
./ue.sh "import unreal,round1
c=round1.editable(unreal.load_asset('/Game/MetaHumans/Src/$1')); r=unreal.MetaHumanCharacterTextureRequestParams(); r.set_editor_property('blocking',False); r.set_editor_property('report_progress',False)
unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem).request_texture_sources(c,r)" | grep -E "rror"
for i in $(seq 20); do sleep 3; ./ue.sh "import unreal
print('HR',unreal.load_asset('/Game/MetaHumans/Src/$1').has_high_resolution_textures)" | grep -q True && { ./ue.sh "import unreal
print('SAVED',unreal.EditorAssetLibrary.save_asset('/Game/MetaHumans/Src/$1',only_if_is_dirty=False))" | grep SAVED; exit 0; }; done; echo "NO 2K SKIN"; exit 1
