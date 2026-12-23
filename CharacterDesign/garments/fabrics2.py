"""fabrics2.py : fabric maps (1024, they repeat without a seam) -> fabrics2/<name>_Colour|NormalDX|Surface.png. Colour is near white: the material tint gives the colour. Surface R = shadow, G = roughness.
Twill = woven trousers (2/1 twill, 63 threads), Jersey = fine cotton knit, Felt = boiled wool, Sock = fine rib knit."""
import numpy as np,sys,os; from PIL import Image; from multiprocessing import Pool
N=1024; OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fabrics2/'); y,x=np.mgrid[0:N,0:N]/N
def blur(a,sx,sy=None):
    sy=sx if sy is None else sy; f=np.fft.fftfreq(N)*N; return np.fft.ifft2(np.fft.fft2(a)*np.exp(-2*(np.pi/N)**2*((f[None]*sx)**2+(f[:,None]*sy)**2))).real
def nz(r,sx,sy=None): a=blur(r.normal(size=(N,N)),sx,sy); return a/a.std()
def save(n,h,col,k,rough,ao):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; m=np.dstack([-dx,-dy,np.ones_like(h)]); m/=np.linalg.norm(m,axis=2)[...,None]
    I=lambda a:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)); I(m*.5+.5).save(OUT+n+'_NormalDX.png'); I(col).save(OUT+n+'_Colour.png'); I(np.dstack([ao,rough,np.zeros_like(h)])).save(OUT+n+'_Surface.png'); print(n,'normal std',(m[...,:2].std()*127).round(1),'colour mean',col.mean((0,1)).round(2))
def twill():
    r=np.random.default_rng(1); T=63; wob=.10*nz(r,14)/T; u=(x+wob*.6)*T; v=(y+.10*nz(r,14)/T*.6)*T; i,j=np.floor(u).astype(int),np.floor(v).astype(int); fu,fv=u-i,v-j; s=(i+j)%3   # warp on top for two threads, below for one
    ps=((v+i)%3)/3; env=np.sin(np.pi*np.clip(ps/(2/3),0,1))**.6*(ps<2/3); warp=np.sqrt(np.clip(1-(2*fu-1)**2,0,1))*(.35+.65*env); pt=((u+j+1)%3)/3; e2=np.sin(np.pi*np.clip(pt/(1/3),0,1))**.6*(pt<1/3); weft=np.sqrt(np.clip(1-(2*fv-1)**2,0,1))*(.30+.55*e2); top=warp>=weft; h=np.maximum(warp,weft)
    tw=1+.07*r.normal(size=T+2)[i%T]; tf=1+.07*r.normal(size=T+2)[j%T]; fw=1+.16*nz(r,.7,9); ff=1+.16*nz(r,9,.7); c=np.where(top,tw*fw*.86,tf*ff*1.06); c*=1+.05*nz(r,22)+.03*nz(r,90); c*=.55+.45*blur(h,.8); h2=h+.05*nz(r,.8,4); c=c/c.mean()*.72
    save('Twill',blur(h2,.7),np.repeat(c[...,None],3,2),5.0,.86+.05*(1-h),.55+.45*h)
def twill2():   # quiet wool twill 2/2: clear diagonal lines, even colour; 64 threads
    r=np.random.default_rng(11); T=64; w=.05*nz(r,14)/T; u=(x+w)*T; v=(y+.05*nz(r,14)/T)*T; i,j=np.floor(u).astype(int)%T,np.floor(v).astype(int)%T; fu,fv=u%1,v%1
    ps=((j+fv+i)%4)/4; env=np.sin(np.pi*np.clip(ps/.5,0,1))**.5*(ps<.5); pt=((i+fu+j+2)%4)/4; e2=np.sin(np.pi*np.clip(pt/.5,0,1))**.5*(pt<.5); ro=lambda f:np.sqrt(np.clip(1-(2*f-1)**2,0,1))
    warp=ro(fu)*(.35+.65*env); weft=ro(fv)*(.25+.50*e2); top=warp>=weft; h=np.maximum(warp,weft); a=1+.025*r.normal(size=T)[i]; b=1+.025*r.normal(size=T)[j]; c=np.where(top,a*(1+.05*nz(r,.7,7)),.80*b*(1+.05*nz(r,7,.7))); c*=1+.012*nz(r,60); c*=.55+.45*blur(h,.8); c=c/c.mean()*.72
    save('Twill2',blur(h+.03*nz(r,.8,3),1.),np.repeat(c[...,None],3,2),6.5,.86+.05*(1-h),.55+.45*h)
