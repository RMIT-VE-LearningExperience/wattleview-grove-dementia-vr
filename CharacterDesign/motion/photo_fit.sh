# fit.sh OUT.png "garden/fill python" : pose -> dump -> clothes -> picture
cd /path/to/CharacterDesign; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python
./ue.sh "import runpy,traceback
try:
    [unreal.EditorLevelLibrary.destroy_actor(a) for a in unreal.EditorLevelLibrary.get_all_level_actors() if a.get_actor_label().startswith('Still_')]
    p=runpy.run_path('$PWD/motion/photo.py'); p['stand'](clothes=False); q=runpy.run_path('$PWD/motion/posemesh.py'); q['solo']()
except Exception: print(traceback.format_exc())" | grep -E "rror|line"; sleep 2; ./ue.sh "import runpy; runpy.run_path('$PWD/motion/posemesh.py')['dump']('/tmp/s15/pose.json')" | grep rror
rm -f /tmp/s15/fit.json; $PY motion/photo_fit.py /tmp/s15/pose.json /path/to/CharacterDesign/Saved/star15/photo_rest.json /tmp/s15/fit.json 2>&1 | grep -E "push|neck|sim|width|yields|rror|line"
[ -f /tmp/s15/fit.json ] || { echo "NO FIT"; exit 1; }
./ue.sh "import runpy; runpy.run_path('$PWD/motion/posemesh.py')['put']('/tmp/s15/fit.json')" | grep -E "rror"
zsh motion/photo_ph.sh $1 "$2"
