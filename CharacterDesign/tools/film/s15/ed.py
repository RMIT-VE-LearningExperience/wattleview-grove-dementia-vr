p='garments/posedrape.py'; s=open(p).read()
s=s.replace('def big(p,mats=None):','''def taut(V,W,z0,z1,deg=3,amt=.9):
    """a fitted shirt spans the hollow of the waist: the side profile between chest (z1) and belt (z0) becomes one soft line, no roll above the belt.
    V posed cloth, W 0..1 trunk points. The skin below is masked, so the line may cut a soft roll by some millimetres."""
    z=V[:,2]; X=V.copy(); i=np.nonzero((W>.5)&(z>z0-.03)&(z<z1+.03))[0]; Q=V[i]; A=np.c_[Q[:,2]-1.15,np.ones(len(i))]; c=np.linalg.lstsq(A,Q[:,:2],rcond=None)[0]; d=Q[:,:2]-A@c; r=np.linalg.norm(d,axis=1); a=np.arctan2(d[:,1],d[:,0])
    B=np.arange(-180,180,6); fit=[]
    for b in B:
        w=np.exp(-.5*((np.rad2deg(a)-b+180)%360-180)**2/7**2); k=w>.02; ends=1+3*((Q[k,2]<z0+.02)|(Q[k,2]>z1-.02)); fit.append(np.polyfit(Q[k,2]-1.15,r[k],deg,w=np.sqrt(w[k]*ends)))
    fit=np.array(fit); u=(np.rad2deg(a)+180)/6; j=np.floor(u).astype(int); f=u-j; C=fit[j%60]*(1-f)[:,None]+fit[(j+1)%60]*f[:,None]; zz=Q[:,2]-1.15; R=sum(C[:,n]*zz**(deg-n) for n in range(deg+1))
    side=sm(abs(np.cos(a)),.35,.75); w=amt*side*sm(Q[:,2],z0,z0+.03)*(1-sm(Q[:,2],z1-.05,z1)); g=np.clip(R-r,-.012,.02)*w; X[i,:2]+=d/r[:,None]*g[:,None]; print('Q taut mm in %.1f out %.1f'%(g.min()*1e3,g.max()*1e3)); return X
def big(p,mats=None):''',1); open(p,'w').write(s)
p='garments/drape_david.py'; s=open(p).read()
s=s.replace("int(EN('WR',60))); stitch","int(EN('WR',60))); P[ids]=taut(P[ids],1-sm(abs(po.V[ids][:,0]),.17,.19),EN('T0',1.045),EN('T1',1.31),amt=EN('TA',.9)); stitch",1); open(p,'w').write(s)
