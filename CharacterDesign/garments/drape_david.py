"""David: trousers, then polo (tucked), badge follows the polo"""
from posedrape import *
def crotch(V,F):
    zc=.773; d=np.sqrt((V[:,0]/1.1)**2+(V[:,2]-zc-.03)**2); w=1-sm(d,.045,.10); print('Q crotch z %.3f'%zc,(w>.01).sum()); return relax(V,F,w,int(EN('CR',80)))
# FIT (a fit young man, tapered clothes): change of the pattern girth by height (m)
FITP=lambda c: np.where(abs(c[:,0])>.205,EN('SL',-.09),np.interp(c[:,2],[1.02,1.06,1.10,1.15,1.20,1.25,1.30,1.36],[-.02,-.05,-.085,-.105,-.11,-.07,-.03,-.01])*EN('PF',1.35))
FITT=lambda c: np.interp(c[:,2],[.05,.10,.20,.30,.40,.50,.60,.70,.80,.90],[-.15,-.16,-.21,-.23,-.24,-.24,-.19,-.10,-.03,0])*EN('TF',.84)
FOLD=[(1,(-.172,1.318),(-.055,1.262),3.4,8),(1,(-.176,1.288),(-.075,1.196),3.0,8.5),(1,(-.178,1.250),(-.110,1.140),2.0,9),(1,(.172,1.322),(.045,1.285),3.8,8),(1,(.176,1.292),(.070,1.215),3.4,8.5),(1,(.180,1.256),(.095,1.160),2.6,9),
      (1,(-.172,1.112),(-.060,1.066),2.6,8),(1,(.176,1.128),(.050,1.070),3.0,8),(1,(.170,1.092),(.085,1.052),2.2,7.5),(-1,(-.150,1.118),(.060,1.132),2.8,8.5),(-1,(.165,1.155),(-.040,1.160),2.4,9),(-1,(-.165,1.085),(-.020,1.092),2.2,8),(-1,(-.172,1.310),(-.070,1.225),3.0,9),(-1,(.172,1.310),(.065,1.232),3.2,9)]
def armpit(V,X,F):
    """inner end of the short sleeve: no crushed cloth between the arm and the shirt"""
    w=(1-sm(abs(abs(V[:,0])-.192),.012,.030))*sm(V[:,2],1.30,1.325)*(1-sm(V[:,2],1.40,1.43)); Y=relax(X,F,w*EN('AW',.9),int(EN('AN',25))); print('Q armpit %d points, max %.1f mm'%((w>.05).sum(),np.linalg.norm(Y-X,axis=1).max()*1000)); return Y
def beltup(tr,P,V,F,d=.0035):
    """the belt lies on the waistband, no trouser cloth through the leather"""
    m=np.nonzero(big(tr))[0]; z=tr.V[m,2]; w=sm(z,1.044,1.050)*(1-sm(z,1.085,1.091)); P[m]-=vnormals(V,F)*(d*w)[:,None]; print('Q waistband under the belt goes in: %d points'%(w>.5).sum())
def subm(P,p,m): ids=np.nonzero(m)[0]; inv=-np.ones(len(p.V),int); inv[ids]=np.arange(len(ids)); return P[ids],inv[p.F[m[p.F].all(1)]]
def fly(tr,P,V,F,z0=.845):
    """the lower end of the fly front goes under the cloth: no loose flap at the crotch"""
    Q=tr.V; i=np.nonzero(~big(tr)&(abs(Q[:,0])<.05)&(Q[:,2]<z0+.012)&(Q[:,2]>.70)&(Q[:,1]>-.03))[0]; a=nearest(P[i],V,F,rad=.05); N=vnormals(V,F); nn=unit((N[F[a[2].clip(0)]]*a[3][...,None]).sum(1)); w=1-sm(Q[i,2],z0,z0+.012); w=np.where(a[2]>=0,w,0)[:,None]; P[i]=P[i]*(1-w)+w*(a[0]-nn*.005); f=Q[i,2]; g=np.nonzero(f<z0-.006)[0]; h=np.nonzero((f>=z0-.006)&(f<z0))[0]; P[i[g]]=P[i[h[cKDTree(Q[i[h]]).query(Q[i[g]])[1]]]]; print('Q fly',len(i),len(g),len(h))
