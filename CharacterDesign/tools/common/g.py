import sys
from PIL import Image
o,w,h,c=sys.argv[1],*map(int,sys.argv[2:5]); f=sys.argv[5:]
s=Image.new('RGB',(w*c,h*-(-len(f)//c)))
for i,p in enumerate(f):
    a=Image.open(p).convert('RGB'); r=max(w/a.width,h/a.height); a=a.resize((round(a.width*r),round(a.height*r)),Image.LANCZOS); x,y=(a.width-w)//2,(a.height-h)//2; s.paste(a.crop((x,y,x+w,y+h)),(i%c*w,i//c*h))
s.save(o,quality=90)
