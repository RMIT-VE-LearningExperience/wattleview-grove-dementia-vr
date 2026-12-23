#!/bin/zsh
# facecap.sh NAME TAG [views] : capture with the full skin detail. The skin images are virtual textures: only the main editor view loads their detail, so this points it at the face first.
cd /path/to/CharacterDesign; V=${3:-"('front_face','three_quarter_face','profile_face')"}
for a in 0 50 -50 85; do ./ue.sh "import studio,math
a=studio.find_actor('$1'); h=studio.head_point(a); f=math.radians(a.get_actor_rotation().yaw+90+$a); p=unreal.Vector(h.x+48*math.cos(f),h.y+48*math.sin(f),h.z)
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.editor_set_viewport_realtime(True)
unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(p,unreal.MathLibrary.find_look_at_rotation(p,h)); les.editor_invalidate_viewports()" >/dev/null; sleep 1.5; done
./ue.sh "import studio
print(studio.capture('$1','$2','$PWD/Captures/persons',only=$V))" | tail -1
