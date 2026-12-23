MT='M_polo' if polo else 'M_shirt'; ST=MT+'_stitch'; RB='M_polo_rib' if polo else 'M_shirt'; BU=MT+'_button'
src=open(HERE+'/trousers_finish.py').read(); exec(src[src.index('def strip('):src.index("for S_,sg in(('L',1)")]); exec(src[src.index('def finish('):src.index('\nlegs=')])
X=C.X; me=Mesh(); me.add(X,C.F,C.uv[C.F0],MT,'cloth'); V1=b.posed(1.); N1=vnormals(V1,b.F)
def slab(P,U,th,mat,part,closed=False):
    """a sheet with thickness and a round rim; P (a,b,3) middle face"""
    da=(np.roll(P,-1,0)-np.roll(P,1,0)) if closed else np.gradient(P,axis=0); n=unit(np.cross(da,np.gradient(P,axis=1))); a,b_=P.shape[:2]; h=th/2
    rim=lambda j,s:P[:,j]+unit(P[:,j]-P[:,j-s] if s>0 else P[:,j]-P[:,j+1])*h*.8
    A=[P[:,j]+n[:,j]*h for j in range(b_)]; B=[P[:,j]-n[:,j]*h for j in range(b_)]; G=np.stack([rim(0,-1)]+A+[rim(b_-1,1)]+B[::-1]+[rim(0,-1)],1); U=np.asarray(U,float); d0=unit(U[:,1]-U[:,0])[:,None]*h*1.6; d1=unit(U[:,-1]-U[:,-2])[:,None]*h*1.6   # the cloth goes on round the edge: no stretched threads
    f_a,f_b=U[:,:1]-d0,U[:,-1:]+d1; Uc=np.concatenate([f_a,U,f_b,U[:,::-1]+2*d1,U[:,:1]+2*d1-d0],1); me.grid(G,Uc,mat,part,closed=closed)
    if not closed:
        for i,o in((0,-1),(a-1,1)): r=P[i]+unit(P[i]-P[i-o])*h*.8; e=np.stack([P[i]+n[i]*h,r,P[i]-n[i]*h],1); w_=np.array([o*h*1.6,0]); me.grid(e,np.stack([U[i],U[i]+w_,U[i]+2*w_],1),mat,part)
def clear(p,g,skin=.003): # keep a point set g outside of the cloth and s outside of the skin
    sh=p.shape; q=p.reshape(-1,3).copy()
    for V,F,N,d in((V1,b.F,N1,skin),(X,C.F,C.N,g)):
        if d is None: continue
        pt,n,f,_,sd=nearest(q,V,F,N,.03); m_=(f>=0)&(sd<d)&(sd>-.022); q[m_]+=(n*(d-sd)[:,None])[m_]
    return q.reshape(sh)
