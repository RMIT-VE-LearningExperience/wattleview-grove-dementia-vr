"""shoe_tex.py: the leather of David's shoes, baked in the atlas of shoes2.py (.64 m, 4096 px) -> fabrics/Shoe_{Colour,NormalDX,Surface}.png. Burnished toe, heel, sole line and seams; grain, pores, creases at the ball."""
import numpy as np,os,sys; from PIL import Image; from scipy.ndimage import gaussian_filter as gf; from scipy.spatial import cKDTree
D=os.path.dirname(os.path.abspath(__file__)); A=np.load(D+'/work/shoe_atlas.npz'); S=int(os.environ.get('RES',4096)); TILE=float(A['tile']); mm=S/(TILE*1000); rng=np.random.default_rng(7)
at=np.zeros((S,S,4),np.float32); at[...,3]=.05; cov=np.zeros((S,S),bool); part=np.zeros((S,S),np.int8)
for i in range(int(A['n'])):
    P,U,E=A[f'P{i}'],A[f'U{i}'],A[f'E{i}']; a,b=P.shape[:2]; I,J=np.meshgrid(np.arange(a-1),np.arange(b-1),indexing='ij'); id=lambda x,y:(x*b+y).ravel(); q=np.stack([id(I,J),id(I+1,J),id(I+1,J+1),id(I,J+1)],1); F=np.vstack([q[:,:3],q[:,[0,2,3]]]); X=np.c_[P.reshape(-1,3),np.minimum(E,.05).reshape(-1)]; uv=np.c_[U[...,0].ravel()/TILE*S,(1-U[...,1].ravel()/TILE)*S]-.5
    for f in F:
        t=uv[f]; lo=np.floor(t.min(0)-1.5).astype(int).clip(0,S-1); hi=np.ceil(t.max(0)+1.5).astype(int).clip(0,S-1); x,y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); d=(t[1,0]-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(t[1,1]-t[0,1])
        if abs(d)<1e-9: continue
        w1=((x-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(y-t[0,1]))/d; w2=((t[1,0]-t[0,0])*(y-t[0,1])-(x-t[0,0])*(t[1,1]-t[0,1]))/d; w0=1-w1-w2; h=np.hypot(*(t.max(0)-t.min(0)))+1; k=np.minimum(np.minimum(w0,w1),w2)>-min(.6,2.5/h); 
        if k.any(): at[y[k],x[k]]=w0[k][:,None]*X[f[0]]+w1[k][:,None]*X[f[1]]+w2[k][:,None]*X[f[2]]; cov[y[k],x[k]]=True; part[y[k],x[k]]=i+1
from scipy.ndimage import distance_transform_edt as edt
j=edt(~cov,return_distances=False,return_indices=True); at=at[j[0],j[1]]; part=part[j[0],j[1]]; X,Y,Z,E=[at[...,k] for k in range(4)]
G=lambda a,s:gf(a,s,mode='wrap')
def noise(s,seed=None): r=rng.standard_normal((S,S)).astype(np.float32); n=G(r,np.array(s)*mm); return n/n.std()
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
feather=-.0040-.0060*sm(Y,.085,.165)+.0065*sm(Y,.205,.310)**1.3; H=Z-feather
yy,xx=np.mgrid[0:S,0:S].astype(np.float32)
# grain: small irregular cells, a second larger order, pores
def cells(n,wob):
    P=rng.random((n,2))*S; Q=np.vstack([P+[a*S,b*S] for a in(-1,0,1) for b in(-1,0,1)]); Q=Q[((Q>-40)&(Q<S+40)).all(1)]; w1,w2=noise(.5)*wob*mm,noise(.5)*wob*mm; d=cKDTree(Q).query(np.stack([(xx+w1).ravel(),(yy+w2).ravel()],1),2,workers=8)[0]; return ((d[:,1]-d[:,0]).reshape(S,S)/mm).astype(np.float32)
A_=(TILE*1000)**2; e1=cells(int(A_/.85),.10); g1=np.exp(-(e1/.13)**1.2)
pol=.50*sm(Y,.215,.285)+.35*sm(Y,.06,.01)          # polished parts: the grain is flatter
dep=np.clip(1+.35*noise(7),.3,1.7)*(1-.6*pol)
por=G((rng.random((S,S))>.9988).astype(np.float32),.10*mm); por/=por.max()
h=-.030*G(g1,.05*mm)*dep-.035*por*(1-.5*pol)+.010*noise(.7)+.05*noise(4.5)+.10*noise(14)
# creases at the ball: lines across the vamp, deeper on the inner and outer side of the middle
vamp=part==1; xr=X+.012; cr=np.zeros((S,S),np.float32); top=sm(H,.006,.022)
wob=noise(5)*.00055+noise(16)*.0011
for y0,cu,am,wd,x0,xw in((.1975,3.2,.55,.00075,-.020,.030),(.2020,2.2,.85,.00085,.000,.040),(.2068,2.9,.45,.00065,.022,.020),(.2085,1.4,.75,.00080,-.026,.024),(.2140,1.8,.60,.00075,-.006,.030),(.2190,1.0,.32,.0006,.012,.020),(.1935,3.6,.35,.0006,.010,.018)):
    d=Y-(y0-.002+cu*xr**2*1.6+wob); m=np.exp(-((X-x0)/xw)**4)*top; cr+=am*m*(-np.exp(-(d/wd)**2)+.45*np.exp(-((d-2.6*wd)/(1.7*wd))**2)+.45*np.exp(-((d+2.6*wd)/(1.7*wd))**2))
fz_=sm(Y,.186,.198)*(1-sm(Y,.216,.232))*top; # fine wrinkles, long across the foot
r=rng.standard_normal((S,S)).astype(np.float32); fw=G(r,(.42*mm,3.6*mm)); fw/=fw.std(); fine=-np.clip(np.abs(fw)*-1+.55,0,1)
cr=(.58*cr*np.clip(.75+.45*noise(7),.15,1.3)+.13*fine*fz_)*vamp; h=h+cr
# quarters: soft wrinkles behind the ball and at the ankle
q=part==2; h+=q*(.10*G(noise((1.2,5)),.2*mm))*sm(Y,.10,.14)*sm(H,.01,.03)
# seams: the leather sinks at the stitch rows
h+=np.where(part>=2,-.10*np.exp(-((E-.0024)/.0006)**2)-.10*np.exp(-((E-.0044)/.0006)**2),0)*(part!=4)
# colour (linear)
lin=lambda c:(np.array(c)/255.)**2.2; light,mid,dark=lin((126,76,45)),lin((101,58,34)),lin((40,22,15))
burn=.62*sm(Y+.0035*noise(9),.232,.306)**1.2+.45*sm(Y,.055,-.006)+.55*np.exp(-np.clip(H,0,1)/.0052)*(part<3)+.50*np.exp(-E/.0021)*(part>=2)+.20*np.exp(-((E-.0034)/.0022)**2)*(part>=2)
burn=np.clip(burn+.07*noise((9,13))+.03*noise(2.5),0,.92); hl=np.clip(.45+.22*noise(17)+.10*noise(5),0,1)*(1-burn)
c=mid*(1-hl[...,None])+light*hl[...,None]; c=c*(1-burn[...,None])+dark*burn[...,None]
c=c*np.clip(1-.16*G(g1,.05*mm)*dep-.35*por+np.clip(cr,-.5,.4)*.30+.02*noise(.35),.3,1.4)[...,None]; c[...,1:]*=(1+.02*noise(11))[...,None]; c=np.clip(c,0,1)**(1/2.2)
rough=.44-.11*pol+.05*G(g1,.08*mm)+.10*fz_*vamp+.035*noise(6)+.02*noise(1.2)+.10*np.exp(-np.clip(H,0,1)/.004)*(part<3)+.05*np.clip(-cr,0,1)
ao=1-.25*G(g1,.06*mm)*dep-.45*np.clip(-cr,0,1)-.30*np.exp(-E/.0010)*0
BO=1.45; hp=h*mm*BO; gx=(np.roll(hp,-1,1)-np.roll(hp,1,1))/2; gy=(np.roll(hp,1,0)-np.roll(hp,-1,0))/2; N=np.stack([-gx,gy,np.ones_like(hp)],2); N/=np.linalg.norm(N,axis=2,keepdims=True)
f=lambda a,s:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(D+'/fabrics/Shoe_'+s+'.png'); f(c,'Colour'); f(N*.5+.5,'NormalDX'); f(np.dstack([ao,rough,(h-h.min())/np.ptp(h)]),'Surface')
print('Q covered %.2f'%cov.mean(),'slope 99%% %.2f'%np.percentile(np.hypot(gx,gy),99),'rough',np.percentile(rough,[2,50,98]).round(2))
