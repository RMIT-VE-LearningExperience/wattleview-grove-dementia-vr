"""ringcut.py: cut(U,...) gives trunk cloth the outline of the body plus a set ease. cm, front = -y. Used by rebody.py (env SHAPE=1).
Ease = distance cloth to skin outline (radius, cm) at body heights that are parts of the person: armpit, waist, belt."""
import numpy as np
NT=72; TH=np.linspace(-np.pi,np.pi,NT,endpoint=False)
def hull(P):
    P=sorted(map(tuple,P)); H=[]
    for Q in(P,P[::-1]):
        L=[]
        for p in Q:
            while len(L)>1 and (L[-1][0]-L[-2][0])*(p[1]-L[-2][1])-(L[-1][1]-L[-2][1])*(p[0]-L[-2][0])<=0: L.pop()
            L.append(p)
        H+=L[:-1]
    return np.array(H)
def radii(H,c):
    """distance from c to the closed convex line H in each direction"""
    a=H-c; d=np.roll(a,-1,0)-a; R=np.zeros(NT)
    for k,t in enumerate(TH):
        u=np.array([np.cos(t),np.sin(t)]); den=u[0]*d[:,1]-u[1]*d[:,0]; den=np.where(abs(den)<1e-9,1e-9,den); r=(a[:,0]*d[:,1]-a[:,1]*d[:,0])/den; q=(a[:,0]*u[1]-a[:,1]*u[0])/den; ok=(r>0)&(q>=-1e-6)&(q<=1+1e-6); R[k]=r[ok].max() if ok.any() else np.nan
    return R
def gs(R,sz,st):
    """soften over height (rows) and round the body (columns)"""
    if sz: n=int(3*sz); w=np.exp(-(np.arange(-n,n+1)/sz)**2/2); w/=w.sum(); R=np.apply_along_axis(lambda c:np.convolve(np.pad(c,n,mode='edge'),w,'valid'),0,R)
    if st: n=int(3*st); w=np.exp(-(np.arange(-n,n+1)/st)**2/2); w/=w.sum(); R=np.apply_along_axis(lambda c:np.convolve(np.pad(c,n,mode='wrap'),w,'valid'),1,R)
    return R
def look(R,z0,t,z):
    f=(t+np.pi)/(2*np.pi)*NT; i=np.floor(f).astype(int); a=f-i; y=np.clip(z-z0,0,len(R)-1.001); j=np.floor(y).astype(int); q=y-j; i0=i%NT; i1=(i+1)%NT
    return (R[j,i0]*(1-a)+R[j,i1]*a)*(1-q)+(R[j+1,i0]*(1-a)+R[j+1,i1]*a)*q
