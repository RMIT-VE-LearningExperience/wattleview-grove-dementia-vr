# dressdown.sh : raw dress on the body pose of the photograph with both of her arms relaxed -> Saved/star17/dress_down.json
cd /path/to/CharacterDesign; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python
ARMSDOWN=1 $PY motion/photo_take.py | grep -E "MARIA|rror"
./ue.sh "import runpy
[unreal.EditorLevelLibrary.destroy_actor(a) for a in unreal.EditorLevelLibrary.get_all_level_actors() if a.get_actor_label().startswith('Still_')]
p=runpy.run_path('$PWD/motion/photo.py'); p['stand'](clothes=False); q=runpy.run_path('$PWD/motion/posemesh.py'); q['solo']()" | grep -E "rror|line"; sleep 2; ./ue.sh "import runpy; runpy.run_path('$PWD/motion/posemesh.py')['dump']('/tmp/s17/down.json')" | grep rror
$PY -c "import json; json.dump(dict(V=json.load(open('/tmp/s17/down.json'))['PM_Dress']['V']),open('Saved/star17/dress_down.json','w'))"
