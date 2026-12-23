"""measure.py CAPS.json : face proportions and skin colour of each capture against its portrait. Units: % of the distance between the eye centres."""
import json,sys,os,numpy as np
from PIL import Image
S='/path/to/cast-review/Portraits/'; C='../WattleviewGrove-stage1/Captures/persons/'
por={**json.load(open('portraits.json')),**json.load(open('portraits_maria.json'))}; cap=json.load(open(sys.argv[1]))
def path(n): return 'crops/'+n if n.startswith('Maria') else S+n
def m(p):
    p=np.array(p)[:,:2]; e=lambda *i:p[list(i)].mean(0); iod=np.linalg.norm(e(263,362)-e(33,133)); d=lambda a,b:100*np.linalg.norm(p[a]-p[b])/iod
    return dict(temple=d(127,356),cheek=d(234,454),jaw_hi=d(132,361),jaw=d(58,288),jaw_lo=d(172,397),chinw=d(150,379),chin=d(149,378),length=d(10,152),mouth=d(61,291),nose=d(129,358),nose_len=d(168,2),lip_chin=d(17,152),eyew=(d(33,133)+d(263,362))/2,eyeopen=(d(159,145)+d(386,374))/2,brow_eye=(d(105,159)+d(334,386))/2,lips=d(0,17),corner=100*((p[61,1]+p[291,1])/2-p[13,1])/iod)
def col(f,p):
    a=np.asarray(Image.open(f).convert('RGB'),float); p=np.array(p)[:,:2]; r=[]
    for i in (50,280,151,205,425):
        x,y=p[i].astype(int); r.append(np.median(a[y-9:y+9,x-9:x+9].reshape(-1,3),0))
    return np.mean(r,0).round().astype(int)
for n,c in cap.items():
    k=[x for x in por if x.startswith(n.split('_')[0][:7]) ][0]; a,b=m(por[k]['pts']),m(c['pts'])
    print('\n%s against %s'%(n,k)); print(' '.join('%s %.0f>%.0f'%(q,b[q],a[q]) for q in a)); print('skin rgb now',col(C+n,c['pts']),'portrait',col(path(k),por[k]['pts']))
