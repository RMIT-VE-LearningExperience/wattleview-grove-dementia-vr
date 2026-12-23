import unreal
s=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
c=unreal.EditorAssetLibrary.load_asset('/Game/Stage1/MHC_Stock'); s.try_add_object_to_edit(c)
p=unreal.MetaHumanCharacterAutoRiggingRequestParams()
print('CLAUDE_RESULT',p, [x for x in dir(p) if not x.startswith('_')][-8:])
s.request_auto_rigging(c,p)
