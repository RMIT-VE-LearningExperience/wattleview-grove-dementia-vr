import unreal
r=unreal.AssetRegistryHelpers.get_asset_registry()
r.scan_paths_synchronous(["/Game/MetaHumans/Src"], True)
s=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
for n in ["MariaElder_R3F","MariaAge40_D","DavidReference_C","EnzoReference_B","GardenerReference_B"]:
    a=unreal.load_asset("/Game/MetaHumans/Src/"+n)
    ok=a is not None and s.try_add_object_to_edit(a)
    print("CLAUDE_RESULT",n,type(a).__name__,"edit",ok,"can_build",s.can_build_meta_human(a) if ok else None)
    if ok: s.remove_object_to_edit(a)
