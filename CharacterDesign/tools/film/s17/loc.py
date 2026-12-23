import sys; sys.path[:0]=['garments','motion']
import numpy as np, posedrape as pd; from tailor import nearest; from truth import T
D=np.load('Saved/star15/drape/david.npz',allow_pickle=True); O=np.load('/tmp/s17/v_1.npz',allow_pickle=True); sk=pd.Skel('david','David_R2_skel',30,quiet=True); p=pd.Part(D,'David_Polo',sk); G=p.V; P=O['David_Polo.0']
u,c=np.unique(p.isl,return_counts=True); body=p.isl==u[c.argmax()]
def cam(cx,cz,w,dx,u_,v_):
    t=np.array([cx,P[:,1].mean()+.1,cz]); f=-np.array([dx,-2,1.0]); f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); up=np.cross(r,f); q=(P-t); a=np.stack([q@r,q@up],1)/w; d=np.linalg.norm(a-np.array([u_-.5,.5-v_]),axis=1); d[~body]=9; j=np.argsort(d)[:12]; j=j[np.argsort(q[j]@f)][:5]; return j
a,F=T('/tmp/s17/trued','Body',30); F=F[:,::-1]
for n,A in(('tip right pic',(0,1.42,.46,0,335/500,272/500)),('valley',(0,1.42,.46,0,350/500,290/500)),('left pic',(-.08,1.44,.34,-.9,60/500,(745-500)/500))):
    j=cam(*A); s=nearest(P[j]*pd.MY,a,F,rad=.05)[4]; print(n,[(G[i].round(3).tolist(),round(1000*x,1)) for i,x in zip(j,s)])
