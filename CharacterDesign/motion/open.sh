#!/bin/zsh
# open.sh NAME : closes the other persons and opens NAME for editing on a Slate tick (a rigged person that opens in the direct call stops the editor: TaskGraph.cpp:689)
cd /path/to/CharacterDesign; rm -f Saved/open.status
./ue.sh "import studio
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    l=a.get_actor_label()
    if l.startswith('G_'): unreal.EditorLevelLibrary.destroy_actor(a)
    elif l!='$KEEP' and a.get_components_by_class(unreal.SkeletalMeshComponent): studio.remove('/Game/MetaHumans/Src/'+l,l)
B={}
def f(dt):
    if B.get('x'): return
    B['x']=1; unreal.unregister_slate_post_tick_callback(B['h']); S=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem); c=unreal.load_asset('/Game/MetaHumans/Src/$1')
    r=S.is_object_added_for_editing(c) or S.try_add_object_to_edit(c); open('$PWD/Saved/open.status','w').write('OPEN $1 %s'%r)
B['h']=unreal.register_slate_post_tick_callback(f)" | grep -E "rror"
for i in {1..160}; do [ -f Saved/open.status ] && break; sleep .5; done; cat Saved/open.status; echo
