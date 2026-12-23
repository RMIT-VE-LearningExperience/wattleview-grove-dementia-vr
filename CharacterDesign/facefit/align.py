"""align.py CAPS.json OUT.jpg name... : portrait and capture at the same eye position and scale, then a half and half picture, with level lines."""
import json,sys,numpy as np,cv2
S='/path/to/cast-review/Portraits/'; C='../WattleviewGrove-stage1/Captures/persons/'
por={**json.load(open('portraits.json')),**json.load(open('portraits_maria.json'))}; cap=json.load(open(sys.argv[1])); W,H,I=560,760,150
def al(f,p):
    p=np.array(p)[:,:2]; a,b=p[[33,133]].mean(0),p[[263,362]].mean(0); d=b-a; s=I/np.hypot(*d); t=-np.arctan2(d[1],d[0]); c=(a+b)/2
    M=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])*s; o=np.array([W/2,330])-M@c
    return cv2.warpAffine(cv2.imread(f),np.c_[M,o],(W,H),flags=cv2.INTER_AREA,borderValue=(60,60,60))
rows=[]
for n in sys.argv[3:]:
    k=[x for x in por if x.startswith(n[:7])][0] if n[:5]=='Maria' else n.split('_')[0]+'-A.png'
    a=al(('crops/' if k[:5]=='Maria' else S)+k,por[k]['pts']); b=al(C+n+'_front_face.png',cap[n+'_front_face.png']['pts'])
    h=np.concatenate([a[:,:W//2],b[:,W//2:]],1); r=np.concatenate([a,b,h],1)
    for y in range(180,760,90): cv2.line(r,(0,y),(3*W,y),(255,255,0),1)
    cv2.putText(r,n,(W+8,24),0,.7,(255,255,255),2); rows.append(r)
g=len(rows)//2 if len(rows)>2 else 1
cv2.imwrite(sys.argv[2],np.concatenate([np.concatenate(rows[i::g],1) for i in range(g)],0),[1,88])
