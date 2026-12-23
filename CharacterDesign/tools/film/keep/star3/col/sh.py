from PIL import Image,ImageDraw
import shutil
# file, out name, crop box as fractions (centre x, centre y, width)
L=[('p1_2','polo1',.54,.19,.46),('s1_1','polo2',.51,.14,.50),('s1_3','polo3',.55,.42,.85),
   ('w7_2','work1',.46,.24,.72),('w6_0','work2',.47,.22,.48),('w9_0','work3',.50,.30,.34)]
c=Image.new('RGB',(1800,1200),'white')
for n,(f,o,cx,cy,cw) in enumerate(L):
  shutil.copy(f'raw/{f}.jpg',o+'.jpg')
  im=Image.open(o+'.jpg').convert('RGB');W,H=im.size;s=int(cw*W)
  x=max(0,min(W-s,int(cx*W-s/2)));y=max(0,min(H-s,int(cy*H-s/2)))
  t=im.crop((x,y,x+s,y+s)).resize((600,600),Image.LANCZOS);ImageDraw.Draw(t).text((8,585),o,fill='red')
  c.paste(t,(n%3*600,n//3*600))
c.save('sheet.jpg',quality=92)
