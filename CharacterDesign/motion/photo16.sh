# photo16.sh PREFIX "garden python" [views] : take -> pose, clothes, big picture, near pictures
cd /path/to/CharacterDesign; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python
nc -z 127.0.0.1 $(grep -oE "^PORT *= *[0-9]+" live_unreal_exec.py | grep -oE "[0-9]+") || { echo "EDITOR NOT RUNNING"; exit 1; }
$PY motion/photo_take.py | grep -vE "unknown curves \[\]" || exit 1
zsh motion/photo_fit.sh $PWD/Saved/star16/$1.png "$2"; zsh motion/near16.sh $1 "$3"