def cut(U,g,armw,P1,isarm,NJ,E):
    U=U.copy(); T=P1[~isarm]; T=T[(T[:,2]>NJ['upperarm_l'][2]-25)|(abs(T[:,0])<abs(NJ['thigh_l'][0])+13)]   # no hands
    if g=='Polo' or g=='Shirt':
        zb=NJ['spine_01'][2]+1+E('RISE',0); zw=NJ['spine_03'][2]; za=NJ['upperarm_l'][2]-17   # belt, waist, armpit
        Z=np.arange(int(zb-(8 if not E('RISE',0) else 13)),int(za+10)); C=np.array([[0,(T[abs(T[:,2]-z)<1.5][:,1].max()+T[abs(T[:,2]-z)<1.5][:,1].min())/2] for z in Z]); C[:,1]=np.convolve(np.pad(C[:,1],4,mode='edge'),np.ones(9)/9,'valid')
        lim=NJ['upperarm_l'][0]*np.sign(NJ['upperarm_l'][0])+1.5
        R=np.array([radii(hull(T[(abs(T[:,2]-z)<1.3)&(abs(T[:,0])<lim+3)][:,:2]),c) for z,c in zip(Z,C)]); R=np.where(np.isnan(R),np.nanmedian(R),R)
        # cloth hangs over the hollow of the back and the side: part of the straight line between armpit and belt
        i0=int(zb+3-Z[0]); i1=int(za-Z[0]); t=np.clip((np.arange(len(Z))-i0)/(i1-i0),0,1)[:,None]; line=R[i0]*(1-t)+R[i1]*t; back=np.clip(np.sin(TH),0,1); hang=E('HANG',.3)*(1-back)+E('HANGB',.5)*back; R=R+np.maximum(line-R,0)*hang
        R=gs(R,1.5,1.)+gs(np.interp(Z,[zb-7,zb-4,zb+E('TUCK',2.2),zb+E('ZB',6.5),zw,za],[E('UNDER',.2) if E('RISE',0) else .5,E('UNDER',.5),E('TUCKE',.6),E('EB',1.5),E('EW',1.2),E('EC',1.5)])[:,None],E('ES',.01),0)
        k=np.clip((za+7-U[:,2])/13,0,1); k=k*k*(3-2*k)*np.clip(1-armw*4,0,1); m=(k>0)
    else:
        return hemup(crease(seat(legs(rise(U,T,NJ,E),T,NJ,E),NJ,E),NJ,E),NJ,E)
    if E('RISE',0): zt=zb-E('TAILZ',5); lo=U[:,2].min(); U[:,2]=np.where(U[:,2]<zt,zt-(zt-U[:,2])*E('TAILL',1.8)/max(zt-lo,E('TAILL',1.8)),U[:,2])   # the tail ends just below the belt
    c=np.stack([np.interp(U[:,2],Z,C[:,0]),np.interp(U[:,2],Z,C[:,1])],1); q=U[:,:2]-c; r=np.linalg.norm(q,axis=1); t=np.arctan2(q[:,1],q[:,0])
    # mean cloth radius on the same grid; what is left over = folds, seams, thickness
    S=np.zeros((len(Z),NT)); W=np.zeros_like(S); ii=(np.round((t+np.pi)/(2*np.pi)*NT).astype(int))%NT; jj=np.round(U[:,2]-Z[0]).astype(int); ok=m&(jj>=0)&(jj<len(Z)); np.add.at(S,(jj[ok],ii[ok]),r[ok]); np.add.at(W,(jj[ok],ii[ok]),1.)
    n=gs(S,3.,3.)/np.maximum(gs(W,3.,3.),1e-6); det=np.clip(r-look(n,Z[0],t,U[:,2]),-1.2,1.2)
    r2=look(R,Z[0],t,U[:,2])+det*E('FOLD',.8)*(np.clip((U[:,2]-zb+6)/4,0,1) if E('RISE',0) else 1); d=(r2-r)*k; U[:,:2]+=q/np.maximum(r,1e-6)[:,None]*d[:,None]
    print('Q ringcut',g,'moved in max %.2f out max %.2f'%(-d.min(),d.max())); return side(U,armw,za,E)
def side(U,armw,za,E):
    """SIDE=1: the side seam and the back run in one straight line from the waist to the armhole; without this the cloth stands out below the armpit"""
    a=E('SIDE',0)
    if a<=0: return U
    sw=lambda x,p,q:(lambda t:t*t*(3-2*t))(np.clip((x-p)/(q-p),0,1)); w=sw(U[:,2],za-15,za-8)*(1-sw(U[:,2],za+3,za+10))*sw(abs(U[:,0]),7,12)*np.clip(1-armw/.4,0,1); U=soft(U,w,int(E('SOFTN',200)))
    X=U.copy(); tr=armw<.5; Z=np.arange(int(za-14),int(za+14)); sm=lambda v:np.convolve(np.pad(v,2,mode='edge'),np.ones(5)/5,'valid'); h=np.clip(1-armw/.5,0,1)
    for ax,sg,lo,hi,base in((0,1,za-10,za+6,11.),(0,-1,za-10,za+6,11.),(1,1,za-8,za+11,6.)):
        q=U[:,ax]*sg; W=sm(np.array([np.percentile(q[tr&(abs(U[:,2]-z)<1)],99.5) for z in Z])); f=lambda z:np.interp(z,Z,W); t=np.clip((Z-lo)/(hi-lo),0,1); cap=np.where((Z>lo)&(Z<hi),np.minimum(W,f(lo)*(1-t)+f(hi)*t),W); k=np.interp(U[:,2],Z,(cap-base)/(W-base)); m=(q>base)&(U[:,2]>lo)&(U[:,2]<hi); d=(q-base)*(k-1)*a*(h if ax==0 else 1); X[m,ax]+=(d*sg)[m]; print('Q side axis',ax,sg,'in max %.2f'%-d[m].min())
    return X
