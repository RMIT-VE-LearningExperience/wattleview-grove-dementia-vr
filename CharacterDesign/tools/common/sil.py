import json,sys,numpy as np
np.seterr(all='ignore')
from PIL import Image,ImageDraw
o=sys.argv[1]; T=sys.argv[2:]; W=300; S=4.2; im=Image.new('RGB',(W*len(T),1460),'white'); d=ImageDraw.Draw(im)
for i,t in enumerate(T):
    j=json.load(open(f'/tmp/star3/{t}.json')); B=np.array(j['Body']); F=np.array(j['Face']); b={k:np.array(v[:3]) for k,v in j['bones'].items()}; z0=B[:,2].min(); 
    fy=np.sign(b['ball_l'][1]-b['foot_l'][1]); sx=abs(b['upperarm_l'][0]); arm=lambda P:P[~((abs(P[:,0])>sx-1)&(P[:,2]>b['thigh_l'][2]-25))]
    Bt=arm(B); A=np.vstack([Bt,F]); H=np.vstack([B,F])[:,2].max()-z0
    M=A[abs(A[:,0])<1.0]; zz=np.arange(.45*H,H,1.0); bk=[]
    for z in zz:
        q=M[abs(M[:,2]-z0-z)<.9]; bk.append((q[:,1]*fy).min() if len(q) else np.nan)
    bk=np.array(bk); r=zz/H; g=lambda a,c:np.nanmin(np.where((r>a)&(r<c),bk,np.nan)); G=lambda a,c:np.nanmax(np.where((r>a)&(r<c),bk,np.nan))
    but=g(.47,.56); lum=G(.56,.68); th=g(.70,.84); nape=G(.84,.91)
    n1=b['neck_01'];
    print(f"{t:8} H {H:.0f} neck_01 {(n1[2]-z0)/H:.3f} head {(b['head'][2]-z0)/H:.3f} hipjoint {(b['thigh_l'][2]-z0)/H:.3f} | lumbar depth {lum-(but+th)/2:.1f} thoracic-butt {but-th:.1f} nape fwd {nape-th:.1f} | shoulderJ {2*sx/H:.3f} arm {np.linalg.norm(b['upperarm_l']-b['lowerarm_l'])/H:.3f}/{np.linalg.norm(b['hand_l']-b['lowerarm_l'])/H:.3f}")
    for P,ax,oy in((A,1,0),(np.vstack([B,F]),0,720)):
        c=Image.new('L',(W,720),255); dd=ImageDraw.Draw(c); sc=700/H if ax else 700/H*.8
        for p in P: x=W/2+(p[ax]*fy if ax else p[0])*sc; y=715-(p[2]-z0)*sc; dd.point((x,y),0); dd.ellipse((x-1.6,y-1.6,x+1.6,y+1.6),fill=70)
        im.paste(c,(i*W,oy))
    d.text((i*W+8,6),t,fill='red')
im.save(o)
