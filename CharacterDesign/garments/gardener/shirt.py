"""shirt.py WHO [nosim]: David = polo, Enzo = shirt with rolled sleeves. Flat pattern -> sewn -> draped in the arms-down pose -> work/Who_Polo.npz / Who_Shirt.npz"""
import sys,os; from tailor import *; OV=lambda n,d:float(os.environ.get(n,d)); TAG=os.environ.get('TAG','')
who=sys.argv[1]; Who=who.capitalize(); b=Body(who); b.level(); k=b.j('head')[2]/1.697; polo=who=='david'; h=.0118 if polo else .0126; quick='quick' in sys.argv
isarm=b.W[:,b.group(('arm','hand','index','middle','ring','pinky','thumb'))].sum(1); P=b.V
from scipy.spatial import ConvexHull
def girth(z): s=P[(abs(P[:,2]-z)<.008)&(isarm<.4)]; H=ConvexHull(s[:,:2]); q=s[H.vertices][:,:2]; return np.linalg.norm(q-np.roll(q,1,0),axis=1).sum()
chest=max(girth(z) for z in np.arange(1.30*k,1.43*k,.012)); belly=max(girth(z) for z in np.arange(1.02*k,1.12*k,.012) if girth(z)<1.4); hip=max(girth(z) for z in np.arange(.90*k,1.0*k,.012)); print('Q chest %.3f belly %.3f hip %.3f'%(chest,belly,hip))
zH=1.603*k; W=(chest+(.095 if polo else OV('CE',.095)))/4; Wh=max((hip+(.130 if polo else OV('HE',.060)))/4,W-.008 if polo else 0); nw=(.085 if polo else .080)*k**.5; nd=.104 if polo else .088; nb_=.020; sx=.224*k if polo else .232*k; sd=.052; ah=.242 if polo else .250; Lb=zH-(.895*k if polo else .865*k)+.012; e=.015
slit=nd+(.046 if polo else .118)
# TUCK: the polo goes into the trousers. The pattern ends 35 mm below the top of the waistband; 'blouse' is the extra length that falls softly over the belt
tuck=True; blouse=.020; ROW=.035
if tuck: Wh=(1.0392+.100)/4
arm=lambda hol:bez((W,-ah),(W-.052,-ah),(sx-hol,-ah+.030),(sx,-sd),44)
def hemc(sg,curved,back=True): # hem from x=0 to the side
    if tuck:
        x=np.linspace(0,Wh,40); u=x/Wh; y=np.interp(u,[0,.3,.5,.7,1],[-.617,-.618,-.620,-.630,-.650] if back else [-.689,-.684,-.673,-.665,-.650]); 
        for _ in range(30): y[1:-1]=.5*y[1:-1]+.25*y[2:]+.25*y[:-2]
        return np.stack([x,y-(zH-1.60349)-blouse-ROW-tz(u,back)],1)
    x=np.linspace(0,Wh,40); y=np.full(40,-Lb) if not curved else -Lb+.055*smooth01(x/Wh,.45,1.0); return np.stack([x,y],1)
if tuck: # inner face of the waistband: 84 points x (top, bottom), at each pose
    tr_=np.load(HERE+f'/work/{Who}_Trousers.npz'); wb_=np.where(tr_['part']=='waistband')[0]; WR,WW=tr_['R'][wb_].reshape(-1,8,3),tr_['W'][wb_].reshape(-1,8,tr_['W'].shape[1])
    def band(t):
        o=[b.skin(WR[:,j],WW[:,j],t) for j in(6,7)]; i=np.argmin(np.where(o[0][:,1]<0,abs(o[0][:,0]),9)); s=1 if o[0][(i+3)%84,0]>o[0][i,0] else -1; q=[np.roll(p,-i,0) for p in o]; q=[np.vstack([p,p[:1]]) if s>0 else np.vstack([p,p[:1]])[::-1] for p in q]; a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[0],axis=0),axis=1))]; a/=a[-1]; w=np.arange(201)/200; return np.stack([np.stack([np.interp(w,a,p[:,k_]) for k_ in range(3)],1) for p in q],1)   # w 0 front, .25 his left side, .5 back
    B1_=band(1.); print('Q band top z front %.3f side %.3f back %.3f'%tuple(B1_[[0,50,100],0,2]))
    tz=lambda u,back:1.0053-np.interp(np.where(back,.5-.25*np.asarray(u),.25*np.asarray(u)),np.arange(201)/200,.5*(B1_[:,0,2]+B1_[::-1,0,2]))
