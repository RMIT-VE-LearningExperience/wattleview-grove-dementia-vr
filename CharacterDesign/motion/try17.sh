# try17.sh PREFIX : take -> fit -> big preview -> contacts (about 50 s)
cd /path/to/CharacterDesign; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python
$PY motion/photo_take.py | grep -E "MARIA|bend|rror"; zsh motion/photo_fit.sh $PWD/Saved/star17/$1.png "" | grep -E "rror|DONE|FAIL|NO|yields"
cp /tmp/s15/pose.json Saved/star17/pose_$1.json; cp /tmp/s15/fit.json Saved/star17/fit_$1.json; $PY motion/contacts.py /tmp/s15/pose.json /tmp/s15/fit.json | grep -vE "AT range"
$PY -c "
from PIL import Image; im=Image.open('Saved/star17/$1.png').convert('RGB'); W,H=im.size; print(W,H); k=W/2400; a=im.crop([int(v*k) for v in (600,560,1500,1460)]).resize((1100,1100),3); im.thumbnail((1500,1100)); c=Image.new('RGB',(im.width+1100,1100)); c.paste(im,(0,0)); c.paste(a,(im.width,0)); c.save('/tmp/s17/$1.png')"