_st=stitch; stitch=lambda pn,c,off=.0009,w=.0009,mat=ST,step=.018:_st(pn,c,off,w,mat,step)
seamE=lambda pn,c,**k:seam(pn,c,step=.017,**k); xe=np.array([1.,1.])
# ---------------- collar
idl,idr=C.bd['FL','neck'],C.bd['FR','neck']; A=X[C.g[idl]]; Bk=X[C.ids('BK','neck')]; D_=X[C.ids('FR','neck')]
ends=lambda P,q:np.linalg.norm(P-q,axis=1).min(); Bk=Bk if np.linalg.norm(Bk[0]-A[0])<np.linalg.norm(Bk[-1]-A[0]) else Bk[::-1]; path=np.vstack([A[::-1],Bk[1:]]); D_=D_ if np.linalg.norm(D_[0]-path[-1])<np.linalg.norm(D_[-1]-path[-1]) else D_[::-1]; path=np.vstack([path,D_[1:]]) # left front end -> back -> right front end
n=48 if polo else 42; c=resample(path,n); mir=c[::-1]*np.array([-1,1,1]); sm=.5*(c+mir); s_=np.linspace(-1,1,n+1); w=smooth01(abs(s_),.80,1)[:,None]*(.0 if polo else .25); c=sm*(1-w)+c*w
for _ in range(9): c[1:-1]=.5*c[1:-1]+.25*c[2:]+.25*c[:-2]
Lc=plen(c)/2; T_=unit(np.gradient(c,axis=0)); O_=unit((c-np.array([0,.004,0]))*np.array([1,1,0])); O_=unit(O_-T_*(O_*T_).sum(1,keepdims=True)); U_=np.cross(T_,O_); U_*=np.sign(U_[:,2:3]); f_=smooth01(abs(s_),.45,1)[:,None]; zz=np.array([0,0,1.]); Dv=unit(U_*(1-.35*f_)+.35*f_*zz); Dv=unit(Dv-T_*(Dv*T_).sum(1,keepdims=True)*.6); Dv=unit(Dv+O_*(.10 if polo else .06)*(f_)-O_*.10*(1-f_))
hs=np.interp(abs(s_),[0,.6,.9,1],[.028,.025,.014,.008] if polo else [.032,.030,.024,.020]); hf_=np.interp(abs(s_),[0,.35,.75,1],[.043,.044,.054,.066] if polo else [.046,.047,.057,.068])
ph_=abs(np.arctan2(c[:,0],-(c[:,1]-.02))); r0_=np.hypot(c[:,0],c[:,1]-.02); ur=(c-np.array([0,.02,0]))*np.array([1,1,0])/r0_[:,None]
rt_=np.array([skinr(c[i,2]+hs[i]*.95,ph_[i]) for i in range(n+1)])+OV('AIR',.0065)+OV('OPN',.004)*smooth01(abs(s_),.6,1)
for _ in range(12): rt_[1:-1]=.5*rt_[1:-1]+.25*rt_[2:]+.25*rt_[:-2]
rt_=np.minimum(rt_,r0_+.002); rv=lambda v:np.array([0,.02,0])+ur*(r0_*(1-v)+rt_*v)[:,None]+zz*(c[:,2]+hs*v)[:,None]
rows=[c-Dv*.004]+[rv(v) for v in(.0,.33,.66,.95)]; top=rows[-1]; Dv=unit(rows[-1]-rows[-2]); O_=unit(ur-Dv*(ur*Dv).sum(1,keepdims=True)); r_=(.0030*(.25+.75*np.clip(hs/.018,0,1)))[:,None]; rows+=[top+Dv*r_*.9+O_*r_*.5,top+Dv*r_*.9+O_*r_*1.6]; p=top+O_*r_*2.3-Dv*.002; rows.append(p); nf=10; g=.0052 if polo else .0040; sx_=np.sign(s_)*-1
fe=smooth01(abs(s_),.50,1.0); dirv=unit(-zz+ur*(.55-.25*f_)+np.stack([sx_*OV('FE',.62 if polo else .50)*fe,0*s_,0*s_],1))   # the front edge goes out and down to the tip
for i in range(nf):
    st=(hf_/nf)[:,None]; q=p+dirv*st
    for _ in range(3): q=clear(q,g,.004); q=p+unit(q-p)*st
    for _ in range(2): q[1:-1]=.5*q[1:-1]+.25*q[2:]+.25*q[:-2]
    p=q; rows.append(p)
G=np.stack(rows,1); k0=8
for it in range(14): # the stand: one smooth band, the same left and right
    H_=G.copy(); H_[1:-1,1:k0]=.5*G[1:-1,1:k0]+.25*(G[2:,1:k0]+G[:-2,1:k0]); G=H_
    if it<12: D_g=clear(G[:,1:k0],None,.0040)-G[:,1:k0]; D_g[1:-1]=np.maximum(np.linalg.norm(D_g[1:-1],axis=2),.6*np.maximum(np.linalg.norm(D_g[2:],axis=2),np.linalg.norm(D_g[:-2],axis=2)))[...,None]*unit(D_g[1:-1]+.5*D_g[2:]+.5*D_g[:-2]+1e-9); G[:,1:k0]+=D_g*.8
    G[:,1:k0]=.5*G[:,1:k0]+.5*(G[::-1,1:k0]*np.array([-1,1,1]))
for it in range(10):
    H_=G.copy(); H_[1:-1]=.5*G[1:-1]+.25*(G[2:]+G[:-2]); H_[:,1:-1]=.6*H_[:,1:-1]+.2*(H_[:,2:]+H_[:,:-2]); G[:,k0-1:]=H_[:,k0-1:]; G[:,k0:]=clear(G[:,k0:],g,.004) 
