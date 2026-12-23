#!/bin/zsh
# tint.sh NAME "tint=(..),face=(..)" TAG "(views)" : body and face skin tint on the placed character (say it again after each placement), then capture
cd /path/to/CharacterDesign; ./ue.sh "import runpy,traceback,studio
try: runpy.run_path('$PWD/garments/wear.py')['skin']('$1',**dict($2)); studio.capture('$1','warm','$PWD/Captures/persons',only=('front_body',))
except Exception: print(traceback.format_exc())" | grep -E "rror|xcept"; sleep 1.5
./facecap.sh "$1" "$3" "$4"
