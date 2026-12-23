"""bodymask.py david|enzo IN OUT : fills the holes of the body mask. All MetaHuman bodies have the same UV layout: trunk, legs and feet are always under the clothes (taken from Maria's complete mask); the arms stay as measured, 4 px larger."""
import sys; from PIL import Image,ImageFilter,ImageChops
a=Image.open(sys.argv[2]).convert('L'); W=a.width; m=Image.open('garments/cardigan/s82za/body.png').convert('L').resize(a.size); arm=Image.new('L',a.size,0)
for b in((0,0,.342,.352),(.658,0,1,.352)): arm.paste(255,tuple(int(x*W) for x in b))
w_=dict(david=(.215,.18),enzo=(.31,.26))[sys.argv[1]]   # below the sleeve nothing is hidden (the first mask had false strips on the forearm)
for b in((0,w_[0],.342,.352),(.658,w_[0],1,.352),(.27,w_[1],.342,.352),(.658,w_[1],.73,.352)): a.paste(255,tuple(int(x*W) for x in b))
Image.composite(a.filter(ImageFilter.MinFilter(9)),ImageChops.darker(a,m),arm).convert('RGB').save(sys.argv[3])