cv=not polo; H0=hemc(1,cv); yS=H0[-1,1]; sideC=curve([(Wh,yS),(W-.004,-(ah+(-yS-ah)*.45)),(W,-ah)],30)
neckF=bez((nw,0),(nw-.004,-.050),(nw*.55,-nd),(0,-nd),30); neckB=bez((nw,0),(nw-.012,-.014),(nw*.5,-nb_),(0,-nb_),20); armF=arm(.040); armB=arm(.022)
m=lambda c:(np.asarray(c)*np.array([-1,1]))[::-1]; ext=poly((0,-nd),(-e,-nd+.0005)); Hf=hemc(1,cv,False) if tuck else H0-np.stack([0*H0[:,0],.016*(1-smooth01(H0[:,0]/Wh,0,1))],1); hx=np.vstack([[-e,Hf[0,1]],Hf])
FL=Panel('FL',[('hem',hx),('side',sideC),('arm',armF),('sh',poly((sx,-sd),(nw,0))),('neck',neckF),('nx',ext),('slit',poly((-e,-nd+.0005),(-e,-slit))),('mid',poly((-e,-slit),(-e,Hf[0,1])))])
hr=m(Hf); hr=hr[hr[:,0]<-e-1e-6]; hr=np.vstack([hr,[-e,Hf[0,1]]])
FR=Panel('FR',[('hem',hr),('mid',poly((-e,Hf[0,1]),(-e,-slit))),('fb',poly((-e,-slit),(e,-slit))),('slit',poly((e,-slit),(e,-nd+.0005))),('nx',poly((e,-nd+.0005),(0,-nd))),('neck',m(neckF)),('sh',m(poly((sx,-sd),(nw,0)))),('arm',m(armF)),('side',m(sideC))])
BK=Panel('BK',[('hem',np.vstack([m(H0)[:-1],H0])),('sideL',sideC),('armL',armB),('shL',poly((sx,-sd),(nw,0))),('neck',np.vstack([neckB[:-1],m(neckB)])),('shR',m(poly((sx,-sd),(nw,0)))),('armR',m(armB)),('sideR',m(sideC))]); BK.flip=True
# sleeve: + x is the back for the left arm
bw=.208 if polo else .221*k**.5; SLn=.245*k if polo else .437*k; op=.188 if polo else .160
cap=lambda cH,f:bez((0,0),(bw*(.46 if f<0 else .50),0),(bw*(.50 if f<0 else .56),-cH*(1.0 if f<0 else .97)),(bw,-cH),40)
want=(plen(armF)+plen(armB))*1.015; lo,hi=.05,.22
for _ in range(40): cH=(lo+hi)/2; L=plen(cap(cH,-1))+plen(cap(cH,1)); lo,hi=(cH,hi) if L<want else (lo,cH)
print('Q pattern: chest %.3f hem %.3f length %.3f armhole %.3f cap height %.3f neck %.3f'%(4*W,4*Wh,Lb,plen(armF)+plen(armB),cH,2*(plen(neckF)+plen(neckB))))
capB=cap(cH,1); capF=cap(cH,-1)*np.array([-1,1]); un=lambda s:bez((s*op,-SLn),(s*op,-SLn+.03),(s*(bw-.004),-cH-(SLn-cH)*.5),(s*bw,-cH),20)
S1=Panel('SL',[('end',poly((-op,-SLn),(op,-SLn))),('ub',un(1)),('cb',capB[::-1]),('cf',capF),('uf',un(-1)[::-1])]); S2=Panel('SR',[(n,m(q)) for n,q in S1.e[::-1]])
C=Cloth([FL,FR,BK,S1,S2],[('FL','mid','FR','mid',1),('FL','side','BK','sideL',0),('FR','side','BK','sideR',0),('FL','sh','BK','shL',0),('FR','sh','BK','shR',0),('FL','arm','SL','cf',1),('BK','armL','SL','cb',0),('FR','arm','SR','cf',1),('BK','armR','SR','cb',0),('SL','ub','SL','uf',1),('SR','ub','SR','uf',1)],h)
a0,b0=.212*(chest/1.07),.158*(chest/1.07); up=.028; J=lambda n:b.j(n)
def place(n,u):
    x,y=u; 
    if n in('FL','FR','BK'):
        s=-1 if n!='BK' else 1; ax=abs(x); ys=-sd*np.clip((ax-nw)/(sx-nw),0,1.2); d=ys-y; f=float(smooth01(d,-.01,.17)); th=np.clip(x/W,-1,1)*math.pi/2; g=float(smooth01(-y,.12,.26)); X=x*(1-g)+a0*math.sin(th)*g; dep=(b0*(math.cos(th)*g+(1-g)*(1-.45*(ax/sx)**2)))*f
        return np.array([X,(.022*(1-f)+.0*f)+s*dep+(.012 if (n=='FR' and x>-e) else 0),zH+y+up])
    sg=1 if n=='SL' else -1; x=x*sg; p0,p1,p2=J('upperarm_l'),J('lowerarm_l'),J('hand_l'); L1=np.linalg.norm(p1-p0); t=-y-.045
    c=p0+(p1-p0)/L1*t if t<L1 else p1+unit(p2-p1)*(t-L1); u_=unit(p1-p0) if t<L1 else unit(.5*unit(p1-p0)+.5*unit(p2-p1)); w=np.interp(-y,[0,cH,SLn],[bw,bw,op]); R=w/math.pi; ph=np.clip(x/max(w,1e-6),-1,1)*math.pi; eo=unit(np.cross(np.array([0,1.,0]),u_)); eo=eo if eo[2]>0 else -eo; eb=unit(np.cross(u_,eo)); eb=eb if eb[1]>0 else -eb
    q=c+R*(math.cos(ph)*eo+math.sin(ph)*eb); return q*np.array([sg,1,1])
