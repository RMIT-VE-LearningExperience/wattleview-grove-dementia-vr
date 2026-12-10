from PIL import Image, ImageDraw, ImageChops
import os
D='C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips/'
names=[('front','front'),('left','her left side'),('right','her right side'),('back','back')]
ims=[]
for k,l in names:
    p=D+'e18_proofs/v17_a_f150_%s.png'%k
    if not os.path.exists(p): print('missing',p); continue
    im=Image.open(p).convert('RGB'); print(k,im.size)
    bg=Image.new('RGB',im.size,im.getpixel((2,2)))
    bb=ImageChops.difference(im,bg).point(lambda v:255 if v>18 else 0).getbbox()
    print(bb); ims.append((l,im,(820,107,1100,1037) if k=='front' else bb))
H=max(b[3]-b[1] for _,_,b in ims); H=int(H*1.06)
crops=[]
for l,im,b in ims:
    cy=(b[1]+b[3])//2; cx=(b[0]+b[2])//2
    w=int((b[2]-b[0])*1.15)+40
    y0=max(0,min(im.height-H,cy-H//2)); x0=max(0,min(im.width-w,cx-w//2))
    crops.append((l,im.crop((x0,y0,min(im.width,x0+w),y0+H))))
tot=sum(c.width for _,c in crops)
s=min(1.0,2800/tot)
out=Image.new('RGB',(int(tot*s),int((H+30)*s)),(20,20,20)); x=0
d=ImageDraw.Draw(out)
for l,c in crops:
    c=c.resize((int(c.width*s),int(c.height*s))); out.paste(c,(x,int(30*s))); d.text((x+8,8),l,fill=(255,255,255)); x+=c.width
os.makedirs(D+'clip_v5',exist_ok=True)
out.save(D+'clip_v5/posture_sheet_v3n.png'); print(out.size)
