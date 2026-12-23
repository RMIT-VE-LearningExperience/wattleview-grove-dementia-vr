import sys
from PIL import Image
out,n,*f=sys.argv[1:]; n=int(n); I=[Image.open(x).convert('RGB') for x in f]; w,h=I[0].size; R=-(-len(I)//n)
o=Image.new('RGB',(w*n,h*R))
for i,x in enumerate(I): o.paste(x.resize((w,h)) if x.size!=(w,h) else x,(i%n*w,i//n*h))
o.save(out,quality=90)
