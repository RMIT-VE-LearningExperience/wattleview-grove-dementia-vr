"""handmask.py: Enzo's body mask of men2 with the hands (inside the gloves) hidden -> unreal/a/body.png"""
import numpy as np; from PIL import Image,ImageDraw,ImageFilter; import tailor as t
b=t.Body('enzo'); d=b.d; m=Image.open('../men2/unreal/s/enzo_body3.png').convert('L'); S=m.width; hide=np.zeros(b.nb,bool); V=b.V[:b.nb]; aw=b.W[:b.nb][:,b.group(('arm','hand','index','middle','ring','pinky','thumb'))].sum(1)>.5
for s,sg in(('l',1),('r',-1)): h,e=b.j('hand_'+s),b.j('lowerarm_'+s); ax=t.unit(e-h); hide|=(np.linalg.norm(V-h,axis=1)<.28)&(V[:,0]*sg>0)&aw&((V-h)@ax<.028)
uv=d['BUV'][hide[d['BF']].all(1)]; print('faces',len(uv),'uv',uv.min((0,1)),uv.max((0,1)),'all',d['BUV'].min((0,1)),d['BUV'].max((0,1))); uv=uv-np.floor(uv.mean(1,keepdims=True))
o=Image.new('L',m.size,0); dr=ImageDraw.Draw(o); [dr.polygon([(float(u*S),float((1-v)*S)) for u,v in q],fill=255) for q in uv]
o=o.filter(ImageFilter.MaxFilter(9)); a=np.array(m); a[np.array(o)>0]=0; Image.fromarray(a).convert('RGB').save('unreal/a/body.png'); print('white',(np.array(m)>128).mean().round(3),(a>128).mean().round(3)); Image.fromarray(a).resize((512,512)).save('/tmp/star7/mask.png')