SMOOTH=None; MAIN=None; EDGE=None   # set by rebody.py: smooth(X,n) over the edges of the cloth, and the points of the largest piece
def soft(U,w,n):
    """take the folds of the old drape away where w is 1 (0 = unchanged); seams and small pieces follow the main cloth beside them"""
    from mathutils.kdtree import KDTree
    D=(SMOOTH(U,n)-U)*w[:,None]; X=U.copy(); X[MAIN]+=D[MAIN]; M=np.nonzero(MAIN&(w>0))[0]; K=KDTree(len(M)); [K.insert(U[i],int(i)) for i in M]; K.balance()
    for i in np.nonzero(~MAIN&(w>0))[0]: L=K.find_n(U[i],8); a=np.exp(-(np.array([x[2] for x in L])/(L[0][2]+.3))**2); X[i]+=a@D[[x[1] for x in L]]/a.sum()
    print('Q soft moved max %.2f'%np.linalg.norm(X-U,axis=1).max(),'points',int((w>.5).sum())); return X
def hemup(U,NJ,E):
    """HEMF / HEMB = height of the hem at the front (on the laces) and at the back: shorter trouser legs that only touch the shoes. Each line of the cloth below the knee gets shorter in the same proportion"""
    hf,hb=E('HEMF',0),E('HEMB',5.4)
    if hf<=0: return U
    zk=NJ['calf_l'][2]; X=U.copy()
    for s in(1,-1):
        m=(U[:,0]*s>0)&(U[:,2]<zk); b=m&(U[:,2]<16); c=(U[b][:,:2].max(0)+U[b][:,:2].min(0))/2; t=np.arctan2(U[:,1]-c[1],U[:,0]-c[0]); e=np.nonzero(b&MAIN&EDGE)[0]; e=e[np.argsort(t[e])]; h=U[e,2]; hz=np.interp(t,t[e],h,period=2*np.pi)
        y0,y1=U[b][:,1].min(),U[b][:,1].max(); g=hb+(hf-hb)*np.clip((y1-U[:,1])/(y1-y0),0,1)**1.3; f=np.clip((U[:,2]-hz)/(zk-hz),0,1); X[m,2]=(g+(zk-g)*f)[m]; print('Q hem was %.1f to %.1f'%(h.min(),h.max()),'now %.1f'%X[m,2].min())
    return X
def put(U,m,k,Z,C,R,fold,Zs=3.,Ts=3.):
    c=np.stack([np.interp(U[:,2],Z,C[:,0]),np.interp(U[:,2],Z,C[:,1])],1); q=U[:,:2]-c; r=np.linalg.norm(q,axis=1); t=np.arctan2(q[:,1],q[:,0]); S=np.zeros((len(Z),NT)); W=np.zeros_like(S); ii=(np.round((t+np.pi)/(2*np.pi)*NT).astype(int))%NT; jj=np.round(U[:,2]-Z[0]).astype(int); ok=m&(jj>=0)&(jj<len(Z)); np.add.at(S,(jj[ok],ii[ok]),r[ok]); np.add.at(W,(jj[ok],ii[ok]),1.)
    n=gs(S,Zs,Ts)/np.maximum(gs(W,Zs,Ts),1e-6); det=np.clip(r-look(n,Z[0],t,U[:,2]),-1.2,1.2); d=(look(R,Z[0],t,U[:,2])+det*fold-r)*k*m; X=U.copy(); X[:,:2]+=q/np.maximum(r,1e-6)[:,None]*d[:,None]; return X,d