def jersey():
    F='/path/to/cast-review/Wardrobe/Study 05/Fabrics/'; g=lambda n:np.asarray(Image.open(F+'Rose_%s.png'%n).convert('RGB')).astype(float)/255; r=np.random.default_rng(2); c=g('Colour').mean(2); c=c/blur(c,40); c=(c-c.mean())*.75+.86; c*=1+.02*nz(r,1.2); s=g('Surface'); I=lambda a:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8))
    I(np.repeat(c[...,None],3,2)).save(OUT+'Jersey_Colour.png'); Image.open(F+'Rose_NormalDX.png').convert('RGB').save(OUT+'Jersey_NormalDX.png'); I(s).save(OUT+'Jersey_Surface.png'); print('Jersey',c.mean().round(2))
def felt():
    r=np.random.default_rng(3); h=np.zeros((N,N)); c=np.zeros((N,N)); n=26000; M=90; a=r.random(n)*2*np.pi; b=r.normal(size=n)*.022; px=r.random(n)*N; py=r.random(n)*N; tone=r.normal(size=n); lev=r.random(n)
    for k in range(M):
        X=px.astype(int)%N; Y=py.astype(int)%N; e=np.sin(np.pi*(k+.5)/M); m=lev*e>h[Y,X]; h[Y[m],X[m]]=(lev*e)[m]; c[Y[m],X[m]]=tone[m]; a+=b+r.normal(size=n)*.06; px+=np.cos(a); py+=np.sin(a)
    h=blur(h,.8)+.04*nz(r,16)+.05*nz(r,5); cc=.80*(1+.12*blur(c,.6)+.018*nz(r,14)+.015*nz(r,60)); q=(h-h.min())/np.ptp(h); cc*=.72+.45*q; save('Felt2',h,np.repeat(cc[...,None],3,2),2.6,.94+0*h,.6+.4*q)
def sock():
    r=np.random.default_rng(4); R=20; S=40; u=x*R; f=u%1; rib=np.sin(np.pi*np.clip(f/.68,0,1))**.7*(f<.68); st=.5+.5*np.sin(2*np.pi*(y*S+.45*np.abs((f/.68)-.5))); h=rib*(.75+.25*st)+.04*nz(r,1.0,3); c=.80*(1+.05*nz(r,1.0,4)+.03*nz(r,30)); c*=.55+.5*np.clip(blur(h,.8),0,1); save('Sock',blur(h,1.),np.repeat(c[...,None],3,2),7.,.9+0*h,.5+.5*np.clip(h,0,1))
if __name__=='__main__':
    F={'Twill2':twill2,'Jersey':jersey,'Felt2':felt,'Sock':sock}; W=sys.argv[1:] or list(F)
    with Pool(4) as p: [q.get() for q in [p.apply_async(F[f]) for f in W]]
    o=Image.new('RGB',(500*len(W),1000))
    for i,n in enumerate(W): o.paste(Image.open(OUT+n+'_Colour.png').crop((0,0,500,500)),(i*500,0)); o.paste(Image.open(OUT+n+'_NormalDX.png').crop((0,0,500,500)),(i*500,500))
    o.save('/tmp/star6/fab.jpg',quality=90)