def flat(tr,P,V,F):
    """fly front lies flat on the trousers (about 1 mm), as pressed cloth"""
    Q=tr.V; i=np.nonzero(~big(tr)&(Q[:,0]>-.03)&(Q[:,0]<.045)&(Q[:,1]>-.03)&(Q[:,2]>.83)&(Q[:,2]<1.045)&np.isin(tr.isl,[k for k in np.unique(tr.isl) if Q[tr.isl==k,2].min()<1.0 and abs(Q[tr.isl==k,0].mean())<.03]))[0]
    S=np.nonzero(big(tr))[0]; r=nearest(Q[i],Q[S],F,rad=.03); a=nearest(P[i],V,F,rad=.04); N=vnormals(V,F); ok=(r[2]>=0)&(a[2]>=0); nn=unit((N[F[a[2].clip(0)]]*a[3][...,None]).sum(1)); h=np.clip(r[4]*.4,-.0008,.0012); w=np.where(ok,sm(Q[i,2],.845,.865),0)[:,None]; O=P[i]*(1-w)+w*(a[0]+nn*h[:,None]); print('Q flat fly %d points, max %.1f mm'%(len(i),np.linalg.norm(O-P[i],axis=1).max()*1000)); P[i]=O
def go(T,sk,ref,R):
    b=T['Body']; zb=ref['spine_01'][2]+.062; tr=T['David_Trousers']; po=T['David_Polo']; leg=cut(b,lambda c:c[:,2]>.07); shoes=hulls(T['David_Shoes'],sk,('M_shoe',),.2)
    mark(po,'M_polo_mark',EN('MX',-.015),EN('MZ',-.035)); m=big(tr); P,M=drape(tr,sk,collider([(leg,)]+[(q,) for q in shoes],sk),m,lambda V:sm(V[:,2],zb-.075,zb-.035),dict(rho=.27,kw=2200,kf=1800,ks=60,B=EN('TB',6e-5),press=.25,long=EN('TL',0),wide=FITT),thick=.004,mu=.2,rself=.004,pre=crotch); fly(tr,P,*subm(P,tr,m)); flat(tr,P,*subm(P,tr,m)); beltup(tr,P,*subm(P,tr,m),EN('BU',.004)); R['David_Trousers']=P
    m=big(po); zn=ref['upperarm_l'][2]+.015
    P,M=drape(po,sk,collider([(soften(b,sk),)],sk),m,lambda V:np.maximum(sm(-V[:,2],-(zb+.012),-(zb-.012)),sm(V[:,2]-.25*abs(V[:,0]),zn-.03,zn+.02)),dict(rho=.20,kw=900,kf=600,ks=25,B=EN('PB',1e-4),press=.25,long=lambda c:EN('PL',-.095)*sm(-c[:,2],-1.36,-1.26),wide=FITP),thick=EN('PT',.004),mu=EN('PM',.15),rself=EN('PS',.004),smooth=int(EN('PN',3))); sleeve(po,P,b,sk,.003,.165,.19,1.285); ids=np.nonzero(m)[0]; inv=-np.ones(len(po.V),int); inv[ids]=np.arange(len(ids)); F=inv[po.F[m[po.F].all(1)]]; TR=1-sm(abs(po.V[ids][:,0]),.17,.19)*sm(po.V[ids][:,2],1.285,1.305); P[ids]=armpit(po.V[ids],P[ids],F) if EN('AW',0) else P[ids]; wz=sm(P[ids][:,2],1.05,1.10)*(1-sm(P[ids][:,2],1.20,1.27))*TR; P[ids]=relax(P[ids],F,wz,int(EN('WR',60))); P[ids]=taut(P[ids],TR,EN('T0',1.045),EN('T1',1.31),amt=EN('TA',.95)); P[ids]=folds(po.V[ids],P[ids],F,FOLD,EN('FK',1.)); stitch(po,P,'M_polo_mark',V=P[ids],F=F); R['David_Polo']=P
    ids=np.nonzero(m)[0]; inv=-np.ones(len(po.V),int); inv[ids]=np.arange(len(ids)); F=inv[po.F[m[po.F].all(1)]]; R['David_Badge']=attach(T['David_Badge'],sk,M,po.V[ids],F,P[ids],lambda V:sm(-V[:,2],-(zn+.06),-(zn-.0)))
    q=T['David_Badge']; P=R['David_Badge']; zc=q.V[q.F[np.isin(q.Fm,[i for i,m in enumerate(q.mat) if 'card' in m])]].reshape(-1,3)[:,2].max()+.012; k=q.V[:,2]<zc; P[k]=rigid(q.V[k],P[k])   # the card stays flat
    return M