def ring(T,z,c,h=1.5): return radii(hull(T[abs(T[:,2]-z)<h][:,:2]),c)
def rise(U,T,NJ,E):
    """RISE cm: the waistband and belt go up to the waist of the body (real trousers: 57 to 59 % of the height) and close on it; the cloth between crotch and belt gets longer"""
    a=E('RISE',0)
    if a<=0: return U
    z0=NJ['spine_01'][2]-1.7; lo,hi=z0-15,z0-3.3; c=np.array([0,-1.8]); w=np.clip((U[:,2]-lo)/(hi-lo),0,1); w=w*w*(3-2*w)
    b=U[U[:,2]>z0-2]; q=b[:,:2]-c; t=np.arctan2(q[:,1],q[:,0]); r=np.linalg.norm(q,axis=1); ii=np.round((t+np.pi)/(2*np.pi)*NT).astype(int)%NT; old=np.array([np.percentile(r[ii==k],35) if (ii==k).any() else np.nan for k in range(NT)]); ok=~np.isnan(old); old=np.interp(np.arange(NT),np.arange(NT)[ok],old[ok],period=NT)
    new=np.max([ring(T,z,c) for z in(z0+a-2,z0+a,z0+a+2)],axis=0)+E('BELT',1.15); d=gs((new-old)[None],0,2.)[0]; q=U[:,:2]-c; t=np.arctan2(q[:,1],q[:,0]); r=np.linalg.norm(q,axis=1); dr=np.interp(t,TH,d,period=2*np.pi)*w; X=U.copy(); X[:,:2]+=q/np.maximum(r,1e-6)[:,None]*dr[:,None]; X[:,2]+=a*w
    print('Q rise belt middle z %.1f'%(z0+a),'belt in max %.2f out max %.2f'%(-d.min(),d.max())); return crotch(X,z0+a-3.5,NJ,E)
def crotch(U,zt,NJ,E):
    """CROTCH cm: lift the crotch of the cloth (real trousers: 45 to 47 % of the height); 0 at the belt (zt) and 0 a little above the knee"""
    a=E('CROTCH',0)
    if a<=0: return U
    zc=NJ['thigh_l'][2]-18.5; z1=NJ['calf_l'][2]+8; z=U[:,2]; sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1)); w=np.where(z>zc,1-sm((z-zc)/(zt-zc)),sm((z-z1)/(zc-z1))); X=U.copy(); X[:,2]+=a*w; print('Q crotch lift %.1f at z %.1f belt %.1f knee %.1f'%(a,zc,zt,z1)); return X
def seat(U,NJ,E):
    """seat as in reference photographs: a soft dip along the centre seam, and the cloth falls from the fullest point of the seat to the back of the thigh"""
    v=E('SEAT',0)
    if v<=0: return U
    zs=NJ['thigh_l'][2]-3; X=U.copy(); bk=U[:,1]>0; zz=np.arange(zs-45,zs+1,1.5); ax=abs(U[:,0])
    for s in(1,-1):
        m=bk&(U[:,0]*s>0); cols=np.arange(0,20,2.); Y=np.array([[(lambda q:q.max() if len(q) else np.nan)(U[m&(abs(ax-x)<1.4)&(abs(U[:,2]-z)<1.5)][:,1]) for x in cols] for z in zz])
        top=Y[-1]; bot=Y[0]; f=((zz-zz[0])/(zz[-1]-zz[0]))[:,None]; add=np.nan_to_num(np.clip(bot*(1-f)+top*f-Y,0,3.))*E('FALL',.6); add=gs2(add); xi=np.clip(ax/2.,0,len(cols)-1.001); zi=np.clip((U[:,2]-zz[0])/1.5,0,len(zz)-1.001); i=xi.astype(int); j=zi.astype(int); a=xi-i; b=zi-j
        D=(add[j,i]*(1-a)+add[j,i+1]*a)*(1-b)+(add[j+1,i]*(1-a)+add[j+1,i+1]*a)*b; k=np.clip(U[:,1]/3,0,1)*np.clip((ax-.6)/3,0,1)*(U[:,2]>zz[0])*(U[:,2]<zz[-1]); X[m,1]+=(D*k)[m]
    dip=np.exp(-(U[:,0]/E('SEATW',2.6))**2)*np.exp(-((U[:,2]-(zs-1.5))/6.5)**2)-.25*np.exp(-((ax-6.5)/3.)**2)*np.exp(-((U[:,2]-(zs+.5))/6.)**2); X[:,1]-=v*dip*np.clip((U[:,1]-3)/4,0,1); d=X[:,1]-U[:,1]; print('Q seat in %.2f out %.2f'%(-d.min(),d.max())); return X
