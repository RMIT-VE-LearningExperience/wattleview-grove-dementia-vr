import sys; X=sys.argv[1]; sys.argv=['x','Saved/star17/pose_%s.json'%X,'Saved/star17/fit_%s.json'%X]
exec(open('motion/contacts.py').read().split("if __name__")[0])
def dep(V,ob,rad=.12):
    W,F=ob; bd=(lambda u,c:np.unique(u[c==1]))(*np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0,return_counts=True)); pt,nn,t,bc,sd=nearest(V,W,F,rad=rad); ok=(t>=0)&~np.isin(F[t.clip(0)],bd).any(1); return np.where(ok,sd,.12)
sl,m=PT['his_sleeve_R']; S_=sl[m]
for dx in(0,-.01,-.02,-.03):
    for dy in(0,.02,-.02): d=dep(S_-[dx,dy,0],OB['her_bodice']); print('Maria shift',dx,dy,'sleeve depth mm',round(-d.min()*1e3,1),(d<-.0015).sum(),end=' | ')
    print()
for dx in(0,-.01,-.02): d=dep(S_+[dx,0,0],OB['his_shirt_trunk']); print('sleeve shift',dx,'in shirt',round(-d.min()*1e3,1),(d<-.0015).sum())
# her right arm: swivel of the elbow
J=dict(S=np.array([-35.7,-10.6,137.3])/100,E=np.array([-29.9,7.0,119.3])/100,W=np.array([-7.9,11.9,113.7])/100)
a,b=np.linalg.norm(J['E']-J['S']),np.linalg.norm(J['W']-J['E'])
V,m=PT['her_arm_R']; AV=V[m]
u=lambda v:v/np.linalg.norm(v)
def E_(S,W,hint): d=W-S; D=min(np.linalg.norm(d),(a+b)*.995); d=u(d); x=(a*a-b*b+D*D)/(2*D); y=np.sqrt(max(a*a-x*x,0)); return S+d*x+u(hint-d*(hint@d))*y
def move(E2,W2):
    """arm points by segment"""
    S=J['S']; o=[]; 
    def fr(p,q,r): z=u(q-p); n=u(np.cross(q-p,r-p)); return np.stack([z,n,np.cross(z,n)],1)
    A1,B1=fr(S,J['E'],J['W']),fr(S,E2,W2); up=(AV-S)@A1@B1.T+S
    A2,B2=fr(J['E'],J['W'],S),fr(E2,W2,S); fo=(AV-J['E'])@A2@B2.T+E2
    t=((AV-S)@u(J['E']-S))/a; q=np.linalg.norm(AV-J['E'],axis=1); k=np.clip(((AV-J['E'])@(u(J['W']-J['E'])-u(S-J['E'])))/.08+.5,0,1)[:,None]; return up*(1-k)+fo*k
for ang in range(0,360,30):
    d=u(J['W']-J['S']); e1=u(np.array([-1.,0,0])-d*(-d[0])); e2=np.cross(d,e1); h=e1*np.cos(np.radians(ang))+e2*np.sin(np.radians(ang)); r=[]
    for dw in((0,0,0),(0,.02,0),(0,.03,-.02)):
        W2=J['W']+np.array(dw); E2=E_(J['S'],W2,h); q=move(E2,W2); r.append(tuple(round(-min(0,dep(q,OB[o]).min())*1e3) for o in('her_bodice','her_skirt','her_trunk')))
    print(ang,'hint',h.round(2),'elbow',(E2*100).round(1),r)
