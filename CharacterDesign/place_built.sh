#!/bin/zsh
# usage: place_built.sh NAME : place an assembled character alone in the studio, capture four views, make a sheet
cd /path/to/CharacterDesign; P=Captures/persons; N=$1
./ue.sh "import runpy,studio
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    if a.get_actor_label().startswith('Stock_') or a.get_actor_label().endswith('_Built'): unreal.EditorLevelLibrary.destroy_actor(a)
studio.relight()
runpy.run_path('$PWD/Content/Python/claude/10_place_built.py')['run']('$N',False)" | grep -E "MESH|GROOM|Error|Trace"
sleep 2
./ue.sh "import studio; studio.capture('$N','warm','$PWD/$P',only=('front_face',))" >/dev/null; sleep 3
./ue.sh "import studio; print(studio.capture('$N','$N','$PWD/$P',only=('front_face','three_quarter_face','front_body','three_quarter_body')))" | grep -v '^$' | tail -1
~/Documents/Unreal-Projects/_facefit/.venv/bin/python ~/Documents/Unreal-Projects/_facefit/sheet.py $P/$N.jpg 4 450 $P/${N}_{front_face,three_quarter_face,front_body,three_quarter_body}.png
