"""tex.py: painted maps for the garden (own work, numpy): leaf (tomato), fig leaf, old wood, soil, grass blade is flat colour"""
import numpy as np; from PIL import Image,ImageDraw,ImageFilter; from scipy.ndimage import gaussian_filter as G
O=__file__.rsplit('/',1)[0]+'/tex/'; g=np.random.default_rng(4)
def fb(n,sc,seed=0,asp=1.):
    r=np.random.default_rng(seed); a=np.zeros((n,n)); w=1.
    for s in sc: x=G(r.normal(0,1,(n,n)),(s*asp,s),mode='wrap'); a+=w*x/x.std(); w*=.6
    return a/a.std()
def leaf(name,base,vein,lobes,n=1024):
    """u 0..1 across, v 0 (stem) .. 1 (tip)"""
    im=Image.new('L',(n,n),0); d=ImageDraw.Draw(im); m=n/2
    for y0,ang,L in lobes: 
        for s in(-1,1):
            p=[(m+s*k*L*n*np.sin(ang)*(1),n-(y0+k*L*np.cos(ang)*(1+.15*k))*n) for k in np.linspace(0,1,14)]; d.line(p,fill=190,width=7)
            for j in range(3,13,2):
                x,y=p[j]; l=.075*n*(1-j/16); [d.line([(x,y),(x+s*l*np.sin(ang+q),y-l*np.cos(ang+q))],fill=95,width=3) for q in(.75,-.75)]
    d.line([(m,n),(m,0)],fill=255,width=12); v=np.array(im.filter(ImageFilter.GaussianBlur(2.2)))/255.; c=fb(n,(60,18,5),1); f=fb(n,(2.2,),2); C=np.array(base)*(1+.13*c[...,None]+.05*f[...,None]); C=C*(1-v[...,None]*.75)+np.array(vein)*v[...,None]*.75
    Y=np.linspace(1,0,n)[:,None,None]; C=C*(1-.10*Y)+np.array([.10,.07,.0])*(np.clip(c-1.2,0,1)[...,None])*.5; Image.fromarray((np.clip(C,0,1)*255).astype('uint8')).save(O+name+'_C.png')
leaf('leaf',(.17,.30,.075),(.42,.53,.24),[(.06+.13*i,.95-.03*i,.42-.03*i) for i in range(7)]); leaf('fig',(.15,.27,.075),(.50,.56,.28),[(.03,1.05,.62),(.05,.55,.70),(.30,.8,.4),(.48,.75,.35),(.65,.7,.3)])
def wood(name,a,b,n=2048,planks=8):
    """grain along v; each plank its own tone"""
    gr=fb(n,(1.4,4,12),3,14.); lo=fb(n,(90,),5); x=np.arange(n)/n*planks; i=x.astype(int); t=np.random.default_rng(8).normal(0,1,planks)[i%planks][None,:]; f=np.clip(.5+.20*gr+.10*lo+.13*t,0,1)[...,None]; C=np.array(a)*(1-f)+np.array(b)*f; cr=np.clip(gr-1.9,0,1)[...,None]; C=C*(1-.75*cr); e=np.minimum(x%1,1-x%1)*n/planks; C=C*np.clip(.35+e/9,.35,1)[None,:,None]; Image.fromarray((np.clip(C,0,1)*255).astype('uint8')).save(O+name+'_C.png')
    h=G(gr,1.); dx=np.gradient(h,axis=1); dy=np.gradient(h,axis=0); N=np.stack([-dx*1.1,-dy*1.1,np.ones_like(h)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); Image.fromarray(((N*.5+.5)*255).astype('uint8')).save(O+name+'_N.png')
wood('wood',(.20,.155,.115),(.50,.43,.35)); wood('frame',(.075,.043,.024),(.26,.155,.085),planks=1)
s=fb(1024,(40,9,3),11); C=np.array([.105,.070,.045])*(1+.42*s[...,None]); Image.fromarray((np.clip(C,.012,1)*255).astype('uint8')).save(O+'soil_C.png'); h=G(s,1); N=np.stack([-np.gradient(h,axis=1)*3,-np.gradient(h,axis=0)*3,np.ones_like(h)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); Image.fromarray(((N*.5+.5)*255).astype('uint8')).save(O+'soil_N.png')
