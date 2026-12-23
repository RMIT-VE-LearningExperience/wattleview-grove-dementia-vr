import numpy as np,sys; from scipy.spatial import cKDTree; from scipy.optimize import differential_evolution
g=np.load('/path/to/CharacterDesign/Saved/star16/g.npz'); u=lambda v:v/(np.linalg.norm(v)+1e-9)
def cloud(V,F):
    V=V*100; a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; n=np.cross(b-a,c-a); l=np.linalg.norm(n,axis=1)+1e-9; p=np.vstack([(a+b+c)/3,(2*a+b)/3,(2*b+c)/3]); n=np.tile(n/l[:,None],(3,1)); return cKDTree(p),n,p
ET=cloud(g['Enzo_Q_V'],g['Enzo_Q_F']); MT=cloud(g['Maria40_P_V'],g['Maria40_P_F']); DT=cloud(g['dress_V'],g['dress_top']); DS=cloud(g['dress_V'],g['dress_skirt'])
def orient_(C):  # outward normals
    t,n,p=C; c=np.array([p[:,0].mean(),p[:,1].mean()]); s=np.sign(((p[:,:2]-c)*n[:,:2]).sum()); return t,n*s,p
ET,MT,DT,DS=map(orient_,(ET,MT,DT,DS))
def sd(C,q):
    d,i=C[0].query(q,k=6); v=q[:,None]-C[2][i]; s=(v*C[1][i]).sum(2); ins=(s<0).sum(1)>=4; return np.where(ins,-d[:,0],d[:,0])
P0=np.array([-22.,-5.5]); SE=np.array([-2.1,-15.5,137.4]); SMr=np.array([-32.7,-8.1,137.3]); SMl=np.array([-7.6,-17.9,132.0])
LE=(np.linalg.norm(np.array([-1.1,-7.3,110.8])-SE),0); LE=(LE[0],np.linalg.norm(np.array([8.4,17.6,108.6])-np.array([-1.1,-7.3,110.8])))
LM=(np.linalg.norm(np.array([-28.4,6.1,116.2])-SMr),0); LM=(LM[0],np.linalg.norm(np.array([-3.4,13.5,113.5])-np.array([-28.4,6.1,116.2])))
def ik(S,W,L,sw):
    d=W-S; D=np.linalg.norm(d); a,b=L; r=max(D-(a+b)*.99,0); D=min(D,(a+b)*.99); d=u(d); x=(a*a-b*b+D*D)/(2*D); y=np.sqrt(max(a*a-x*x,0)); e1=u(np.array([0,-1.,0])-d*d.dot([0,-1.,0])); e2=np.cross(d,e1); return S+d*x+(e1*np.cos(sw)+e2*np.sin(sw))*y,S+d*D,r
def cap(a,b,ra,rb,t0=0,n=9): t=np.linspace(t0,1,n)[:,None]; return a+(b-a)*t,(ra+(rb-ra)*t[:,0])
def segseg(p,ra,q,rb): return (np.linalg.norm(p[:,None]-q[None],axis=2)-ra[:,None]-rb[None])
def build(x):
    pm=np.array([x[0],x[1],0]); sh=np.array([x[0]-P0[0],x[1]-P0[1],0.]); Ee,We,r1=ik(SE,x[2:5],LE,x[5]); Me,Wm,r2=ik(SMr+sh,x[6:9],LM,x[9]); az,el=x[10],x[11]; fd=np.array([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)])
    return sh,Ee,We,Me,Wm,fd,r1+r2
def ev(x,full=False):
    sh,Ee,We,Me,Wm,fd,r=build(x); eh=u(We-Ee); c={}
    eu,ru=cap(SE,Ee,7.0,6.6,.35); ef,rf=cap(Ee,We,5.8,3.4); hp,rh=cap(We+eh*2,We+eh*13,3.6,3.2,n=5)
    mu,rm=cap(SMr+sh,Me,5.0,5.0,.30); mf,rn=cap(Me,Wm,4.6,2.7); mh,rk=cap(Wm+fd*2,Wm+fd*13,2.3,1.6,n=5)
    m=lambda C,q,r,o=None:float((sd(C,q-(0 if o is None else o))-r).min())
    c['his arm/his trunk']=min(m(ET,eu,ru-1.8),m(ET,ef,rf+.9),m(ET,hp,rh+.5)); c['his arm/her']=min(m(C,q,r_,sh) for C in(DT,MT) for q,r_ in((eu,ru-.6),(ef,rf)))
    c['his fore/skirt']=min(m(DS,ef,rf,sh),m(DS,hp,rh,sh)); c['her arm/her']=min(m(C,q,r_,sh) for C in(DT,) for q,r_ in((mu[2:],rm[2:]),(mf,rn),(mh,rk))); c['her fore/skirt']=m(DS,mf,rn,sh); c['her hand/his trunk']=min(m(ET,mh,rk+1.),m(ET,mf,rn+1.)); 
    ea=np.vstack([eu,ef,hp]); er=np.r_[ru,rf,rh]; c['her fore/his arm']=float(segseg(mf,rn,ea,er).min()); con=segseg(mh,rk,np.vstack([ef,hp]),np.r_[rf,rh]).min(1); c['hand contact']=float(abs(con[1:4]).max()) ; c['bend']=float(np.degrees(np.arccos(np.clip(fd@u(Wm-Me),-1,1)))); c['reach']=r
    if full: return c,dict(PM=(x[0],x[1]),Ee=Ee.round(1),We=We.round(1),Me=Me.round(1),Wm=Wm.round(1),fd=fd.round(2))
    pen=lambda v,t=0.:max(t-v,0)**2
    J=6*pen(c['his arm/his trunk'],-.2)+8*pen(c['his arm/her'],-.2)+5*pen(c['his fore/skirt'],-.5)+8*pen(c['her arm/her'],.1)+5*pen(c['her fore/skirt'],-.3)+8*pen(c['her hand/his trunk'],.2)+8*pen(c['her fore/his arm'],-.2)+5*pen(con.min(),-.3)+1.2*max(c['hand contact']-.6,0)**2+.02*max(c['bend']-25,0)**2+30*r
    J+=.10*(x[0]+22)**2+.02*(x[1]+6)**2+.02*max(9-We[1],0)**2+.03*max(104-We[2],0)**2; return J
if __name__=='__main__':
    B=[(-34,-20),(-16,2),(-8,10),(0,24),(98,122),(-1.8,1.8),(-24,2),(2,28),(100,124),(-1.9,1.9),(-1.2,1.6),(-.9,.6)]; s=int(sys.argv[1]); R=differential_evolution(ev,B,seed=s,popsize=14,maxiter=260,tol=1e-6,polish=False); c,p=ev(R.x,True); print('J %.2f'%R.fun,{k:round(v,1) for k,v in c.items()},{k:(np.array(v).round(1).tolist()) for k,v in p.items()},'x',R.x.round(3).tolist())