def gs2(A):
    for _ in range(4):
        P=np.pad(A,1,mode='edge'); A=(4*A+P[2:,1:-1]+P[:-2,1:-1]+P[1:-1,2:]+P[1:-1,:-2])/8
    return A
def legs(U,T,NJ,E):
    """straight tailored trouser leg: every line falls straight from the thigh to the hem, never nearer to the skin than MINL; hip and seat get a smooth convex outline"""
    zc=NJ['thigh_l'][2]-15+E('CROTCH',0); ht=NJ['spine_01'][2]+E('RISE',0); fold=E('FOLDL',.7)
    Z=np.arange(int(zc-1),int(ht+2)); mid=lambda q:[0,(q[:,1].max()+q[:,1].min())/2]; sl=[T[abs(T[:,2]-z)<1.3][:,:2] for z in Z]; C=np.array([mid(q) for q in sl]); C[:,1]=np.convolve(np.pad(C[:,1],4,mode='edge'),np.ones(9)/9,'valid')
    R=np.array([radii(hull(q),c) for q,c in zip(sl,C)]); R=gs(np.where(np.isnan(R),np.nanmedian(R),R),2.5,1.5)+E('EH',.9); k=np.clip((U[:,2]-zc-1)/7,0,1)*np.clip((ht-4-U[:,2])/5,0,1); k=k*k*(3-2*k); U,d=put(U,U[:,2]>zc-1,k,Z,C,R,fold,2.,2.); print('Q ringcut hip in %.2f out %.2f'%(-d.min(),d.max()))
    z1=zc-7; z0=3.; Z=np.arange(int(z0-2),int(zc+4))
    if E('HEMF',0)>0: w=1-np.clip((U[:,2]-24)/12,0,1); U=soft(U,w*w*(3-2*w),int(E('SOFTN',200)))
    for s in(1,-1):
        L=T[(T[:,0]*s>0)]; q=lambda z:L[abs(L[:,2]-z)<1.3][:,:2]; m=(U[:,0]*s>0)&(U[:,2]<zc+3); hem=U[m&(U[:,2]<12)&(U[:,2]>5)]; top=q(z1); ct=(top.max(0)+top.min(0))/2; ch=(hem[:,:2].max(0)+hem[:,:2].min(0))/2 if E('HEMF',0)<=0 else np.array([s*E('HCX',13.8),E('HCY',-.3)])
        a=np.clip((Z-z0)/(z1-z0),0,1.08)[:,None]; C=ch+(ct-ch)*a; Rt=radii(hull(top),ct)+E('ET',1.3); hx,hy=E('HX',6.1),E('HY',7.4); Rh=1/np.sqrt((np.cos(TH)/hx)**2+(np.sin(TH)/hy)**2); w=a**E('TAPER',1.15); R=Rh+(Rt-Rh)*w
        K=np.array([radii(hull(q(z)),c) if z>9 else np.zeros(NT) for z,c in zip(Z,C)]); K=gs(np.nan_to_num(K),1.5,1.); R=np.maximum(R,K+E('MINL',.8)); R=gs(plumb(R,Z,z0+3,z1) if E('PLUMB',0)>0 else R,4.,1.)
        k=np.clip((zc-1-U[:,2])/10,0,1); k=k*k*(3-2*k); X,d=put(U,m,k,Z,C,R,fold if E('HEMF',0)<=0 else fold*np.clip((U[:,2]-20)/15,0,1)); x=X[:,0]*s; X[:,0]=np.where(m&(U[:,2]<zc-1),np.maximum(x,.35)*s,X[:,0]); U=X; print('Q ringcut leg in %.2f out %.2f'%(-d.min(),d.max()))
    return U
