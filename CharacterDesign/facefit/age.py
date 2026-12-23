"""age.py IN OUT fold sigma low : real age for Maria.
fold: amount of the fold detail of MariaElder_R3F (sigma in cm sets how broad a form counts as detail). low: jowls, temples, lids, lips, ears, nose tip."""
import numpy as np,json,os,sys
from scipy.spatial import cKDTree
C=os.path.expanduser('/path/to/CharacterDesign/Content/Python/claude/cache/verts_%s.json')
L=lambda n:np.array(json.load(open(C%n))).reshape(-1,3); N=24049
i,o,fold,sig,low=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:6])
v=L(i); e=v[28955:30495].mean(0); h=v[:N]-e; r=L('MariaElder_R3F'); r=r[:N]-r[28955:30495].mean(0); h0=h.copy()
D=r-h; t=cKDTree(h); d,k=t.query(h,k=500,distance_upper_bound=2.2*sig,workers=4); ok=np.isfinite(d); k=np.where(ok,k,0)
w=np.where(ok,np.exp(-(np.where(ok,d,0)/sig)**2/2),0); S=(w[...,None]*D[k]).sum(1)/w.sum(1)[:,None]; H=D-S
x,y,z=h.T; g=lambda a,m,s:np.exp(-((a-m)/s)**2/2); st=lambda a,lo,hi:np.clip((a-lo)/(hi-lo),0,1)
m=st(y,-3.5,-1.5)*st(z,-15,-12)                        # face and upper neck only
m*=1-.85*g(x,0,1.3)*g(z,-3.2,1.9)*st(y,1.0,2.0)       # keep the Italian nose
m*=1-.5*g(x,0,2.2)*g(z,-6.9,.6)                       # lips mostly from the portrait
h=h+fold*m[:,None]*H
ax=np.abs(x); sx=np.sign(x); f=st(y,-3,0)
jow=g(ax,4.3,1.3)*g(z,-8.6,1.4)*f; h[:,2]-=.38*low*jow; h[:,0]+=sx*.16*low*jow; h[:,1]+=.12*low*jow     # jowl
mar=g(ax,3.0,.55)*g(z,-8.4,1.1)*f; h[:,1]-=.16*low*mar                                               # line from mouth to jowl
chk=g(ax,4.9,1.3)*g(z,-5.2,1.5)*f; h[:,0]-=sx*.22*low*chk; h[:,1]-=.12*low*chk                       # hollow cheek
tmp=g(ax,6.0,1.1)*g(z,1.7,1.5)*f; h[:,0]-=sx*.28*low*tmp                                             # hollow temple
hood=g(ax,3.7,1.1)*g(z,1.15,.5)*st(y,-1,1); h[:,2]-=.20*low*hood; h[:,1]+=.05*low*hood               # heavy outer lid fold
lip=g(x,0,2.0)*st(y,.5,1.8); zl=-6.9; h[:,2]+=-.22*low*lip*(z-zl)*g(z,zl,.75); h[:,1]-=.12*low*lip*g(z,zl,.6) # thinner lips
tip=g(x,0,.8)*st(y,2.4,3.4)*g(z,-4.3,.9); h[:,2]-=.10*low*tip                                        # nose tip drops
ear=st(ax,6.6,7.4)*st(-y,1.5,3.5)*st(-z,1.0,5.5); h[:,2]-=.45*low*ear                                 # longer ear lobe
top=st(ax,7.2,8.6)*st(-y,6.5,8.0)*st(z,-3.5,-1.0); h[:,0]-=sx*.75*top                             # ear lies flat under the hair
q=np.linalg.norm(h-h0,axis=1); print(o,'moved mean %.3f max %.2f cm; fold part max %.2f'%(q[m>.5].mean(),q.max(),np.linalg.norm(fold*m[:,None]*H,axis=1).max()), 'face box',h0[y>2].min(0).round(1),h0[y>2].max(0).round(1))
v[:N]=h+e; json.dump([round(float(a),5) for a in v.ravel()],open(C%o,'w'))
