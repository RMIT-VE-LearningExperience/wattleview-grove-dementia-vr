from PIL import Image, ImageDraw
D='/path/to/cast-review/Maria/Study 10/'
a=Image.open(D+'Maria-Reference-10b.jpg').convert('RGB'); b=Image.open('/path/to/CharacterDesign/Captures/persons/R1_Maria82_R1_front_face.png').convert('RGB')
# (image, left iris, right iris)
L=[('Portrait A, 82',a,(1116,373),(1220,373)),('Study 10b',a,(1565,374),(1668,374)),('Unreal now (R1 = copy of A8)',b,(470,656),(726,656))]
o=Image.new('RGB',(1000,3*400)); d=ImageDraw.Draw(o)
for i,(n,im,p,q) in enumerate(L):
    s=(q[0]-p[0])/420; cx=(p[0]+q[0])/2; cy=p[1]; c=im.crop((int(cx-500*s),int(cy-220*s),int(cx+500*s),int(cy+180*s))).resize((1000,400),3)
    if i==2: c=c.point(lambda v:min(255,int((v/255)**.6*255)))
    o.paste(c,(0,400*i)); d.text((10,400*i+10),n,fill=(255,255,255))
o.save('/tmp/star11/eyes.jpg',quality=92)