C.init(place); 
if polo: C.physics(rho=.23,kw=2200,kf=2000,ks=60,B=3.2e-5,press=.22,seamB=4)
else: C.physics(rho=.18,kw=2600,kf=2400,ks=OV('KS',20),B=OV('BB',1.2e-5),press=.22,seamB=OV('SB',2))
C.thick[:]=.0032
# the hem is two layers with stitches: heavier and stiffer than the cloth, so it does not roll up
_hz=np.zeros(C.n); _y=C.uv[:,1]; _low=np.zeros(len(_y)); _low[np.isin(np.array(C.names)[C.pid],['FL','FR','BK'])]=1; _yh=np.where(np.array(C.names)[C.pid]=='BK',np.interp(abs(C.uv[:,0]),H0[:,0],H0[:,1]),np.interp(abs(C.uv[:,0]),Hf[:,0],Hf[:,1])); _hz[C.g]=(_low>0)&(_y<_yh+.030)
C.m=C.m*(1+1.6*_hz); C.w=1/C.m; C.bs[:,1]*=1+OV('HB',3)*(_hz[C.bi].sum(1)>=3)
if tuck: C.physics(rho=.23,kw=2200,kf=2000,ks=60,B=3.2e-5,press=.22,seamB=4)   # no hem effect: it is inside the trousers
# the front band has a firm interlining, so the open edge stays flat and does not fold over
_pl=np.zeros(C.n); _pl[C.g]=np.isin(np.array(C.names)[C.pid],['FL','FR'])&(abs(C.uv[:,0])<.020)&(C.uv[:,1]>-(slit+.05)); C.bs[:,1]*=1+OV('PB',9)*(_pl[C.bi].sum(1)>=3)
# neck line: from the middle of the back over the shoulder to the open front, on the skin + 5 mm
cp=np.array([(0,.070,1.587),(.032,.064,1.590),(.060,.045,1.598),(.0775,.012,1.600),(.074,-.022,1.580),(.058,-.050,1.553),(.041,-.072,1.522),(.026,-.09,1.485),(.018,-.10,1.45)] if polo else [(0,.070,1.585),(.034,.064,1.588),(.063,.045,1.596),(.081,.012,1.598),(.080,-.022,1.577),(.069,-.050,1.548),(.056,-.074,1.514),(.045,-.09,1.475),(.036,-.10,1.44)])*np.array([1,1,k]); cp[:,0]*=(k**.5)
nohead=b.V[:,2]<1.68*k
def neckcurve(t):
    c=CubicSpline(np.arange(len(cp)),cp)(np.linspace(0,len(cp)-1,240)); V=b.posed(t); F=b.F[nohead[b.F].all(1)]; N=vnormals(V,F); R_,T_=b.mats(t); i5=b.ix['spine_05']; c=c@R_[i5].T+T_[i5]   # the line starts with the chest
    for _ in range(10):
        pt,n,f,_b,sd_=nearest(c,V,F,N,.06); q=np.where((f>=0)[:,None],pt+n*.0052,c); w=np.interp(np.arange(240),[0,150,200,239],[1,1,.6,.3])[:,None]; c=c*(1-w)+q*w; c[1:-1]=.5*c[1:-1]+.25*c[2:]+.25*c[:-2]; c[0,0]=0
    return c
