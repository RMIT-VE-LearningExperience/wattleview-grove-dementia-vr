#!/bin/zsh
# near.sh NAME "[8 frames]" X0,Y0,X1,Y1 OUT.jpg [COLS] : test frames of the take (no new bake) at 1920x1080, cut to a box, lighter for the eye
cd /path/to/CharacterDesign; NOBAKE=1 SIZE=1920,1080 ./motion/perf.sh $1 "$2" >/dev/null 2>&1; ~/Documents/Unreal-Projects/_facefit/.venv/bin/python - $1 $3 $4 ${5:-2} <<'P'
import sys,glob; from PIL import Image,ImageDraw
n,b,o,c=sys.argv[1:]; b=tuple(map(int,b.split(','))); c=int(c); f=sorted(glob.glob(f'Captures/clips/test_{n}2/*.png')); w=1920//c; h=int(w*(b[3]-b[1])/(b[2]-b[0])); S=Image.new('RGB',(w*c,h*-(-len(f)//c)))
for i,p in enumerate(f): a=Image.open(p).convert('RGB').crop(b).resize((w,h),3).point(lambda v:min(255,int((v/255)**.62*255))); ImageDraw.Draw(a).text((8,8),p[-8:-4],fill='white'); S.paste(a,((i%c)*w,(i//c)*h))
S.save(o,quality=90)
P
