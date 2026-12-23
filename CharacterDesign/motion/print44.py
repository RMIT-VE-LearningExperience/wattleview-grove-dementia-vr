"""print16.py IN.png OUT.png : the picture as a 1944 black-and-white silver print (white border, creases, scratches, worn edges) in a worn wooden frame. Eyebrows of Enzo: BROWS = boxes in parts of the picture."""
import sys,numpy as np
from PIL import Image,ImageFilter,ImageDraw
from scipy.ndimage import gaussian_filter as G,map_coordinates
I,O=sys.argv[1:3]; r=np.random.default_rng(7); im=Image.open(I).convert('RGB'); W,H=im.size; a=np.asarray(im,float)/255
def noise(h,w,s,seed=0):
    q=G(np.random.default_rng(seed).normal(size=(h,w)),s,mode='wrap'); return (q-q.mean())/q.std()
def retouch(a):
    """darker eyebrows: only pixels that are darker than the skin round them, inside two soft boxes"""
    L=a.mean(2); s=W/1662
    for cx,cy,w,h,t in BROWS:
        y,x=np.mgrid[:H,:W]; u=(x-cx*W)*np.cos(t)+(y-cy*H)*np.sin(t); v=-(x-cx*W)*np.sin(t)+(y-cy*H)*np.cos(t); m=np.clip(1.6-((u/(w*W))**2+(v/(h*H))**2)*1.2,0,1)
        d=np.clip((G(L,9*s)-G(L,.8*s))*22+.25,0,1); a=a*(1-(.40*m*d)[...,None])
    return a
BROWS=eval(sys.argv[3]) if len(sys.argv)>3 else []
a=retouch(a)
# 1944 silver print: panchromatic film (skin a little light, green mid grey), soft lens, small halation, lifted blacks, soft whites, grain
L=np.clip(a@[.34,.48,.18],0,1); s=W/2400; soft=G(L,1.5*s)*.72+G(L,5*s)*.28; hal=np.clip(G(np.clip(L-.72,0,1),26*s)*1.5,0,.12); L=np.clip(soft+hal,0,1)
y,x=np.mgrid[:H,:W]/np.array([H,W])[:,None,None]; e=np.sqrt(((x-.5)/.5)**2+((y-.5)/.5)**2); L=L*(1-.30*np.clip(e-.60,0,1)**1.3)
L=np.interp(L,[0,.06,.18,.40,.62,.82,1],[.10,.185,.325,.53,.72,.86,.93])
gr=noise(H,W,1.15*s,41)*.7+noise(H,W,2.4*s,42)*.45; L=L+gr*.016*(.35+1.6*L*(1-L)*2); L+=.012*noise(H,W,W/9,43)
TONE=np.array([1.,.982,.945]); C=np.clip(L,0,1)[...,None]*TONE
# paper with the border
b=int(W*.034); PW,PH=W+2*b,H+2*b; P=np.ones((PH,PW,3))*[.90,.885,.845]; P*=(1+.018*noise(PH,PW,W/60,1)+.012*noise(PH,PW,1.2,2))[...,None]
yy,xx=np.mgrid[:PH,:PW]; dx=np.minimum(xx-b,PW-b-1-xx); dy=np.minimum(yy-b,PH-b-1-yy); q=np.minimum(dx,dy).astype(float); q+=noise(PH,PW,W/500,3)*W/3500+noise(PH,PW,W/90,4)*W/3000; k=np.clip(q/(W/900)+.5,0,1)
wear=np.clip((noise(PH,PW,W/260,5)-2.3-np.clip(np.minimum(dx,dy),0,None)/(W*.012))*1.5,0,1); F=P.copy(); F[b:b+H,b:b+W]=C; k=(k*(1-.75*wear))[...,None]; A=P*(1-k)+F*k
corner=np.minimum(xx,PW-1-xx)+np.minimum(yy,PH-1-yy); stain=np.clip((noise(PH,PW,W/45,6)*.5+1.1-np.minimum(np.minimum(xx,PW-1-xx),np.minimum(yy,PH-1-yy))/(b*.8)),0,1); A*=1-stain[...,None]*[.07,.10,.15]
def line(pts,w,s,light):
    m=Image.new('L',(PW,PH),0); ImageDraw.Draw(m).line([tuple(p) for p in pts],fill=255,width=max(1,int(round(w)))); m=G(np.asarray(m,float)/255,s); return m/(m.max()+1e-6)*light
