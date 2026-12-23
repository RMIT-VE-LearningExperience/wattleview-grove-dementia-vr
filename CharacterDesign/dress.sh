#!/bin/zsh
# dress.sh NAME TAG "look(...) keyword arguments" [views] : apply a look on a FRESH copy and capture it.
# Facts (Mac, 5.7.4): a skin commit with unchanged values seems to be ignored, so another texture is set first.
# Hair with guides (scalp hair, some brows) shows only when the editor window is IN FRONT during reset_grooms + wake_hair
# and the warm capture (proven 2026-12-22). front.sh does this. In a batch: NOFRONT=1 and call front.sh on/off once around it.
# Copies of Orlando and Lorenzo refuse all hair items: use Victor as the base.
cd /path/to/CharacterDesign; F=$PWD/Content/Python/claude/08_person.py; O=$PWD/Captures/persons
V=${4:-"('front_face','three_quarter_face','profile_face')"}
./ue.sh "import runpy,studio
p='/Game/MetaHumans/Src/$1'
for o in unreal.EditorLevelLibrary.get_all_level_actors():
    l=o.get_actor_label()
    if l!='$KEEP' and o.get_components_by_class(unreal.SkeletalMeshComponent): studio.remove('/Game/MetaHumans/Src/'+l,l)
studio.place(p,'$1',yaw=0.0)
k=dict($3)
if k.get('skin'): k['skin']=dict(k['skin'],face_texture_index=k['skin']['face_texture_index']+1)
runpy.run_path('$F')['look']('$1',**k)
a=studio.find_actor('$1')
print('GROOMS',[g.get_editor_property('groom_asset').get_name() for g in a.get_components_by_class(unreal.GroomComponent) if g.get_editor_property('groom_asset')])" | grep -E "GROOMS|WARN|rror|xception"
sleep 1
./ue.sh "import runpy,studio
runpy.run_path('$F')['look']('$1',**{k:v for k,v in dict($3).items() if k in ('skin','accents','polish')})" | grep -E "rror|xception"
sleep 2
./ue.sh "import studio
studio.capture('$1','warm','$O',only=('front_face',))" >/dev/null; sleep 1
[ -z "$NOFRONT" ] && ./front.sh on
./ue.sh "import studio
print('RESET',studio.reset_grooms('$1',('Hair','Eyebrows'))); studio.wake_hair()" | grep RESET; sleep 3
./ue.sh "import studio
studio.capture('$1','warm','$O',only=('front_face',))" >/dev/null; sleep 2
./ue.sh "import studio
print('CLAUDE_RESULT',studio.capture('$1','$2','$O',only=$V))" | tail -1
[ -z "$NOFRONT" ] && ./front.sh off; true
