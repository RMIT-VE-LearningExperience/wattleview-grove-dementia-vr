"""wristform.py BIND.json OUT.json [keep=.25] : smooth line from the forearm into the hand (both arms) on the bind-pose body; keeps `keep` of the bone bump and all fine detail.
For each direction round the arm the radius is fitted with one cubic along the arm (10 cm above to 3 cm below the wrist joint); the skin moves by the difference (soft window)."""
import json,sys,numpy as np; sys.path.insert(0,'motion'); from act import unit
from scipy.ndimage import gaussian_filter
def ease(x): x=np.clip(x,0,1); return x*x*x*(10-15*x+6*x*x)
def form(D,keep=.1,lo=(-10,-6),hi=(1.5,5.),fit=(-11,5.5)):
    V=np.array(D['Body']); O=V.copy(); B={n:np.array(v[:3]) for n,v in D['bones'].items()}
    for k in 'lr':
        e,h=B['lowerarm_'+k],B['hand_'+k]; a=unit(h-e); r=B['index_01_'+k]-B['pinky_01_'+k]; r=unit(r-a*(r@a)); d=np.cross(a,r); q=V-h; s,x,y=q@a,q@r,q@d; R=np.hypot(x,y); t=np.arctan2(y,x)
        m=(s>fit[0]-1)&(s<fit[1]+1)&(R<9)&(np.linalg.norm(q,axis=1)<14)
        S=np.arange(fit[0],fit[1]+.01,.25); A=np.radians(np.arange(-180,180,5)); F=np.zeros((len(S),len(A)))
        for i,s0 in enumerate(S):   # local mean radius (weights by distance along and round the arm)
            w=np.exp(-((s[m]-s0)/.45)**2)[:,None]*np.exp(-((((t[m][:,None]-A)+np.pi)%(2*np.pi)-np.pi)/np.radians(9))**2)+1e-12; F[i]=(w*R[m][:,None]).sum(0)/w.sum(0)
        c=np.polyfit(S,F,3,w=np.where((S<-7)|(S>2.),1.,.35)); T=sum(c[j]*S[:,None]**(3-j) for j in range(4)); X=gaussian_filter(T-F,(1,1.2),mode=('nearest','wrap'))*(1-keep)
        W=ease((S-lo[0])/(lo[1]-lo[0]))*(1-ease((S-hi[0])/(hi[1]-hi[0]))); X*=W[:,None]
        fi=np.clip((s[m]-S[0])/.25,0,len(S)-1.001); fj=((t[m]-A[0])/np.radians(5))%len(A); i0=fi.astype(int); j0=fj.astype(int)%len(A); u,v=fi-i0,fj-np.floor(fj); j1=(j0+1)%len(A)
        dl=(X[i0,j0]*(1-v)+X[i0,j1]*v)*(1-u)+(X[i0+1,j0]*(1-v)+X[i0+1,j1]*v)*u; dl=dl*((s[m]>fit[0])&(s[m]<fit[1])); O[m]+=(r*np.cos(t[m])[:,None]+d*np.sin(t[m])[:,None])*dl[:,None]
        print(k,'moved',int((abs(dl)>.02).sum()),'skin in %.2f out %.2f cm'%(dl.min(),dl.max()))
    return O
if __name__=='__main__':
    D=json.load(open(sys.argv[1])); D['Body']=form(D,*(float(x) for x in sys.argv[3:4])).tolist(); json.dump(D,open(sys.argv[2],'w'))
