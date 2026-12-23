import sys; from PIL import Image
o=sys.argv[1]; f=sys.argv[2:]; n=2 if len(f)<7 else 6; w=960 if n==2 else 400; h=w*9//16
c=Image.new('RGB',(n*w,h*((len(f)+n-1)//n)))
for i,p in enumerate(f): c.paste(Image.open(p).convert('RGB').resize((w,h)),((i%n)*w,(i//n)*h))
c.save(o)