G[:,k0:]=.5*G[:,k0:]+.5*(G[::-1,k0:]*np.array([-1,1,1])); G[:,k0:]=clear(G[:,k0:],g*.8,.004)
_ln=np.linalg.norm(np.diff(G,axis=1),axis=2); _rp=smooth01(np.arange(G.shape[1]),k0,G.shape[1]-1)[None,:,None]; _g0=G.copy()
for it in range(int(OV('SET',18))): # the leaf settles by its weight; the cloth length from the fold to the edge stays
    _fr=smooth01(abs(s_),.38,.62)[:,None,None]; G=G-(zz*(1-_fr)+ur[:,None]*_fr*.8)*.0011*_rp; G[:,k0:]=clear(G[:,k0:],g*.62,.004)
    H_=G.copy(); H_[1:-1]=.6*G[1:-1]+.2*(G[2:]+G[:-2]); H_[:,1:-1]=.8*H_[:,1:-1]+.1*(H_[:,2:]+H_[:,:-2]); G[:,k0:]=H_[:,k0:]
    for j in range(k0,G.shape[1]): G[:,j]=G[:,j-1]+unit(G[:,j]-G[:,j-1])*_ln[:,j-1:j]
    G[:,k0:]=.5*G[:,k0:]+.5*(G[::-1,k0:]*np.array([-1,1,1]))
G[:,k0:]=clear(G[:,k0:],g*.6,.004); print('Q line leaf settled cm: edge down %.2f max %.2f'%((_g0-G)[:,-1,2].mean()*100,(_g0-G)[:,-1,2].max()*100))
v_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G,axis=1),axis=2).mean(0))]; Uc=np.stack(np.broadcast_arrays((s_*Lc)[:,None],v_[None]),-1)+np.array([0,.021]); slab(G,Uc,.0026 if polo else .0021,RB,'collar')
# collar edge stitches (on the sheet itself)
def onG(a_,b2,off): # grid coordinates -> point
    from scipy.ndimage import map_coordinates as mc; P=np.stack([mc(G[...,k_],[a_,b2],order=1) for k_ in range(3)],1); d1=np.gradient(G,axis=0); d2=np.gradient(G,axis=1); nn=unit(np.cross(d1,d2)); N_=unit(np.stack([mc(nn[...,k_],[a_,b2],order=1) for k_ in range(3)],1)); return P,N_
if not polo:
    R0=k0; Re=G.shape[1]-1; dv=np.linalg.norm(G[:,-1]-G[:,-2],axis=1).mean(); du=np.linalg.norm(G[1:,-3]-G[:-1,-3],axis=1).mean(); ia=.0055/du; jb=Re-.0055/dv; a_=np.r_[np.full(8,ia),np.linspace(ia,n-ia,40),np.full(8,n-ia)]; b2=np.r_[np.linspace(R0,jb,9)[:-1],np.full(40,jb),np.linspace(jb,R0,9)[1:]]
    P,N_=onG(a_,b2,0); 
    sgn=np.sign((N_*O_[np.clip(a_.round().astype(int),0,n)]).sum(1).mean()); P=P+N_*sgn*.0014; t_=unit(np.gradient(P,axis=0)); sd2=np.cross(N_,t_)*.00045; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; me.grid(np.stack([P-sd2,P+sd2],1),np.stack([np.stack([s,0*s],1),np.stack([s,0*s+.0009],1)],1),ST,'stitch')
# ---------------- front band, buttons
ny=lambda x:np.interp(abs(np.asarray(x)),neckF[::-1,0],neckF[::-1,1])
yb=-(nd+.150) if polo else Hf[0,1]; bw_=.0165; ny_=24 if polo else 36; cols_=[(-e+.0100,-.0012),(-e+.0004,-.0012),(-e-.0012,.0003),(-e-.0004,.0017),(-e+.006,.0019),(.004,.0019),(.0145,.0019),(bw_,.0016),(bw_+.0006,-.0003)]
q=np.stack([np.stack([np.full(ny_,x),np.linspace(1,0,ny_)*(ny(max(x,0))-yb)+yb],1) for x,_ in cols_],1); P,_=C.at('FL',q.reshape(-1,2),np.broadcast_to([o for _,o in cols_],q.shape[:2]).ravel()); P=P.reshape(*q.shape[:2],3)
for _ in range(5): P[1:-1]=.5*P[1:-1]+.25*P[2:]+.25*P[:-2]
off_=P[:,5:6]-C.at('FL',q[:,5],.0019)[0][:,None]; P=P-off_; P[0]=C.at('FL',q[0],.0004)[0]; me.grid(P,q,MT,'placket')
yy=lambda a_,b3,n_=20:np.linspace(a_,b3,n_)
for x in((-e+.0035,bw_-.0030) if polo else (-e+.0060,bw_-.0045)): t_=yy(-nd-.0115,yb+(.003 if polo else .004),40); stitch('FL',np.stack([0*t_+x,t_],1),off=.0024,mat=ST)
if polo:
    for dy in(.003,.018): t_=np.linspace(-e+.0035,bw_-.003,4); stitch('FL',np.stack([t_,0*t_+yb+dy],1),off=.0024,mat=ST)
    t_=np.linspace(-e-.0012,bw_,5); q=np.stack([np.stack([t_,0*t_+yb+a_],1) for a_ in(.001,-.0010,-.0011)],1); bandp('FL',q,np.array([.0019,.0014,-.0004]),MT,'placket')
