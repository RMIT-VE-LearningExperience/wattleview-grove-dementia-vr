"""fabric.py: python3 fabric.py : own drawing of a 1960s cotton print, 2048 px, no seam -> FloralDress_{Colour,NormalDX,Surface}.png. One tile = .30 m of cloth. Surface R = shadow, G = roughness."""
import numpy as np,os,math; from PIL import Image,ImageDraw
OUT=os.path.dirname(os.path.abspath(__file__))+'/FloralDress_'; N=2048; TILE=.30; MM=N/(TILE*1000); SS=2; r=np.random.default_rng(1962)
f=np.fft.fftfreq(N)*N
def blur(a,sx,sy=None): sy=sx if sy is None else sy; return np.fft.ifft2(np.fft.fft2(a)*np.exp(-2*(np.pi/N)**2*((f[None]*sx)**2+(f[:,None]*sy)**2))).real
def nz(sx,sy=None): a=blur(r.normal(size=(N,N)),sx,sy); return a/a.std()
W=N*SS; K=MM*SS   # px per mm in the drawing
LAY={k:Image.new('L',(W,W),0) for k in('red','redD','blue','blueD','olive','oliveD','ochre')}; DR={k:ImageDraw.Draw(v) for k,v in LAY.items()}
def poly(k,P,v=255):
    P=np.array(P)*K
    for a in(-W,0,W):
        for b in(-W,0,W):
            Q=P+[a,b]
            if Q.max(0).min()<0 or Q.min(0).max()>W: continue
            DR[k].polygon([tuple(q) for q in Q],fill=v)
def stroke(k,P,w0,w1,v=255):
    P=np.array(P,float); t=np.gradient(P,axis=0); n=np.stack([-t[:,1],t[:,0]],1)/(np.linalg.norm(t,axis=1)[:,None]+1e-9); w=np.linspace(w0,w1,len(P))[:,None]/2*(1+.12*np.sin(np.linspace(0,9,len(P))+r.random()*6))[:,None]; poly(k,np.vstack([P+n*w,(P-n*w)[::-1]]),v)
rot=lambda P,a:np.array(P)@np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])
def petal(L,B,notch):
    t=np.linspace(0,1,34); w=B*np.sin(np.pi*t**.72)**.85*(1+.05*np.sin(7*t+r.random()*6)); x=L*t; a=np.stack([x,w/2*(1+.10*r.normal())],1); b=np.stack([x,-w/2*(1+.10*r.normal())],1); P=np.vstack([a,b[::-1]]); tip=np.exp(-(P[:,1]/(B*.16))**2)*(P[:,0]>L*.8); P[:,0]-=notch*tip; return P
def flower(c,R,col,ang,open_=1.):
    dk=col+'D'; n=5; off=r.normal(size=2)*.16   # the dark screen is a little out of place, as on an old print
    for i in range(n):
        a=ang+2*math.pi*i/n+r.normal()*.09; L=R*(1+.08*r.normal()); B=R*.80*(1+.07*r.normal()); poly(col,rot(petal(L,B,R*.10),a)+c)
        for q in(-.24,0,.24):   # veins from the centre
            s=np.linspace(.20,.60+.12*r.random()-(.10 if q else 0),12); stroke(dk,rot(np.stack([s*R,q*R*s*1.15],1),a)+c+off,.42*R/11,.10)
        s=np.linspace(-1,1,20); stroke(dk,rot(np.stack([L*(.86-.16*s**2),s*B*.33],1),a)+c+off,.16,.34) if r.random()<.75 else None
    th=np.linspace(0,2*np.pi,24); poly(dk,np.stack([np.cos(th),np.sin(th)],1)*R*.20*(1+.08*np.sin(5*th))[:,None]+c+off); poly('ochre',np.stack([np.cos(th),np.sin(th)],1)*R*.115+c+off)
    for i in range(9): a=2*math.pi*i/9+r.random()*.3; d=R*(.29+.05*r.random()); q=np.stack([np.cos(th),np.sin(th)],1)*R*.032+[d*math.cos(a),d*math.sin(a)]; poly('ochre',q+c+off)
def leaf(c,L,a,w=.36,dark=True):
    t=np.linspace(0,1,26); b=.18*r.normal(); up=np.stack([L*t,L*(w/2*np.sin(np.pi*t**.8)+b*t*(1-t))],1); lo=np.stack([L*t,L*(-w/2*np.sin(np.pi*t**.8)+b*t*(1-t))],1); poly('olive',rot(np.vstack([up,lo[::-1]]),a)+c)
    if dark: s=np.linspace(.04,.86,14); stroke('oliveD',rot(np.stack([L*s,L*b*s*(1-s)],1),a)+c+r.normal(size=2)*.12,.38,.14)
def stem(c,a,L,bend): t=np.linspace(0,1,24); P=np.stack([L*t,bend*L*t*t],1); Q=rot(P,a)+c; stroke('olive',Q,.55,.38); return Q,a+math.atan2(2*bend,1)
def bud(c,R,col,a):
    for q in(-.45,0,.45): poly(col,rot(petal(R,R*.55,0),a+q)+c)
    stroke(col+'D',rot(np.stack([np.linspace(.1,.7,8)*R,0*np.linspace(0,1,8)],1),a)+c,.3,.1); leaf(c,R*.55,a+.9,.45,False); leaf(c,R*.55,a-.9,.45,False)
