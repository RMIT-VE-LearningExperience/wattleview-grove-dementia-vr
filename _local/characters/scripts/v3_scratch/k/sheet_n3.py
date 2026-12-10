import sys
from PIL import Image, ImageDraw
pose=sys.argv[1]; acts=sys.argv[2].split(','); out=sys.argv[3]
views=['side','nape','front','back','q34back']
# crop centre 1080x1080 of 1920x1080, scale to 540
cell=540; S=Image.new('RGB',(cell*len(acts),cell*len(views)),(20,20,20)); d=ImageDraw.Draw(S)
for r,v in enumerate(views):
    for c,a in enumerate(acts):
        im=Image.open(f'N3_{pose}_{a}_{v}.png').convert('RGB'); w,h=im.size
        im=im.crop(((w-h)//2,0,(w+h)//2,h)).resize((cell,cell))
        S.paste(im,(c*cell,r*cell)); d.text((c*cell+8,r*cell+6),f'{pose} {a} {v}',fill=(255,255,0))
S.save(out); print(out,S.size)