def plumb(R,Z,lo,hi):
    """PLUMB=1: cloth hangs in a straight line from the thigh over the calf to the hem and does not go in at the knee (upper convex line over the height, in each direction)"""
    m=np.nonzero((Z>=lo)&(Z<=hi))[0]; X=R.copy()
    for k in range(R.shape[1]):
        H=[]
        for i in m:
            while len(H)>1 and (R[H[-1],k]-R[H[-2],k])*(Z[i]-Z[H[-2]])<=(R[i,k]-R[H[-2],k])*(Z[H[-1]]-Z[H[-2]]): H.pop()
            H.append(i)
        X[m,k]=np.interp(Z[m],Z[H],R[H,k])
    return X
def crease(U,NJ,E):
    """a pressed crease at the front and back middle of each leg, from the hip to the hem"""
    a=E('CREASE',.5)
    if a<=0: return U
    zt=NJ['thigh_l'][2]; X=U.copy()
    for s in(1,-1):
        leg=(U[:,0]*s>0)&(U[:,2]<zt-4); zs=np.arange(2,zt,2.); c=[]
        for z in zs: q=U[leg&(abs(U[:,2]-z)<2.5)]; c.append([(q[:,0].max()+q[:,0].min())/2,(q[:,1].max()+q[:,1].min())/2,np.ptp(q[:,0])/2] if len(q)>9 else [np.nan]*3)
        c=np.array(c); ok=~np.isnan(c[:,0]); c=np.stack([np.interp(zs,zs[ok],c[ok,i]) for i in range(3)],1); w=np.ones(7)/7; c=np.stack([np.convolve(np.pad(c[:,i],3,mode='edge'),w,'valid') for i in range(3)],1)
        cx,cy,hw=(np.interp(U[:,2],zs,c[:,i]) for i in range(3)); u=(U[:,0]-cx)/hw; f=np.clip((zt-6-U[:,2])/22,0,1); y=U[:,1]-cy; rid=np.exp(-(abs(u)/E('CRW',.16)))-.18*np.exp(-((abs(u)-.45)/.2)**2); X[leg,1]+=(np.sign(y)*rid*a*f*np.clip(abs(y)/3,0,1)*np.where(y<0,1,.7))[leg]
    return X

def flat_front(U,NJ,RISE=0,CR=0):
    """trouser front falls flat from the belt to the crotch (the skin below is hidden by the mask)"""
    zt=NJ['spine_01'][2]-5+RISE; zb=NJ['thigh_l'][2]-17+CR; X=U.copy(); f=(U[:,1]<0)&(abs(U[:,0])<11)
    g=lambda z:np.percentile(U[f&(abs(U[:,0])<4)&(abs(U[:,2]-z)<1.2)][:,1],20)
    a=g(zt); lo=[z for z in np.arange(zb,zt,1.) if (f&(abs(U[:,0])<4)&(abs(U[:,2]-z)<1.2)).sum()>4][0]; b=max(g(lo),a+1.); t=np.clip((U[:,2]-lo)/(zt-lo),0,1); line=b+(a-b)*np.sqrt(t)
    w=np.clip((11-abs(U[:,0]))/5,0,1); w=w*w*(3-2*w)*np.clip((zt+1-U[:,2])/3,0,1)*np.clip((U[:,2]-lo+3)/3,0,1); d=np.maximum(line-U[:,1],0)*w*f; X[:,1]+=d; print('Q front flat max %.2f'%d.max(),'z',round(lo,1),round(zt,1)); return X
def wave(p,sharp=1.6):
    """soft round folds with narrow valleys, mean 0, about -1..1"""
    v=(.5+.5*np.cos(p))**sharp; return (v-.42)*1.7
def bumps(U,s,seed,n=60):
    """smooth random field -1..1 of size s cm (sum of plane waves)"""
    q=np.random.RandomState(seed); d=q.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; k=d*(2*np.pi/s)*q.uniform(.6,1.4,n)[:,None]; return np.clip(np.cos(U@k.T+q.uniform(0,6.28,n)).sum(1)/np.sqrt(n/2)*.7,-1,1)