# the under flap on the right front
t_=yy(-nd-.0003,-slit+.002,14); cr=[(-e+.002,.0013),(.004,.0014),(e-.001,.0013),(e+.0008,.0002),(e-.001,-.0012),(e-.012,-.0012)]; q=np.stack([np.stack([0*t_+x,t_],1) for x,_ in cr],1); bandp('FR',q,np.array([o for _,o in cr]),MT,'flap')
def button(pn,q,off,r=.0056):
    P,N_=C.at(pn,[q],off); P,N_=P[0],N_[0]; a_=unit(np.cross(N_,[0,0,1.])); b3=np.cross(N_,a_); an=np.arange(15)/14*2*math.pi; dd=np.cos(an)[:,None]*a_+np.sin(an)[:,None]*b3; pr=[(0,.0010),(.0030,.0010),(.0038,.0021),(.0050,.0021),(.0056,.0014),(.0056,.0002),(.0040,-.0006)]; G_=np.stack([P+dd*x*r/.0056+N_*z for x,z in pr],1)[:-1]; me.grid(G_,np.zeros((15,len(pr),2))+np.array([[x,z] for x,z in pr])[None],BU,'button',closed=True,flip=True)
    for sg in(-1,1): c_=P+N_*.0013+a_*sg*.0009; w_=a_*.00035; l_=b3*.0014; me.grid(np.array([[c_-w_-l_,c_+w_-l_],[c_-w_+l_,c_+w_+l_]]),np.zeros((2,2,2)),ST if 0 else BU,'thread')
def hole(q): t_=np.linspace(-.0075,.0075,4); stitch('FL',np.stack([0*t_+q[0],t_+q[1]],1),off=.0023,w=.0022,mat=ST)
if polo: openb,closeb=[-nd-.020],[-nd-.066,-nd-.118]
else: openb=[-nd-.048]; closeb=list(-nd-.135-.088*np.arange(int((-Hf[0,1]-nd-.135-.07)/.088)+1))
for y in openb: button('FR',(0.,y),.0018); hole((0.,y))
for y in closeb: hole((0.,y)); button('FL',(0.,y),.0024)
# ---------------- seams
for sg,F_,S_,sh in((1,'FL','SL','shL'),(-1,'FR','SR','shR')):
    M_=np.array([sg,1]); ca=armF[2:]+np.array([-.0010,0]); cb_=armB[2:]+np.array([-.0010,0]); o_=slice(None,None,sg)
    seamE(F_,(ca*M_)[o_],mat=MT); seamE('BK',(cb_*M_)[o_],mat=MT)
    ss=poly((sx-.004,-sd-.0008+.0009),(nw+.004,-.0016)); seamE('BK',(ss*M_)[o_],mat=MT)
    for dx in((.0065,) if not polo else (.0050,)): stitch(F_,(ca+np.array([-dx,.0]))[2:]*M_,off=.0009,mat=ST); stitch('BK',(cb_+np.array([-dx,0]))[2:]*M_,off=.0009,mat=ST)
    stitch('BK',(ss+np.array([0,-.0065]))*M_,off=.0009,mat=ST)
if not polo: # yoke
    yk=-.105; hw=np.interp(yk,armB[:,1],armB[:,0]); t_=np.linspace(-hw+.003,hw-.003,30); seamE('BK',np.stack([t_,0*t_+yk],1),w=.0022,mat=MT); stitch('BK',np.stack([t_,0*t_+yk+.0062],1),off=.0010,mat=ST)
