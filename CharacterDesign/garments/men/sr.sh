#!/bin/zsh
# sr.sh "views" [args]
cd ${0:a:h}; for w in ${=WHO:-david enzo}; do n=Polo; [[ $w = enzo ]] && n=Shirt; (~/Documents/Unreal-Projects/_facefit/.venv/bin/python shirt.py $w ${=2} 2>&1 | sed "s/^/$w /"; ./go.sh $w "$1" "Shoes Trousers $n ${=X}" $3) & done; wait
