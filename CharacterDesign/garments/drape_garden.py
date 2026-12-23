"""gardener: trousers, shirt (tucked), then the apron on top of both; straps lie on the shirt"""
from posedrape import *
def go(T,sk,ref,R):
    b=T['Body']; zb=ref['spine_01'][2]; tr=T['Enzo_Trousers']; st=T['Enzo_Shirt']; ap=T['Enzo_Apron']; leg=cut(b,lambda c:c[:,2]>.07); shoes=hulls(T['Enzo_Shoes'],sk,('M_leather','M_lace'),.2); sock=cut(T['Enzo_Shoes'],lambda c:np.ones(len(c),bool)); sock.F=T['Enzo_Shoes'].F[np.isin(T['Enzo_Shoes'].Fm,[k for k,q in enumerate(T['Enzo_Shoes'].mat) if 'sock' in q])]; shoes=shoes+[sock]; top=tr.V[big(tr),2].max()
    def crotch(V,F): zc=np.sort(V[(abs(V[:,0])<.004)][:,2])[2]; d=np.sqrt((V[:,0]/1.1)**2+(V[:,2]-zc-.02)**2); print('Q crotch z %.3f'%zc); return relax(V,F,1-sm(d,.045,.10),60)
    m=big(tr); P,M=drape(tr,sk,collider([(leg,)]+[(q,) for q in shoes],sk),m,lambda V:sm(V[:,2],top-.06,top-.025),dict(rho=.30,kw=2200,kf=1800,ks=60,B=EN('TB',7e-5),press=.25,wide=EN('TW',0)),thick=.004,mu=.2,rself=.004,pre=crotch); R['Enzo_Trousers']=P; trd=tr.unpose(M,P)
    m=big(st); zn=ref['upperarm_l'][2]+.015; soft=soften(b,sk); J=sk.mats(1.); jp=lambda n:np.asarray(J[sk.ix[n]][:,:3]@ref[n]+J[sk.ix[n]][:,3]); spots=[(jp('upperarm_'+k)+np.array([0,0,dz]),r) for k in 'lr' for dz,r in((.03,.12),(-.09,.09))]
    P,M=drape(st,sk,collider([(soft,)],sk),m,lambda V:np.maximum(sm(-V[:,2],-1.002,-.978),sm(V[:,2]-.25*abs(V[:,0]),zn-.02,zn+.02)),dict(rho=.16,kw=1200,kf=900,ks=35,B=EN('PB',3e-4),press=.25,long=EN('PL',-.03),wide=EN('PW',-.03)),thick=EN('PT',.004),mu=EN('PM',.12),rself=EN('PS',.004),smooth=int(EN('PN',4)),post=lambda X,F:ease_out(X,F,spots,int(EN('EO',30)),EN('EP',.003))); sleeve(st,P,b,sk); R['Enzo_Shirt']=P; std=st.unpose(M,P); S=T['Enzo_Shirt']; ms=m
    m=big(ap); s2=cut(st,lambda c:np.ones(len(c),bool)); s2.F=st.F[ms[st.F].all(1)]; t2=cut(tr,lambda c:np.ones(len(c),bool)); t2.F=tr.F[big(tr)[tr.F].all(1)]; sx=.095; zt=ap.V[m,2].max()
    pin=lambda V:np.maximum(np.exp(-((V[:,2]-.968)/.012)**2)*.97,sm(V[:,2],zt-.03,zt-.012)*(1-sm(abs(abs(V[:,0])-sx),.03,.05))*.97)
    P,M=drape(ap,sk,collider([(t2,trd),(s2,std)],sk),m,pin,dict(rho=.42,kw=2600,kf=2200,ks=90,B=EN('AB',1.6e-4),press=.25),thick=.005,mu=.3,rself=.005)
    i=np.nonzero(~m&(ap.V[:,2]>zt-.02))[0]; w=sm(ap.V[i,2],zt,zt+.05)[:,None]; P[i]=P[i]*(1-w)+w*carry(ap.V[i],st.V[ms],R['Enzo_Shirt'][ms])
    SV,SF=R['Enzo_Shirt'],s2.F
    for n_ in range(2): P[i]=above(P[i],SV,SF,.0025)
    st_=np.unique(ap.F[np.isin(ap.Fm,[k for k,q in enumerate(ap.mat) if 'strap' in q or 'stitch' in q])]); st_=st_[(ap.V[st_,2]>.93)&(ap.V[st_,2]<1.0)&~m[st_]]; P[st_]=above(P[st_],SV,SF,.003)
    R['Enzo_Apron']=P
    return M
