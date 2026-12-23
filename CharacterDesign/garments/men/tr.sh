#!/bin/zsh
cd ${0:a:h}; for w in david enzo; do (~/Documents/Unreal-Projects/_facefit/.venv/bin/python trousers.py $w 2>&1 | sed "s/^/$w /"; ./go.sh $w "l0,l40 l90,l180" "Shoes Trousers" $1) & done; wait
