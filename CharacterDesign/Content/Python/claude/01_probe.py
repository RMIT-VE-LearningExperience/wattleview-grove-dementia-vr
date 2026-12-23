import unreal
names=[n for n in dir(unreal) if 'MetaHuman' in n]
print('CLAUDE_RESULT n=%d'%len(names)); print(' '.join(names)[:2500])
s=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem) if hasattr(unreal,'MetaHumanCharacterEditorSubsystem') else None
print('SUB',[m for m in dir(s) if not m.startswith('_')] if s else None)
print('PLUG',unreal.SystemLibrary.get_engine_version(), unreal.Paths.get_project_file_path())
