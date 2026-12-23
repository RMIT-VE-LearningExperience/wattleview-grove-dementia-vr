"""badge.py [WHO=david]: flat neck lanyard under the collar, clip and blank white card, laid on the finished polo -> work/David_Badge.npz"""
import sys; WHO=sys.argv[1] if len(sys.argv)>1 else 'david'; sys.argv=['shirt.py',WHO,'nosim']; import os
s=open(os.path.dirname(os.path.abspath(__file__))+'/shirt.py').read(); exec(s[:s.index("exec(open(HERE+'/shirt_finish")])
sys.stdout.flush(); X=C.X; V1=b.posed(1.); N1=vnormals(V1,b.F); me=Mesh(); zc=1.262*k; W_=.0050
def push(p,d,it=1):
    p=p.copy()
    for V,F,N,d_ in((V1,b.F,N1,.003),(X,C.F,C.N,d)): pt,n,f,_,sd=nearest(p,V,F,N,.05); m_=(f>=0)&(sd<d_)&(sd>-.03); p[m_]+=(n*(d_-sd)[:,None])[m_]
    return p
ray=lambda x,z:X[C.F].mean(1)[np.argmin(np.hypot(X[C.F].mean(1)[:,0]-x,X[C.F].mean(1)[:,2]-z)+(X[C.F].mean(1)[:,1]>0)*9)]
SM=np.array([1,1,1.])
low=ray(0,zc); low[0]=0; low[1]-=.006; back=np.array([0,.086,1.584*k]); sh=np.array([.094*k**.5,.022,1.60*k]); fr=np.array([.076,-.075,1.50*k])
P=np.vstack([bez(back,back+[.045,0,.004],sh+[0,.035,0],sh,16)[:-1],bez(sh,sh+[0,-.035,-.004],fr+[.006,.01,.03],fr,14)[:-1],np.linspace(fr,low+[.004,0,0],26)]); P=resample(P,44); fix=np.zeros(len(P),bool); fix[[0,-1]]=True; i_=np.argmin(np.linalg.norm(P-sh,axis=1))
def lay(P,sg):   # the pose is not symmetric: each half of the ribbon is laid on its own side
    P=P*np.array([sg,1,1])
    for it in range(160): Q=P.copy(); Q[1:-1]=.4*P[1:-1]+.3*(P[2:]+P[:-2]); Q[i_,0]=sg*sh[0]; Q=push(Q,.0017); Q[-1]=P[-1]; Q[0,0]=0; P=Q
    return P
PL,PR=lay(P,1),lay(P,-1); P=PL
def ribbon(P,sg):
    T_=unit(np.gradient(P,axis=0)); pt,n,f,_,sd=nearest(P,X,C.F,C.N,.06); n=np.where((f>=0)[:,None],n,[0,-1,0]); 
    for _ in range(12): n[1:-1]=unit(.5*n[1:-1]+.25*n[2:]+.25*n[:-2])
    w=np.linspace(0,1,len(P))[:,None]; w=smooth01(w,.8,1); n=unit(n*(1-w)+w*np.array([sg*-.35,-1,0])); S_=unit(np.cross(T_,n)); n=np.cross(S_,T_); t=.0005; W2=W_*(1-.25*w); G=np.stack([P-S_*W2-n*t,P-S_*W2+n*t,P+S_*W2+n*t,P+S_*W2-n*t,P-S_*W2-n*t],1); s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; me.grid(G,np.stack(np.broadcast_arrays(s_[:,None],np.array([0,.001,.011,.012,.022])[None]),-1),'M_lanyard','lanyard')
PL,PR=PL[PL[:,1]<.004],PR[PR[:,1]<.004]   # behind this the collar covers the ribbon: leave it out
ribbon(PL,1); ribbon(PR,-1)
# clip and card hang from the end of the ribbon and rest on the cloth
def box(c,ax,ay,az,sx_,sy,sz,mat,part,r=0.,seg=4):
    q=[]; 
    for cx,cy,a0_ in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)): 
        for a in np.linspace(0,90,seg) if r>0 else [45]: a=math.radians(a0_+a); q.append((cx*(sx_/2-r)+r*math.cos(a),cy*(sy/2-r)+r*math.sin(a)))
    q=np.array(q); m_=len(q); b_=min(.00025,sz/4); f=lambda s,z:c+ (q*s)[:,:1]*ax+(q*s)[:,1:]*ay+az*z; G=np.stack([f(1-2*b_/sx_,-sz/2),f(1,-sz/2+b_),f(1,sz/2-b_),f(1-2*b_/sx_,sz/2)],1); uv=np.concatenate([q,q[:1]]); me.grid(G,np.stack([uv]*4,1),mat,part,closed=True)
    for g_,fl in((0,1),(3,0)): F_=np.array([(0,i,i+1) for i in range(1,m_-1)]); me.add(G[:,g_],F_[:,::-1] if fl else F_,q,mat,part)
