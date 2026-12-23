#!/bin/zsh
# all.sh "views" OUT.jpg cropx0 cropx1 : all parts together
cd ${0:a:h}; ./look.sh "$1" /tmp/gard/s.jpg 500 1000 work/Enzo_{Shirt,Trousers,Shoes,Apron,Hat,Gloves}.npz | tail -4
~/Documents/Unreal-Projects/_facefit/.venv/bin/python - "$@" <<'P'
import sys; from PIL import Image
a,b=float(sys.argv[3]),float(sys.argv[4]); im=[Image.open(f'/tmp/gard/enzo_{v}.png').convert('RGB') for v in sys.argv[1].split()]; h=max(i.height for i in im); c=[i.resize((int(i.width*h/i.height),h)) for i in im]; c=[i.crop((int(i.width*a),0,int(i.width*b),h)) for i in c]; o=Image.new('RGB',(sum(i.width for i in c),h)); x=0
for i in c: o.paste(i,(x,0)); x+=i.width
o.thumbnail((2000,2000)); o.save(sys.argv[2],quality=88)
P