def frompat(c,L): s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; return np.stack([np.interp(L,s,c[:,j]) for j in range(3)],1)
LB=plen(neckB); idb=C.bd['BK','neck']; idl=C.bd['FL','neck']; idr=C.bd['FR','neck']; cl=lambda ids:np.r_[0,np.cumsum(np.linalg.norm(np.diff(C.uv[ids],axis=0),axis=1))]
pinlist=[]; 
sB=cl(idb)-LB  # + = to the right side (BK neck runs from left to right)
pinlist+=[(C.g[i],abs(s),-np.sign(s)) for i,s in zip(idb,sB)]; pinlist+=[(C.g[i],LB+s,1) for i,s in zip(idl,cl(idl))]; r=cl(idr); pinlist+=[(C.g[i],LB+r[-1]-s,-1) for i,s in zip(idr,r)]
Tn=np.linspace(0,1,9); NCs=[neckcurve(t) for t in Tn]
def npos(L,sg,t):
    j=min(int(t*8),7); a=t*8-j; c=NCs[j]*(1-a)+NCs[j+1]*a; p=frompat(c,np.array([L]))[0]; return p*np.array([sg if sg else 0,1,1])
# colliders: body above the waist, and the trousers
tr=np.load(HERE+f'/work/{Who}_Trousers.npz'); Ft=tris(tr['F']); kt=np.isin(tr['part'],['cloth','waistband','belt']); Ft=Ft[kt[Ft].all(1)]; Ft=Ft[(tr['R'][Ft][:,:,2]>.60*k).all(1)]; hand=b.W[:,b.group(('hand','index','middle','ring','pinky','thumb'))].sum(1)>.3; okb=(b.V[:,2]<1.66*k)&~hand&((b.V[:,2]>(.93*k if tuck else .985*k))|(isarm>.5)); Fb=b.F[okb[b.F].all(1)]; Vr=np.vstack([b.V,tr['R']]); Wr=np.vstack([b.W,tr['W']]); FF=np.vstack([Fb,Ft+len(b.V)])
# contact groups: 1 torso and trousers, 2 the arm inside the sleeve, 4 the bare arm. The lower sleeve obeys the arm only and cannot be caught on the torso
fc=b.V[Fb].mean(1); fa=isarm[Fb].mean(1); al=np.minimum(np.linalg.norm(fc-J('upperarm_l'),axis=1),np.linalg.norm(fc-J('upperarm_r'),axis=1)); fg=np.where(fa<.5,1,np.where(al<SLn-.045-.035,2,4)); C.fg=np.r_[fg,np.ones(len(Ft),int)]; vg=np.full(C.n,7); sl=np.isin(np.array(C.names)[C.pid],['SL','SR']); near=np.array([1|2|4,2|4])[(C.uv[sl][:,1]<-cH*.75).astype(int)]; vg[C.g[sl]]=near; vg[C.g[~sl]]=7; C.vg=vg
if tuck: # the trousers are group 8: the cloth that goes into the waistband does not feel them
    C.fg=np.r_[fg,np.full(len(Ft),8)]; lowr=np.zeros(C.n,bool); pin2=[]
    for i in np.where(_low>0)[0]:
        g_=C.uv[i,1]-_yh[i]
        if g_<ROW+.012: lowr[C.g[i]]=True
        if g_<ROW-.004: bk_=np.array(C.names)[C.pid[i]]=='BK'; x_=C.uv[i,0]/Wh*.25; pin2.append((C.g[i],(.5-x_ if bk_ else x_)%1.,float(np.clip(g_/ROW,0,1))))
    C.vg=np.where(lowr,C.vg,C.vg|8); print('Q pinned in the waistband',len(pin2)); BT=[band(t) for t in np.linspace(0,1,9)]
    def inband(w,v,t):
        j=min(int(t*8),7); a=t*8-j; q=w*200; i=int(q)%200; h_=q-int(q); B_=BT[j]*(1-a)+BT[j+1]*a; p=B_[i]*(1-h_)+B_[i+1]*h_; p=p[1]*(1-v)+p[0]*v; c=B_[:,0].mean(0); d=(p-c)*np.array([1,1,0]); return p-d/np.linalg.norm(d)*.0006