def wavy(p,q,n=26,amp=1.5): t=np.linspace(0,1,n)[:,None]; return np.array(p)*(1-t)+np.array(q)*t+np.cumsum(r.normal(size=(n,2)),0)*amp*W/2400
S=W/2400
def crease(p,q,g=1.): 
    global A
    z=wavy(p,q); gate=np.clip(noise(PH,PW,W/70,int(r.integers(99)))*.35+.65,0,1); l=line(z,2.2*S,1.0*S,.42*g)*gate; d=line(z+[4*S,3*S],5*S,4*S,.15*g); A=A*(1-d[...,None])+0; A=A*(1-l[...,None])+l[...,None]*[.90,.885,.85]
crease((PW*.965,0),(PW,PH*.075),1.); crease((0,PH*.88),(PW*.085,PH),1.); crease((PW*.90,PH),(PW,PH*.89),.9); crease((0,PH*.10),(PW*.055,0),.8); crease((PW*.505,0),(PW*.503,PH*.15),.65); crease((PW*.50,PH),(PW*.505,PH*.93),.7); crease((0,PH*.47),(PW*.10,PH*.475),.55)
for i in range(12):
    p=np.array([r.uniform(0,PW),r.uniform(0,PH)]); 
    if abs(p[0]/PW-.55)<.20 and p[1]/PH<.55: continue      # no scratch on the faces
    t=r.uniform(0,np.pi); n=r.uniform(20,150)*S; l=line(wavy(p,p+[np.cos(t)*n,np.sin(t)*n],8,.8),1,.6*S,r.uniform(.15,.42)); A=A*(1-l[...,None])+l[...,None]*[.90,.885,.85]
dust=np.clip(noise(PH,PW,1.1*S,11)-4.1,0,1); A=A*(1-dust[...,None])+dust[...,None]*[.90,.885,.85]; A=np.clip(A,0,1)
# frame
f=int(W*.062); FW,FH=PW+2*f,PH+2*f; out=np.zeros((FH,FW,3)); Y,X=np.mgrid[:FH,:FW]; de=np.minimum(np.minimum(X,FW-1-X),np.minimum(Y,FH-1-Y)); hor=np.minimum(Y,FH-1-Y)<=np.minimum(X,FW-1-X)
def wood(h,w,seed):
    g_=np.random.default_rng(seed); q=G(g_.normal(size=(h,w)),(1.3*S,90*S)); q/=q.std(); q2=G(g_.normal(size=(h,w)),(7*S,240*S)); q2/=q2.std(); q3=G(g_.normal(size=(h,w)),(.7*S,14*S)); q3/=q3.std(); return .5*q+.55*q2+.25*q3
g1=np.where(hor,wood(FH,FW,21),wood(FW,FH,22).T); base=np.array([.255,.150,.085]); wd=base*(1+.20*g1)[...,None]; t=de/f
prof=np.interp(t,[0,.05,.14,.5,.80,.88,.93,1.],[.45,.85,1.18,1.0,1.10,1.25,.60,.35]); side=np.where(hor&(Y<FH/2),1.10,np.where(hor,.92,np.where(X<FW/2,1.03,.90))); wd*=(prof*side)[...,None]
chip=np.clip((noise(FH,FW,5*S,31)*.6+noise(FH,FW,20*S,32)*.8-2.15-2.2*np.minimum(np.abs(t-.03),np.abs(t-.86))*2.2)*3,0,1); wd=wd*(1-chip[...,None])+chip[...,None]*(np.array([.62,.49,.34])*(1+.12*g1)[...,None])
m=np.abs(np.minimum(X,FW-1-X)-np.minimum(Y,FH-1-Y))<1.6*S; wd[m&(de<f)]*=.4
out=np.where((de<f)[...,None],wd,0); sh=np.clip(1-(np.minimum(np.minimum(np.arange(PW)[None]*1.0,PW-1-np.arange(PW)[None]),np.minimum(np.arange(PH)[:,None]*.8,PH-1-np.arange(PH)[:,None])))/(16*S),0,1)**1.5; out[f:f+PH,f:f+PW]=A*(1-.55*sh[...,None])
Image.fromarray((np.clip(out,0,1)*255).astype('uint8')).save(O); Image.fromarray((A*255).astype('uint8')).save(O.replace('.png','_print.png')); print(O,FW,FH)
