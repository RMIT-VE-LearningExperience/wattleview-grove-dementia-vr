import sys; from PIL import Image
import importlib.util
def rd(f):
    b=open(f,'rb').read(8)
    if b[:4]==b'\x89PNG': return Image.open(f).convert('RGB')
    im=Image.open(f); return im.convert('RGB')
o,box,sc,cols=sys.argv[1:5]; x0,y0,x1,y1=map(int,box.split(',')); L=[rd(f).crop((x0,y0,x1,y1)) for f in sys.argv[5:]]; w,h=int((x1-x0)*float(sc)),int((y1-y0)*float(sc)); c=int(cols); S=Image.new('RGB',(w*c,h*-(-len(L)//c)))
for i,a in enumerate(L): S.paste(a.resize((w,h),3),(i%c*w,i//c*h))
S.save(o)
