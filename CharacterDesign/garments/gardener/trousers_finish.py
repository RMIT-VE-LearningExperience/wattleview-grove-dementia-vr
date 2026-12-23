me=Mesh(); X=C.X; MT='M_trousers' if who=='david' else 'M_trousers_dark'; TH=.0011
me.add(X,C.F,C.uv[C.F0],MT,'cloth')
def strip(panel,q0,q1,o0,o1,mat,part,n=None,rows=2,uv=None):
    """band between two pattern lines, lifted from o0 to o1"""
    w=np.linspace(0,1,rows); q=q0[:,None]*(1-w)[None,:,None]+q1[:,None]*w[None,:,None]; o=np.broadcast_to((o0+(o1-o0)*w)[None],q.shape[:2]).ravel(); p,_=C.at(panel,q.reshape(-1,2),o); me.grid(p.reshape(q.shape[0],rows,3),q if uv is None else uv,mat,part)
def bandp(panel,q,offs,mat,part): # q (n,rows,2) pattern points, offs (rows)
    p,_=C.at(panel,q.reshape(-1,2),np.broadcast_to(offs,q.shape[:2]).ravel()); me.grid(p.reshape(*q.shape[:2],3),q,mat,part)
def dirn(c): t=unit(np.gradient(c,axis=0)); return np.stack([-t[:,1],t[:,0]],1)
def stitch(panel,c,off=.0009,w=.0009,mat='M_trousers_stitch',step=.012):
    c=resample(c,max(2,round(plen(c)/step))); n=dirn(c); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; q=np.stack([c-n*w/2,c+n*w/2],1); p,_=C.at(panel,q.reshape(-1,2),off); me.grid(p.reshape(len(c),2,3),np.stack([np.stack([s,0*s],1),np.stack([s,0*s+w],1)],1),mat,'stitch')
def seam(panel,c,off=.0004,w=.0016,depth=-.0014,mat=MT,step=.012): # a sewn line: a small ridge beside a groove
    c=resample(c,max(2,round(plen(c)/step))); n=dirn(c); q=np.stack([c+n*w*x for x in(-1.6,-.5,0,.02,1.2)],1); bandp(panel,q,np.array([-.0003,.0013,.0014,-.0004,-.0004]),mat,'seam')
for S_,sg in(('L',1),('R',-1)):
    m=lambda q:np.asarray(q,float)*np.array([sg,1])
    for p,hw in(('F'+S_,hf),('B'+S_,hb)): # hem: turned in, 3 cm, with a row of stitches
        n=26; x=np.linspace(-hw,hw,n); rows=[(0,0),(-.0007,-.0004),(-.0007,-.0012),(.0,-.0020),(.010,-.0021),(.026,-.0021)]; q=np.stack([np.stack([x,np.full(n,y)],1) for y,_ in rows],1); bandp(p,q*np.array([1,1]),np.array([o for _,o in rows]),MT,'hem'); stitch(p,np.stack([x,np.full(n,.027)],1))
    pf='F'+S_; pb='B'+S_
    # slant pocket: from 3.5 cm in on the waist to the side seam 16 cm below
    top=np.array([wfx+.038,il+rise-.004]); ys=il+rise-.165; i=np.argmin(abs(sF[:,1]-ys)); bot=sF[i]; c=np.array([top,bot+np.array([.001,0])]); seam(pf,m(c) if sg>0 else m(c)[::-1],w=.0022); nn=np.array([np.diff(c,axis=0)[0][1],-np.diff(c,axis=0)[0][0]]); nn/=np.linalg.norm(nn); nn=nn*np.sign(nn[0]); stitch(pf,m(c+nn*.0065),off=.0010)
    # back welt pocket
    ypk=il+rise-.075; q=np.array([(cb-.052,ypk+.004),(cb-.052-.13,ypk)]); 
    seam(pb,m(q) if sg<0 else m(q)[::-1],w=.0050)
    # side seam line
    ys_=np.linspace(.02,il+rise-.02,80); xs=np.interp(ys_,sF[:,1],sF[:,0]); c=np.stack([xs+.0012,ys_],1); stitch(pf,m(np.stack([xs+.0045,ys_],1)),off=.0008)
# fly: J line on the left front, and the edge of the fly
yt=il+rise-.006; J=np.vstack([poly((cf-.006-.036,yt),(cf-.037,il+.075)),bez((cf-.037,il+.075),(cf-.036,il+.045),(cf-.018,il+.036),(cf-.002,il+.034),14)]); stitch('FL',J,off=.0009); ed=np.stack([np.interp(np.linspace(il+.036,yt,30),crF[:,1][24:] if 0 else np.linspace(il+.036,yt,2),[cf,cf-.006]),np.linspace(il+.036,yt,30)],1); seam('FL',ed,w=.0022)
# waistband 3.6 cm, round the top
loop=[]
for p,e in(('FL','waist'),('BL','waist'),('BR','waist'),('FR','waist')): loop.append(C.ids(p,e) if p in('FL','BR') else C.ids(p,e)[::-1])
L_=[loop[0]]; 
for q in loop[1:]: L_.append(q[1:] if q[0]==L_[-1][-1] else q[::-1][1:])
lp=np.concatenate(L_); lp=lp[:-1] if lp[0]==lp[-1] else lp; W0=X[lp]; nr=unit(np.c_[(W0-W0.mean(0))[:,:2]*np.array([1,1.4]),0*W0[:,0]]); 
for _ in range(4): W0=.5*W0+.25*np.roll(W0,1,0)+.25*np.roll(W0,-1,0)
prof=[(.0000,-.034),(.0036,-.0342),(.0044,-.033),(.0044,-.001),(.0034,.0004),(-.0002,.0004),(-.0012,-.001),(-.0012,-.034)]; Pg=np.stack([W0+nr*o+np.array([0,0,z+.004]) for o,z in prof],1); 
V1=b.posed(1.); pt,n_,f,_,sd=nearest(Pg.reshape(-1,3),V1,b.F,rad=.04); q=Pg.reshape(-1,3); m_=(f>=0)&(sd<.0012); q[m_]+=(n_*(.0012-sd)[:,None])[m_]; Pg=q.reshape(Pg.shape); sL=np.r_[0,np.cumsum(np.linalg.norm(np.roll(W0,-1,0)-W0,axis=1))]; me.grid(Pg,np.stack([np.stack([sL,np.full(len(sL),z)],1) for z in np.r_[0,np.cumsum([math.hypot(prof[i+1][0]-prof[i][0],prof[i+1][1]-prof[i][1]) for i in range(len(prof)-1)])]],1),MT,'waistband',closed=True)
def finish(me,name,t=1.,keys=None,it=30):
    d=me.done(); T=tris(d['F']); cl=d['part']==me.part[0]; nc=len(C.X); E=edges(C.F); Wc=cloth_weights(b,C.X,t,E,it,mask=keys); kd=cKDTree(C.X); dd,j=kd.query(d['V'],4); w=1/(dd+.0008)**2; w/=w.sum(1,keepdims=True); W=(Wc[j]*w[...,None]).sum(1); W[:nc]=Wc; W=top4(W); d['R']=b.unskin(d['V'],W,t); d['W']=W; d['bones']=np.array(b.bn); d=orient(d,b); del d['V']; np.savez_compressed(HERE+f'/work/{name}.npz',**d); print('Q',name,'tris',len(T),'parts',sorted(set(d['part'])))
    P=b.posed(t); return d
legs=~(b.W[:,b.group(('arm','hand','index','middle','ring','pinky','thumb','clavicle'))].sum(1)>.05); finish(me,Who+'_Trousers',keys=legs)