# ---------------- hem
hh=.020 if polo else .0085
for pn,c_ in () if tuck else (('FL',hx[1:]),('FR',hr[:-1]),('BK',np.vstack([m(H0)[:-1],H0]))):
    c_=resample(c_,30 if pn!='BK' else 60); n_=dirn(c_); o=[(0,0),(-.0008,-.0004),(-.0008,-.0012),(.0004,-.0020),(hh*.5,-.0018),(hh+.002,-.0016)]; bandp(pn,np.stack([c_+n_*y for y,_ in o],1),np.array([z for _,z in o]),MT,'hem'); stitch(pn,c_+n_*hh,off=.0009,mat=ST)
    if polo: stitch(pn,c_+n_*(hh+.0055),off=.0009,mat=ST)
# ---------------- sleeve ends
for sg,S_ in((1,'SL'),(-1,'SR')):
    if polo:
        nx=34; x=np.linspace(-op+.0005,op-.0005,nx+1); o=[(.021,-.0014),(-.002,-.0014),(-.0042,-.0004),(-.0042,.0008),(-.002,.0016),(.010,.0018),(.0195,.0016),(.0212,.0002)]
        rx=lambda y:np.interp(y,[-.01,0,.03],[op,op,op+.001]); q=np.stack([np.stack([x*rx(y)/op,0*x-SLn+y],1) for y,_ in o],1); P,_=C.at(S_,q.reshape(-1,2),np.broadcast_to([z for _,z in o],q.shape[:2]).ravel()); P=P.reshape(nx+1,-1,3); P[0]=P[-1]=(P[0]+P[-1])/2; me.grid(P[:-1],q[:,:]*np.array([1,1]),RB,'cuff',closed=True,flip=False)
    else: # rolled up: a ring built on the arm section, in three turns of cloth
        ax_=ring(1.,sg); S2_='l' if sg>0 else 'r'; R,T=b.mats(1.); jq=lambda n_:R[b.ix[n_]]@b.j(n_)+T[b.ix[n_]]; u=unit(jq('lowerarm_'+S2_)-jq('hand_'+S2_)); nx=34; ids=C.ids(S_,'end'); E_=X[ids]; ph=np.arange(nx)/nx; ue=C.uv[C.bd[S_,'end']][:,0]*sg/op/2%1; oi=np.argsort(ue); base=np.stack([np.interp(ph,ue[oi],E_[oi][:,k_],period=1) for k_ in range(3)],1)
        for _ in range(6): base=.5*base+.25*np.roll(base,1,0)+.25*np.roll(base,-1,0)
        cc_=base.mean(0); out=base-cc_; out=unit(out-u*(out@u)[:,None]); an=ph*2*math.pi
        P1=(base-cc_)@u; base=base-u*(P1*.6)[:,None]; H1=.050+.0025*np.sin(an+.6)+.0012*np.sin(3*an+2); H2=.0075+.0022*np.sin(an+2.2)+.0010*np.sin(2*an); wob=.0011*np.sin(5*an+1)+.0008*np.sin(9*an)
        # the sleeve inside the roll stays inside it
        iv=np.unique(C.F[C.fp==C.names.index(S_)]); d_=X[iv]-cc_; ax1=d_@u; rv=d_-ax1[:,None]*u; rr=np.linalg.norm(rv,axis=1); bd=base-cc_; bd=bd-(bd@u)[:,None]*u; br=np.linalg.norm(bd,axis=1); jb=np.argmax((rv/np.maximum(rr,1e-6)[:,None])@unit(bd).T,1); lim=br[jb]+.0028+.35*np.clip(ax1-H1.min()+.006,0,None)**1.0; m_=(ax1>-.02)&(ax1<H1.max()+.030)&(rr>lim); V0_=me.V[0]; assert len(V0_)==len(X); V0_[iv[m_]]=X[iv[m_]]-rv[m_]*(1-lim[m_]/rr[m_])[:,None]; print('Q sleeve points put back in the roll',int(m_.sum()))
        def layer(pts,uv0,part):
            G_=np.stack([base+u*np.broadcast_to(y,(nx,))[:,None]+out*np.broadcast_to(z,(nx,))[:,None] for y,z in pts],1); G_=clear(G_,None,.0022); ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G_,axis=1),axis=2).mean(0))]; xx=np.linspace(0,1,nx+1)*2*op*sg; me.grid(G_,np.stack(np.broadcast_arrays(xx[:,None],ln[None]+uv0),-1),MT,part,closed=True)
        layer([(.030,.0005),(.006,.0005),(-H2*.85,.0006),(-H2-.0008,.0014),(-H2-.0004,.0030),(-H2+.003,.0040),(.004,.0042)],-SLn,'roll')
        layer([(.012,.0034),(.0014,.0036),(-.0006,.0050),(.0004,.0070),(.004,.0080+wob),(.016,.0082+wob),(.032,.0082+wob*1.3),(H1-.004,.0082+wob),(H1-.0008,.0076+wob),(H1,.0062),(H1-.001,.0046),(H1-.010,.0036)],-SLn+.021,'roll')
        ring1=lambda y,z:base+u*np.broadcast_to(y,(nx,))[:,None]+out*np.broadcast_to(z,(nx,))[:,None]; P=np.stack([ring1(H1-.0060,.0092+wob),ring1(H1-.0051,.0092+wob)],1); s=np.linspace(0,2*op,nx+1); me.grid(P,np.stack([np.stack([s,0*s],1),np.stack([s,0*s+.0009],1)],1),ST,'stitch',closed=True)
