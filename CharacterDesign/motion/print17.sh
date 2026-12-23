# print17.sh PREFIX : big picture -> crop -> 1984 print -> two full-size contact crops
cd /path/to/CharacterDesign; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python
$PY -c "
from PIL import Image
im=Image.open('Saved/star17/$1_big.png').convert('RGB'); W,H=im.size; h=.775; w=h*H*1.36/W; x=.53-w/2-.012; y=.05
im.crop((int(x*W),int(y*H),int((x+w)*W),int((y+h)*H))).resize((2400,1765),3).save('Saved/star17/$1_crop.png'); im.crop((650,640,1430,1400)).resize((1560,1520),3).save('/tmp/s17/$1_c.png')"
$PY motion/print84.py Saved/star17/$1_crop.png Saved/star17/$1_framed.png "[]"; sips -Z 1800 Saved/star17/$1_framed.png --out /tmp/s17/$1_f.png > /dev/null
