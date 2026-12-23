"""zoom.py OUT img img ... : 2 to 4 close face crops side by side (front, or three_quarter by the file name)"""
import sys
from PIL import Image
f=sys.argv[2:]; W=min(900,2000//len(f)); H=int(W*1.425); s=Image.new('RGB',(W*len(f),H))
for k,p in enumerate(f):
    a=Image.open(p).convert('RGB'); w,h=a.size; x=.38 if 'three' in p else .45 if 'profile' in p else .25; s.paste(a.crop((int(w*x),int(h*.18),int(w*(x+.5)),int(h*.75))).resize((W,H),Image.LANCZOS),(W*k,0))
s.save(sys.argv[1],quality=92)
