"""nape.py IN OUT [hollow=.5] [r0=..]: take the bump out of the back of the neck. The back and side line of the neck becomes a smooth curve from the base of the skull to the body seam. The front of the neck does not move."""
import numpy as np,json,os,sys
C=os.path.expanduser('/path/to/CharacterDesign/Content/Python/claude/cache/verts_%s.json'); N=24049
i,o=sys.argv[1:3]; k={a.split('=')[0]:float(a.split('=')[1]) for a in sys.argv[3:]}; hol=k.get('hollow',.45)
v=np.array(json.load(open(C%i))).reshape(-1,3); e=v[28955:30495].mean(0); h=v[:N]-e; h0=h.copy()
def line(h): 
    b=h[(np.abs(h[:,0])<.7)&(h[:,1]<-4)]; zs=np.arange(b[:,2].min(),0,1.); return [(round(float(q),1),round(float(b[np.abs(b[:,2]-q)<.6,1].min()),2)) for q in zs if (np.abs(b[:,2]-q)<.6).any()]
print('before',line(h)); zb=h[np.abs(h[:,1]+14)<6,2].min()
ztop=k.get('top',-8.2); zb=k.get('low',-18.4)   # heights where the line starts and ends (eye level = 0)
cy=k.get('cy',-10.0); a=np.arctan2(h[:,0],-(h[:,1]-cy)); r=np.hypot(h[:,0],h[:,1]-cy); z=h[:,2]; A=np.linspace(-1.9,1.9,39); nz=40; Z=np.linspace(zb,ztop,nz)
sel=(z<ztop+1.5)&(z>zb-1.0)&(np.abs(a)<2.1)
def field(q): # outer radius on the grid angle x height
    R=np.zeros((len(A),nz))
    for m,aa in enumerate(A):
        for n,zz in enumerate(Z):
            w=np.exp(-((a[sel]-aa)/.09)**2-((z[sel]-zz)/.45)**2); R[m,n]=(w*q[sel]).sum()/max(w.sum(),1e-9)
    return R
R=field(r); t=(Z-Z[0])/(Z[-1]-Z[0]); T=np.zeros_like(R)
for m in range(len(A)):   # straight line between the ends, slope kept soft, a little hollow
    T[m]=R[m,0]*(1-t)+R[m,-1]*t-hol*np.sin(np.pi*t)**2*np.exp(-(A[m]/.9)**2)
D=np.minimum(T-R,0) if k.get('only_in',1) else T-R
wa=np.clip((1.55-np.abs(A))/.8,0,1); wa=wa*wa*(3-2*wa); D*=wa[:,None]
for _ in range(3): D[1:-1]=.5*D[1:-1]+.25*D[2:]+.25*D[:-2]; D[:,0]=D[:,-1]=0; D[:,1:-1]=.5*D[:,1:-1]+.25*D[:,2:]+.25*D[:,:-2]
ai=np.clip((a-A[0])/(A[1]-A[0]),0,len(A)-1.001); zi=np.clip((z-Z[0])/(Z[1]-Z[0]),0,nz-1.001); p,q=ai.astype(int),zi.astype(int); fa,fz=ai-p,zi-q
d=(D[p,q]*(1-fa)*(1-fz)+D[p+1,q]*fa*(1-fz)+D[p,q+1]*(1-fa)*fz+D[p+1,q+1]*fa*fz)*((z<ztop)&(z>zb)&(np.abs(a)<1.9)&(r>3))
h[:,0]+=np.sin(a)*d; h[:,1]-=np.cos(a)*d
print('after',line(h)); m=np.linalg.norm(h-h0,axis=1); print('max move cm',m.max().round(2),'at',h0[m.argmax()].round(1))
v[:N]=h+e; json.dump([round(float(x),5) for x in v.ravel()],open(C%o,'w'))
