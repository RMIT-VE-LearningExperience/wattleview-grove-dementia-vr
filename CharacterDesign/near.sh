#!/bin/zsh
# near.sh NAME TAG "(views)" : near fabric pictures of the placed and dressed character
cd /path/to/CharacterDesign
./ue.sh "import studio,importlib
importlib.reload(studio); print(studio.capture('$1','$2','$PWD/Captures/persons',only=${3:-('near_chest','near_waist','near_thigh','near_feet')}))" | tail -1