H_=.086; Wd=.055; top=P[-1]*np.array([0,1,1]); zz_=np.linspace(top[2]-.030,top[2]-.030-H_,7); ys=np.array([ray(x,z)[1] for z in zz_ for x in(-.024,0,.024)]).reshape(7,3); line=np.polyfit(zz_,ys.min(1),1); off_=(np.polyval(line,zz_)-ys.min(1)).max(); ay=unit(np.array([0,line[0],1.])); az=unit(np.cross([1.,0,0],ay)); az=az if az[1]<0 else -az; ax=np.cross(ay,az); base=np.array([0,np.polyval(line,zz_[0])-off_-.0030,zz_[0]])
at=lambda x,y,z:base+ax*x+ay*y+az*z
if ax[0]<0: ax=-ax
yaw=math.radians(4); ax,az=ax*math.cos(yaw)+az*math.sin(yaw),az*math.cos(yaw)-ax*math.sin(yaw)
box(at(0,-H_/2,0),ax,ay,az,Wd,H_,.0011,'M_badge_card','card',r=.0032,seg=4)
box(at(0,-.0285,.00065),ax,ay,az,.022,.028,.0003,'M_badge_photo','photo',r=.0008,seg=3)
nt=np.load(HERE+'/work/David_name.npz'); nq=nt['V']; nq=nq*min(1,.050/np.ptp(nq[:,0])); fl_=np.dot(np.cross(ax,ay),az)<0; me.add(np.array([at(x,y-.0600,.00085) for x,y in nq]),nt['F'][:,::-1] if fl_ else nt['F'],nq,'M_badge_line','name')   # the name in 48 point letters
box(at(0,-.0075,.0007),ax,ay,az,.014,.0030,.0004,'M_badge_line','slot',r=.0014,seg=4)
cl=lambda y,z:at(0,y,z); box(cl(.0050,.0016),ax,ay,az,.0075,.024,.0022,'M_badge_clip','clip',r=.0014); box(cl(.0125,.0030),ax,ay,az,.0050,.010,.0014,'M_badge_clip','clip',r=.0012); 
t_=top+np.array([0,-.0004,.001]); box(t_,ax,ay,az,.0125,.0100,.0040,'M_badge_clip','clip',r=.0010); an=np.linspace(0,2*math.pi,13); m0=(t_+cl(.017,.0016))/2; r_=max(np.linalg.norm(t_-cl(.017,.0016))/2-.002,.004); tube(me,m0+np.cos(an)[:,None]*ax*.0042+np.sin(an)[:,None]*ay*r_,.0007,'M_badge_clip','clip',k=6,close=False)
# weights: the ribbon follows the polo; low down it goes over to spine_04, and the card and the clip are rigid on spine_04
d=me.done(); Wc=cloth_weights(b,X,1.,edges(C.F),20,mask=~hand); kd=cKDTree(X); dd,j=kd.query(d['V'],4); w=1/(dd+.0008)**2; w/=w.sum(1,keepdims=True); W=(Wc[j]*w[...,None]).sum(1)
z=d['V'][:,2]; w=1-smooth01(z,top[2]+.02,top[2]+.17); w[d['part']!='lanyard']=1; r4=np.zeros(W.shape[1]); r4[b.ix['spine_04']]=1; W=top4(W*(1-w)[:,None]+r4*w[:,None])
d['R']=b.unskin(d['V'],W,1.); d['W']=W; d['bones']=np.array(b.bn); d=orient(d,b); del d['V']; n_=WHO.capitalize()+'_Badge'; np.savez_compressed(HERE+f'/work/{n_}.npz',**d); print('Q',n_,'tris',len(tris(d['F'])))
