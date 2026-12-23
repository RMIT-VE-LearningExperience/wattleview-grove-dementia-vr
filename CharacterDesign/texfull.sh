#!/bin/zsh
# texfull.sh NAME TYPE OUT.png : write a virtual skin image (NORMAL or BASECOLOR) at full detail.
# Only the main editor view loads the detail of a virtual texture: this script shows the image on a plane, moves the editor view over it, then captures the plane.
cd /path/to/CharacterDesign
P="import runpy
m=runpy.run_path('$PWD/Content/Python/claude/12_texplane.py')"
view(){ ./ue.sh "les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.editor_set_viewport_realtime(True)
unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(unreal.Vector($1,$2,5024),unreal.Rotator(roll=0,pitch=-90,yaw=-90)); les.editor_invalidate_viewports()" >/dev/null; }
./ue.sh "$P
print(m['setup']('$1','$2'))"
for y in -40 -20 0 20 40; do for x in -34 0 34; do view $x $y; sleep .8; done; done
./ue.sh "$P
print(m['shoot']('${3:h}','${3:t}')); m['clean']()"; stat -f %z $3
