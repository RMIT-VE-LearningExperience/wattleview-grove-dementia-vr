#!/bin/zsh
# hlook.sh VERSION TAG
cd /path/to/CharacterDesign; L="$(sed "s#'Hair':'Hair/WI_Hair_S_BobLayered'#'Hair':'/Game/Stage1/Hair/WI_Hair_Enzo_v$1'#; s/Melanin=.9/Melanin=.72/" looks/Enzo_F5.txt)"
NOFRONT=1 ./dress.sh Enzo_F5 $2 "$L" "('front_face','three_quarter_face','profile_face')" 2>&1 | tail -1
python3 - $2 <<'P'
import sys; from PIL import Image
P='Captures/persons/%s_'%sys.argv[1]; t=[Image.open(P+n+'.png').convert('RGB') for n in('front_face','three_quarter_face','profile_face')]
r=Image.open('/path/to/cast-review/Portraits/Enzo-A.png').convert('RGB').crop((160,0,1040,1200)) if 0 else Image.open('/path/to/cast-review/Portraits/Enzo-A.png').convert('RGB')
h=900; w,H=r.size; r=r.crop((int(w*.2),0,int(w*.78),int(H*.75))); t=[i.crop((0,int(i.height*.12),i.width,int(i.height*.87))) for i in t]
ims=[i.resize((int(i.width*h/i.height),h)) for i in [r]+t]; o=Image.new('RGB',(sum(i.width for i in ims),h)); x=0
for i in ims: o.paste(i,(x,0)); x+=i.width
o.save('/tmp/star5/he.jpg',quality=88)
P