A0,A1=50,135; T0=lambda f:float(smooth01(f,A0,A1)); cache={}
GROW=26; lowa=b.W[:,b.group(('lowerarm','hand'))].sum(1); thin=np.r_[.045*(1-isarm)+isarm*(.032*(1-lowa)+.018*lowa),np.full(len(tr['R']),.022)]
def pose(f): # the body starts thin and grows to its size, so that no cloth begins inside the skin
    t=round(T0(f),4); g=1-float(smooth01(f,2,GROW)); q=(t,round(g,4))
    if q not in cache:
        cache.clear() if len(cache)>3 else 0; V=b.skin(Vr,Wr,t); N=vnormals(V,FF)
        if g>0: V=V-N*(thin*g)[:,None]
        cache[q]=(V,N)
    return cache[q]
clock=[0]
# hip form: a smooth convex tube round hips and trousers, 7 mm out. It takes the place of the trousers until the pose is finished, so that no waistband, pocket or fold can catch the hem
GZ=np.linspace(.70*k,1.075*k,26); GA=np.arange(64)/64*2*math.pi; GD=np.stack([np.cos(GA),np.sin(GA)],1); gi=np.where(np.r_[(isarm<.05)&~hand&(b.V[:,2]>.6*k)&(b.V[:,2]<1.16*k),kt&(tr['R'][:,2]>.6*k)])[0]
_i,_k=np.meshgrid(np.arange(len(GZ)-1),np.arange(64),indexing='ij'); _a,_b=_i*64+_k,_i*64+(_k+1)%64; GF=np.vstack([np.stack([_a,_b,_b+64],-1).reshape(-1,3),np.stack([_a,_b+64,_a+64],-1).reshape(-1,3)]); FG=np.vstack([Fb,GF+len(b.V)]); fg_real=C.fg; fg_form=np.r_[fg,np.ones(len(GF),int)]; gc={}
def form(t):
    if t in gc: return gc[t]
    P=b.skin(Vr[gi],Wr[gi],t); R=[]; cc=[]
    for z in GZ:
        q=P[abs(P[:,2]-z)<.013][:,:2]; c=(q.max(0)+q.min(0))/2; hs=((q-c)@GD.T).max(0)+.007; co=GD@GD.T; R.append(np.where(co>.15,hs[None]/np.maximum(co,.15),9).min(1)); cc.append(c)
    R=np.array(R); cc=np.array(cc)
    for _ in range(6): R[1:-1]=.5*R[1:-1]+.25*R[2:]+.25*R[:-2]; cc[1:-1]=.5*cc[1:-1]+.25*cc[2:]+.25*cc[:-2]
    gc[t]=np.concatenate([cc[:,None]+R[...,None]*GD[None],np.broadcast_to(GZ[:,None,None],(len(GZ),64,1))],-1).reshape(-1,3); return gc[t]
