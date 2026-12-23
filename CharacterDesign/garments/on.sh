#!/bin/zsh
# on.sh NAME TAG "views" "mask=..,fmask=..,tint=(..),face=(..)" : put the garments on the placed character and capture
cd /path/to/CharacterDesign; ./ue.sh "import runpy,traceback,studio
try:
    c=studio.find_actor('$1'); c.set_is_temporarily_hidden_in_editor(False); c.set_actor_hidden_in_game(False)
    m=runpy.run_path('$PWD/garments/wear.py'); m['materials'](); m['wear']('$1'); m['skin']('$1',**dict($4)); studio.capture('$1','warm','$PWD/Captures/persons',only=('front_body',))
except Exception: print(traceback.format_exc())" | grep -E "rror|DONE"; sleep 3
./ue.sh "import studio
studio.capture('$1','$2','$PWD/Captures/persons',only=$3)" | tail -1
