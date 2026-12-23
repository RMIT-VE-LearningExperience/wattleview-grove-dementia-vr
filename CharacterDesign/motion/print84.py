"""print84.py IN.png OUT.png : the picture as a colour print of 1984 from a 35 mm compact camera (minilab paper, white border, 40 years in a frame: a little faded, light corner wear) in a wooden frame."""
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
# colour negative film on paper of 1984: soft lens, muted greens, warm skin, lifted blacks, a little less cyan after 40 years, fine grain
s=W/2400; soft=np.stack([G(a[...,c],1.2*s)*.75+G(a[...,c],4*s)*.25 for c in range(3)],2); L=soft@[.30,.55,.15]; hal=np.clip(G(np.clip(L-.72,0,1),24*s)*1.2,0,.10); a=soft+hal[...,None]*[1.,.72,.45]; L=(a@[.30,.55,.15])[...,None]
a=L+(a-L)*.74; g_=np.clip((a[...,1]-np.maximum(a[...,0],a[...,2]))*4,0,1)[...,None]; L=(a@[.30,.55,.15])[...,None]; a=a*(1-.30*g_)+L*[1.0,1.0,.90]*(.30*g_)
y,x=np.mgrid[:H,:W]/np.array([H,W])[:,None,None]; e=np.sqrt(((x-.5)/.5)**2+((y-.5)/.5)**2); a=a*(1-.20*np.clip(e-.65,0,1)**1.3)[...,None]
xp=[0,.06,.18,.40,.62,.82,1]; C=np.stack([np.interp(a[...,0],xp,[.115,.185,.325,.545,.735,.870,.955]),np.interp(a[...,1],xp,[.095,.160,.295,.515,.710,.850,.940]),np.interp(a[...,2],xp,[.105,.165,.290,.495,.680,.815,.900])],2)
for c in range(3): C[...,c]+=(noise(H,W,1.1*s,41)*.6+noise(H,W,1.3*s,50+c)*.4)*.013*(.5+1.4*C[...,c]*(1-C[...,c]))
C=np.clip(C,0,1)
# paper with the border
b=int(W*.034); PW,PH=W+2*b,H+2*b; P=np.ones((PH,PW,3))*[.93,.92,.885]; P*=(1+.006*noise(PH,PW,W/40,1)+.004*noise(PH,PW,1.2,2))[...,None]
yy,xx=np.mgrid[:PH,:PW]; dx=np.minimum(xx-b,PW-b-1-xx); dy=np.minimum(yy-b,PH-b-1-yy); q=np.minimum(dx,dy).astype(float); k=np.clip(q/(W/900)+.5,0,1)
wear=np.clip((noise(PH,PW,W/260,5)-3.6-np.clip(np.minimum(dx,dy),0,None)/(W*.012))*1.5,0,1); F=P.copy(); F[b:b+H,b:b+W]=C; k=(k*(1-.75*wear))[...,None]; A=P*(1-k)+F*k
corner=np.minimum(xx,PW-1-xx)+np.minimum(yy,PH-1-yy); stain=np.clip((noise(PH,PW,W/45,6)*.5+1.1-np.minimum(np.minimum(xx,PW-1-xx),np.minimum(yy,PH-1-yy))/(b*.8)),0,1); A*=1-stain[...,None]*[.02,.03,.06]
def line(pts,w,s,light):
    m=Image.new('L',(PW,PH),0); ImageDraw.Draw(m).line([tuple(p) for p in pts],fill=255,width=max(1,int(round(w)))); m=G(np.asarray(m,float)/255,s); return m/(m.max()+1e-6)*light
def wavy(p,q,n=26,amp=1.5): t=np.linspace(0,1,n)[:,None]; return np.array(p)*(1-t)+np.array(q)*t+np.cumsum(r.normal(size=(n,2)),0)*amp*W/2400
S=W/2400
def crease(p,q,g=1.): 
    global A
    z=wavy(p,q); gate=np.clip(noise(PH,PW,W/70,int(r.integers(99)))*.35+.65,0,1); l=line(z,2.2*S,1.0*S,.42*g)*gate; d=line(z+[4*S,3*S],5*S,4*S,.15*g); A=A*(1-d[...,None])+0; A=A*(1-l[...,None])+l[...,None]*[.90,.885,.85]
crease((PW*.975,0),(PW,PH*.045),.7); crease((0,PH*.94),(PW*.04,PH),.6)
dust=np.clip(noise(PH,PW,1.1*S,11)-4.4,0,1); A=A*(1-dust[...,None])+dust[...,None]*[.90,.885,.85]; A=np.clip(A,0,1)
# frame
f=int(W*.062); FW,FH=PW+2*f,PH+2*f; out=np.zeros((FH,FW,3)); Y,X=np.mgrid[:FH,:FW]; de=np.minimum(np.minimum(X,FW-1-X),np.minimum(Y,FH-1-Y)); hor=np.minimum(Y,FH-1-Y)<=np.minimum(X,FW-1-X)
def wood(h,w,seed):
    g_=np.random.default_rng(seed); q=G(g_.normal(size=(h,w)),(1.3*S,90*S)); q/=q.std(); q2=G(g_.normal(size=(h,w)),(7*S,240*S)); q2/=q2.std(); q3=G(g_.normal(size=(h,w)),(.7*S,14*S)); q3/=q3.std(); return .5*q+.55*q2+.25*q3
g1=np.where(hor,wood(FH,FW,21),wood(FW,FH,22).T); base=np.array([.255,.150,.085]); wd=base*(1+.20*g1)[...,None]; t=de/f
prof=np.interp(t,[0,.05,.14,.5,.80,.88,.93,1.],[.45,.85,1.18,1.0,1.10,1.25,.60,.35]); side=np.where(hor&(Y<FH/2),1.10,np.where(hor,.92,np.where(X<FW/2,1.03,.90))); wd*=(prof*side)[...,None]
chip=np.clip((noise(FH,FW,5*S,31)*.6+noise(FH,FW,20*S,32)*.8-2.75-2.2*np.minimum(np.abs(t-.03),np.abs(t-.86))*2.2)*3,0,1); wd=wd*(1-chip[...,None])+chip[...,None]*(np.array([.62,.49,.34])*(1+.12*g1)[...,None])
m=np.abs(np.minimum(X,FW-1-X)-np.minimum(Y,FH-1-Y))<1.6*S; wd[m&(de<f)]*=.4
out=np.where((de<f)[...,None],wd,0); sh=np.clip(1-(np.minimum(np.minimum(np.arange(PW)[None]*1.0,PW-1-np.arange(PW)[None]),np.minimum(np.arange(PH)[:,None]*.8,PH-1-np.arange(PH)[:,None])))/(16*S),0,1)**1.5; out[f:f+PH,f:f+PW]=A*(1-.55*sh[...,None])
Image.fromarray((np.clip(out,0,1)*255).astype('uint8')).save(O); Image.fromarray((A*255).astype('uint8')).save(O.replace('.png','_print.png')); print(O,FW,FH)
