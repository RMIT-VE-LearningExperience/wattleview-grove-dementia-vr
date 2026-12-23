import sys,glob
from PIL import Image
out,cols,w,step,a,b,d=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]),sys.argv[7]
F=[f'{d}/{i:04d}.png' for i in range(a,b,step)]; I=[Image.open(f).convert('RGB') for f in F]; h=int(w*I[0].height/I[0].width); r=-(-len(I)//cols); S=Image.new('RGB',(cols*w,r*h))
for k,i in enumerate(I): S.paste(i.resize((w,h),Image.LANCZOS),(k%cols*w,k//cols*h))
S.save(out,quality=88)