fcache={}
def fpose(f):
    t=round(T0(f),4); g=1-float(smooth01(f,2,GROW)); q=(t,round(g,4))
    if q not in fcache:
        fcache.clear() if len(fcache)>3 else 0; V=np.vstack([b.skin(b.V,b.W,t),form(t)]); N=vnormals(V,FG)
        if g>0: V=V-N*(np.r_[thin[:len(b.V)],np.full(len(GF)//2+64,.030)]*g)[:,None]
        fcache[q]=(V,N)
    return fcache[q]
def fcols(f0):
    def c(f): V0,_=fpose(f+f0); V1,N=fpose(f+f0+1); return V0,V1,N,FG
    return c
def cols(f0):
    def c(f): V0,_=pose(f+f0); V1,N=pose(f+f0+1); return V0,V1,N,FF
    return c
def setpins(f0,s):
    C.pins={}
    for i,L,sg in pinlist: C.pins[i]=((lambda f,L=L,sg=sg:npos(L,sg,T0(f+f0+1))),s*float(np.interp(L,[0,LB+.05,LB+.12],[1,1,.35])))
    if tuck:
        for i,w_,v_ in pin2: C.pins[i]=((lambda f,w_=w_,v_=v_:inband(w_,v_,T0(f+f0+1))),s*float(1 if f0 else .4))
    if not polo: # rolled cuff: the end of the sleeve sits round the forearm
        for n,sg in(('SL',1),('SR',-1)):
            ids=C.bd[n,'end']; 
            for i in ids: C.pins[C.g[i]]=((lambda f,x=C.uv[i][0]*sg,sg=sg:cuff(x,sg,T0(f+f0+1))),s*3.)
CUF=.060*k; RC=np.linspace(0,1,9); rings={}
def ring(t,sg): # the arm section CUF below the elbow + 6 mm, 48 points: ph 0 outer side, 90 back, 180 inner side
    if (t,sg) in rings: return rings[t,sg]
    S_='l' if sg>0 else 'r'; R,T=b.mats(t); q=lambda n:R[b.ix[n]]@b.j(n)+T[b.ix[n]]; a,b_=q('lowerarm_'+S_),q('hand_'+S_); u=unit(b_-a); c=a+u*CUF; V=b.posed(t); V=V[(isarm>.6)&(b.V[:,0]*sg>0)]; V=V[abs((V-c)@u)<.008]; o=np.array([sg,0,0.]); o=unit(o-u*(o@u)); k_=np.array([0,1.,0]); k_=unit(k_-u*(k_@u)-o*(k_@o)); Q=np.stack([(V-c)@o,(V-c)@k_],1); c2=(Q.max(0)+Q.min(0))/2; Q=Q-c2; ph=np.arange(48)/48*2*math.pi; d=np.stack([np.cos(ph),np.sin(ph)],1); r=(Q@d.T).max(0)+.007; rings[t,sg]=c+(c2[0]+r*d[:,0])[:,None]*o+(c2[1]+r*d[:,1])[:,None]*k_; return rings[t,sg]
def cuff(x,sg,t):
    j=min(int(t*8),7); a=t*8-j; R_=ring(RC[j],sg)*(1-a)+ring(RC[j+1],sg)*a; p=(x/op/2%1)*48; i=int(p)%48; g=p-int(p); return R_[i]*(1-g)+R_[(i+1)%48]*g
f=HERE+f'/work/{who}_shirt_sim{TAG}.npz'
if 'nosim' in sys.argv: C.x=np.load(f)['x']
elif tuck:
    setpins(0,15.); C.run(28,cols(0),g=0,damp=25,rself=0,nsub=30); setpins(28,60.); C.run(12,cols(28),g=4,damp=12,rself=.0045,nsub=24); C.thick[:]=.0034; setpins(40,200.); C.run(100,cols(40),damp=4,rself=.0052,nsub=30,mu=.05,g=12.); setpins(140,200.); C.run(40,cols(140),damp=3,rself=.0052,nsub=30,mu=.08); C.run(40 if quick else 125,cols(180),damp=lambda q:2.5 if q<80 else 8,rself=.0052,nsub=30,mu=.14); np.savez(f,x=C.x)
else:
    setpins(0,15.); C.fg=fg_form; C.run(28,fcols(0),g=0,damp=25,rself=0,nsub=30); setpins(28,60.); C.run(12,fcols(28),g=4,damp=12,rself=.0045,nsub=24); C.thick[:]=.0034; setpins(40,200.); C.run(100,fcols(40),damp=4,rself=.0052,nsub=30,mu=.05,g=22.); setpins(140,200.); C.run(40,fcols(140),damp=3,rself=.0052,nsub=30,mu=.05,g=lambda q:22. if q<25 else 9.8); C.fg=fg_real; C.run(40 if quick else 125,cols(180),damp=lambda q:2.5 if q<80 else 8,rself=.0052,nsub=30,mu=.14); np.savez(f,x=C.x)
if TAG and 'full' not in sys.argv: sys.exit()
C.surf(smooth=3 if polo else 1)
exec(open(HERE+'/shirt_finish.py').read())