def wrinkle(U,g,armw,NJ,E):
    """WRP / WRT cm: folds of worn cloth. Polo: the cloth sits full above the belt with folds that run up from it, and pulls from the armpit to the waist. Trousers: folds from the crotch to the hip, light folds in the leg and a break above the shoe. Call it after cut()"""
    a=E('WRP',0) if g in('Polo','Shirt') else E('WRT',0)
    if a<=0: return U
    st=lambda x,p,q:(lambda t:t*t*(3-2*t))(np.clip((x-p)/(q-p),0,1)); z=U[:,2]; ax=abs(U[:,0]); sg=np.sign(U[:,0]); cy=np.interp(z,[0,200],[-1.,-1.]); th=np.arctan2(U[:,0],-(U[:,1]-cy)); n1,n2,n3=bumps(U,26,3),bumps(U,17,8),bumps(U,40,5); X=U.copy()
    if g in('Polo','Shirt'):
        zb=NJ['spine_01'][2]+1+E('RISE',0); za=NJ['upperarm_l'][2]-17; body=np.clip(1-armw*3,0,1); L=th*16.
        belt=wave(2*np.pi*(L+.38*(z-zb)*np.sign(th)+3.2*n1)/6.4)*st(z,zb-1,zb+3)*(1-st(z,zb+9+4*n2,zb+24+5*n2))*(.5+.5*n3)*(.6+.4*st(abs(th),.25,.9))
        pull=wave(2*np.pi*((z-za)*.80+L*np.sign(th)*.62+2.6*n1)/8.5)*st(z,zb+8,zb+17)*(1-st(z,za-3,za+9))*np.exp(-((abs(th)-1.05)/.55)**2)*(.6+.4*n2)*.75
        d=a*(belt+pull)*body*(1-.75*(np.exp(-(U[:,0]/4.)**2)*(z>za-4)*(U[:,1]<0)))
        c=np.stack([0*z,cy],1)
    else:
        zc=NJ['thigh_l'][2]-18.5+E('CROTCH',0); zt=NJ['spine_01'][2]+E('RISE',0)-4; zk=NJ['calf_l'][2]; cx=np.where(z<zc,sg*np.interp(z,[5,zc],[E('HCX',13.8),8.5]),sg*np.interp(z,[zc,zt],[8.5,0])); c=np.stack([cx,np.interp(z,[5,zc],[E('HCY',-.3),-1.])],1)
        r=np.hypot(ax-1,z-(zc+1)); an=np.arctan2(z-(zc+1),ax-1); fr=np.clip((-U[:,1]-1)/5,0,1); bk=np.clip((U[:,1]-1)/5,0,1); 
        whisk=wave(2*np.pi*(an+.16*n1)/.52)*st(r,2.5,6)*(1-st(r,11+3*n2,20+3*n2))*st(an,-.75,-.35)*(1-st(an,.95,1.3))*(fr+.6*bk)
        l=np.arctan2(U[:,0]-cx,-(U[:,1]-c[:,1]))*9.; leg=wave(2*np.pi*(l*.55*sg+z*.34+4.*n1)/9.5)*st(z,zk-20,zk-8)*(1-st(z,zc-14,zc-3))*(.45+.55*n2)*.55*(1-.8*np.exp(-(l/1.6)**2))
        knee=wave(2*np.pi*(z+.25*l+1.6*n1)/6.)*np.exp(-((z-zk+3)/8)**2)*bk*.7; brk=wave(2*np.pi*(z+.35*l*sg+1.5*n2)/6.5)*np.exp(-((z-15)/6.5)**2)*st(z,9,12)*(.7*fr+.5)*.9
        d=a*(whisk+leg+knee+brk)*(1-st(z,zt-4,zt))
    q=U[:,:2]-c; q/=np.maximum(np.linalg.norm(q,axis=1),1e-6)[:,None]; X[:,:2]+=q*d[:,None]
    if g not in('Polo','Shirt'): m=z<zc-1; X[m,0]=np.maximum(X[m,0]*sg[m],.35)*sg[m]
    print('Q wrinkle',g,'in %.2f out %.2f'%(-d.min(),d.max())); return X
