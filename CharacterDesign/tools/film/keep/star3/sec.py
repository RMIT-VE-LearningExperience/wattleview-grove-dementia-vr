"""sec.py TAG.json ... : sections of the wrist (hand frame: d = to the back of the hand, r = to the thumb side), cm"""
import json,sys,numpy as np; sys.path.insert(0,'motion'); from act import unit
from scipy.spatial import ConvexHull
def sec(path,k='l',st=(-10,-8,-6,-5,-4,-3,-2,-1,0,1,2,3,4,5,6)):
    D=json.load(open(path)); V=np.array(D['Body']); B={n:np.array(v[:3]) for n,v in D['bones'].items()}; e,h=B['lowerarm_'+k],B['hand_'+k]; a=unit(h-e); mm=unit(B['middle_01_'+k]-h); r=B['index_01_'+k]-B['pinky_01_'+k]; r=unit(r-a*(r@a)); d=np.cross(a,r); c=B['middle_03_'+k]-B['middle_01_'+k]; d=d if d@c<0 else -d
    W=V[np.linalg.norm(V-h,axis=1)<16]; q=(W-h); s,x,y=q@a,q@r,q@d; print(path.split('/')[-1],k,'bend hand to back %.0f'%np.degrees(np.arcsin(mm@d)),'to thumb %.0f'%np.degrees(np.arcsin(mm@r))); O=[]
    for t in st:
        m=abs(s-t)<.55
        if t>1: m&=(np.hypot(x,y)<7)
        if m.sum()<8: continue
        P=np.c_[x[m],y[m]]; H=P[ConvexHull(P).vertices]; per=np.linalg.norm(H-np.roll(H,1,0),axis=1).sum(); th=np.radians(np.arange(0,180,2)); w=[np.ptp(H@[np.cos(z),np.sin(z)]) for z in th]; j=int(np.argmax(w)); an=np.degrees(th[j]); an=an-180 if an>90 else an
        O.append((t,m.sum(),H[:,0].min(),H[:,0].max(),H[:,1].min(),H[:,1].max(),per,max(w),min(w),an)); print('  s %4.0f n%3d  r %5.1f..%4.1f (%.1f)  d %5.1f..%4.1f (%.1f) circ %.1f  max %.1f min %.1f ratio %.2f  long axis %4.0f'%(t,m.sum(),O[-1][2],O[-1][3],O[-1][3]-O[-1][2],O[-1][4],O[-1][5],O[-1][5]-O[-1][4],per,max(w),min(w),min(w)/max(w),an))
for p in sys.argv[1:]: sec(p)