T=TILE*1000; pts=[]
def place(rad,tries=5000):
    for _ in range(tries):
        p=r.random(2)*T
        if all(np.hypot(*(np.abs((p-q+T/2)%T-T/2)))>rad+q2 for q,q2 in pts): pts.append((p,rad)); return p
    return None
cols=['red','blue','red','red','blue']; big=[]
for i in range(26):   # main sprays: a flower of 21 to 27 mm with a stem, leaves and a bud
    p=place(20.5)
    if p is None: break
    big.append((p,cols[i%5]))
for p,c in big:
    R=11.4*(1+.10*r.normal()); a=r.random()*2*math.pi; s=r.choice([-1,1]); Q,e=stem(p,a,21+3*r.random(),.30*s); leaf(Q[13],8.5+r.random()*2,a+.75*s*-1); leaf(Q[17],7.2+r.random()*2,a+.95*s); bud(Q[-1],5.0,c,e); leaf(p+rot([[R*.75,0]],a+2.5)[0],8.5,a+2.5); leaf(p+rot([[R*.75,0]],a+3.3)[0],7.5,a+3.35); flower(p,R,c,r.random()*7)
n2=0
for i in range(60):   # small flowers and sprigs between them
    p=place(8.2,900)
    if p is None: break
    n2+=1; a=r.random()*2*math.pi; c='blue' if r.random()<.55 else 'red'
    if i%3<2: leaf(p,6.8,a,.40); leaf(p,6.2,a+2.0,.40); flower(p,5.6+r.random(),c,a)
    else: Q,e=stem(p-rot([[6,0]],a)[0],a,11,.2); leaf(Q[8],5,a+.8); leaf(Q[13],4.6,a-.8); bud(Q[-1],4.0,c,e)
for i in range(120):
    p=place(3.4,300)
    if p is None: break
    th=np.linspace(0,2*np.pi,14)
    for k in range(3): poly('ochre' if i%2 else 'olive',np.stack([np.cos(th),np.sin(th)],1)*.62+p+rot([[1.5,0]],2.09*k+i)[0])
print('sprays',len(big),'small',n2,'dots',i)
g={k:np.asarray(v.resize((N,N),Image.LANCZOS)).astype(np.float32)/255 for k,v in LAY.items()}
# ink on cloth: the edge follows the threads, the colour is a little uneven
wx,wy=nz(2.2)*.75,nz(2.2)*.75; yy,xx=np.mgrid[0:N,0:N]
def warp(a):
    X=xx+wx; Y=yy+wy; x0=np.floor(X).astype(int); y0=np.floor(Y).astype(int); fx,fy=X-x0,Y-y0; q=lambda i,j:a[(y0+j)%N,(x0+i)%N]; return (q(0,0)*(1-fx)+q(1,0)*fx)*(1-fy)+(q(0,1)*(1-fx)+q(1,1)*fx)*fy
# plain weave
TH=640; u=(xx+.10*nz(40)*3.2)/N*TH; v=(yy+.10*nz(40)*3.2)/N*TH; i,j=np.floor(u).astype(int)%TH,np.floor(v).astype(int)%TH; fu,fv=u%1,v%1; ro=lambda q:np.sqrt(np.clip(1-(2*q-1)**2,0,1)); tw,tf=1+.10*r.normal(size=TH)[i],1+.10*r.normal(size=TH)[j]
warpUp=((i+j)%2==0); h=np.where(warpUp,ro(fu)*(.55+.45*np.sin(np.pi*fv)),ro(fv)*(.55+.45*np.sin(np.pi*fu))*.97); slub=.5*nz(.7,26)+.5*nz(26,.7)
lin=lambda c:np.array([((q/255+.055)/1.055)**2.4 for q in c]); C=dict(red=(150,90,74),redD=(92,48,42),blue=(110,122,136),blueD=(58,68,86),olive=(118,116,84),oliveD=(80,82,54),ochre=(188,146,84))
col=np.broadcast_to(lin((238,229,208)),(N,N,3)).copy(); den=np.clip(.90+.05*nz(5)+.035*nz(60),.6,1)
for k in('olive','oliveD','red','blue','redD','blueD','ochre'):
    a=blur(warp(g[k]),.55).clip(0,1)*den*(.90+.10*h); a=a[...,None]; col=col*(1-a)+a*lin(C[k])
thr=np.where(warpUp,tw,tf); col*=((1+.018*slub+.012*nz(120))*(.93+.07*blur(h,.6)/h.mean())*(.65+.35*thr))[...,None]
sr=lambda a:np.where(a<=.0031308,12.92*a,1.055*np.clip(a,1e-6,None)**(1/2.4)-.055); I=lambda a:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8))
I(sr(col)).save(OUT+'Colour.png'); H=blur(h,.75)+.10*slub; k=1.05; dx=(np.roll(H,-1,1)-np.roll(H,1,1))*k; dy=(np.roll(H,-1,0)-np.roll(H,1,0))*k; m=np.dstack([-dx,-dy,np.ones_like(H)]); m/=np.linalg.norm(m,axis=2)[...,None]
# DirectX: green points down in the picture. The other fabrics of the project use the same sign (fabrics2.py)
I(m*.5+.5).save(OUT+'NormalDX.png'); I(np.dstack([.78+.22*h,.84+.06*(1-h),np.zeros_like(h)])).save(OUT+'Surface.png'); print('normal std',(m[...,:2].std()*127).round(1),'mean colour',sr(col.mean((0,1))).round(2))
