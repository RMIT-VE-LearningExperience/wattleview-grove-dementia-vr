from PIL import Image,ImageDraw
import glob,os,sys
fs=sorted(glob.glob('raw/'+sys.argv[1]+'*.jpg'))
c=Image.new('RGB',(1800,320*((len(fs)+4)//5)),'white');d=ImageDraw.Draw(c)
for n,f in enumerate(fs):
  try: im=Image.open(f).convert('RGB')
  except: continue
  w,h=im.size; im.thumbnail((350,300)); x,y=n%5*360,n//5*320; c.paste(im,(x,y)); d.text((x,y+305),f'{os.path.basename(f)} {w}x{h}',fill='black')
c.save('../ov_'+sys.argv[1]+'.jpg')