if False: # small stitched name of the home on his left chest
    mk=np.load(HERE+'/work/David_mark.npz'); q=mk['V']*(.072/np.ptp(mk['V'][:,0]))+np.array([.107,-.196]); P,_=C.at('FL',q,.0011); me.add(P,mk['F'],q,'M_polo_mark','mark')
# ---------------- chest pocket on the left side of the wearer
if not polo:
    x0,x1,yt,yl=.045,.152,-.205,-.330; a_=np.r_[0,.018,np.linspace(.07,.93,17),.982,1]; bb_=np.r_[0,np.linspace(.05,.95,19),.982,1]; xs=x0+(x1-x0)*a_; bot=yl-.016*(1-abs(2*a_-1)); q=np.stack([np.stack([xs,yt+(bot-yt)*v],1) for v in bb_],1); ns=q.shape[:2]
    P0,Nq=C.at('FL',q.reshape(-1,2),0.); P0=P0.reshape(*ns,3); Nq=Nq.reshape(*ns,3); P=P0+Nq*.0021
    for _ in range(6):
        P[1:-1]=.5*P[1:-1]+.25*P[2:]+.25*P[:-2]; P[:,1:-1]=.5*P[:,1:-1]+.25*P[:,2:]+.25*P[:,:-2]; h_=((P-P0)*Nq).sum(-1); P=P0+Nq*np.clip(h_,.0018,.0045)[...,None]
    for i_,j_,o_ in((0,slice(None),.0006),(-1,slice(None),.0006),(slice(None),-1,.0006)): P[i_,j_]=P0[i_,j_]+Nq[i_,j_]*o_
    slab(P,q,.0011,MT,'pocket'); sl_=.0045; xm=(x0+x1)/2; top_=yt-.002
    from scipy.interpolate import RegularGridInterpolator as RG
    pf=RG((a_,bb_),P); nf=RG((a_,bb_),Nq)
    def pst(pts): # a stitch that lies on the pocket itself
        c_=resample(np.asarray(pts,float),max(4,round(plen(np.asarray(pts,float))/.004))); n_=dirn(c_); s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c_,axis=0),axis=1))]; r_=[]
        for sg_ in(-.5,.5): g_=c_+n_*.0009*sg_; aa=np.clip((g_[:,0]-x0)/(x1-x0),0,1); vv=np.clip((g_[:,1]-yt)/(yl-.016*(1-abs(2*aa-1))-yt),0,1); k_=np.stack([aa,vv],1); r_.append(pf(k_)+unit(nf(k_))*.0010)
        me.grid(np.stack(r_,1),np.stack([np.stack([s_,0*s_],1),np.stack([s_,0*s_+.0009],1)],1),ST,'stitch')
    for pts in([(x0+sl_,top_),(x0+sl_,yl+.0032)],[(x0+sl_,yl+.0032),(xm,yl-.016+.0047)],[(xm,yl-.016+.0047),(x1-sl_,yl+.0032)],[(x1-sl_,yl+.0032),(x1-sl_,top_)],[(x0+.003,yt-.021),(x1-.003,yt-.021)]): pst(pts)
if 'dbg' in sys.argv: print('c',c[[0,2,4,6,10,16,32]].round(3).tolist()); print('A',A[::-1][:12].round(3).tolist()); print('G0',G[0].round(3).tolist())
finish(me,Who+('_Polo' if polo else '_Shirt'),keys=~hand,it=20)
