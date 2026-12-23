"""gloves.py: work gloves from the hand skin, with a wide cuff -> work/Enzo_Gloves.npz"""
import sys; from tailor import *
b=Body('enzo'); P=b.posed(1.); N=vnormals(P,b.F); me=Mesh(); M='M_glove'; Rm,Tm=b.mats(1.); q_=lambda n:Rm[b.ix[n]]@b.j(n)+Tm[b.ix[n]]; WL=[]; bodyF=b.d['BF']; UV=b.d['BUV']
def smoothV(X,F,it,w=.5): E=edges(F); A=lap(len(X),E); [X.__setitem__(slice(None),(1-w)*X+w*(A@X)) for _ in range(it)]; return X
for S,sg in(('l',1),('r',-1)):
    h,e=q_('hand_'+S),q_('lowerarm_'+S); ax=unit(e-h); near=(np.linalg.norm(P-h,axis=1)<.27)&(b.V[:,0]*sg>0)&(np.arange(len(P))<b.nb); aw=b.W[:,b.group(('arm','hand','index','middle','ring','pinky','thumb'))].sum(1)>.5; t=(P-h)@ax; sel=near&aw&(t<.020); fi=sel[bodyF].all(1); F=bodyF[fi]; us=np.unique(F); mp=-np.ones(len(P),int); mp[us]=np.arange(len(us)); f=mp[F]; X=P[us].copy(); n0=N[us]
    # weld points with the same place (uv seams)
    r=np.round(X/1e-5).astype(np.int64); _,first,g=np.unique(r,axis=0,return_index=True,return_inverse=True); g=g.ravel(); Xw=X[first]; fw=g[f]; ok=(fw[:,0]!=fw[:,1])&(fw[:,1]!=fw[:,2])&(fw[:,0]!=fw[:,2]); fw=fw[ok]; uf=UV[fi][ok]; _,ui=np.unique(np.sort(fw,1),axis=0,return_index=True); ui.sort(); fw=fw[ui]; uf=uf[ui]; nw=vnormals(Xw,fw); nw*=np.sign((nw*n0[first]).sum())
    tt=(Xw-h)@ax; Y=Xw+nw*(.0024+.0010*smooth01(tt,-.04,.0))[:,None]; Y=smoothV(Y,fw,5,.5); 
    # keep the glove off the skin
    for _ in range(3): d=((Y-Xw)*nw).sum(1); Y+=nw*np.clip(.0016-d,0,.004)[:,None]; Y=smoothV(Y,fw,1,.35)
    a3=np.linalg.norm(np.cross(Y[fw[:,1]]-Y[fw[:,0]],Y[fw[:,2]]-Y[fw[:,0]]),axis=1).sum(); a2=np.abs(cr2(uf[:,1]-uf[:,0],uf[:,2]-uf[:,0])).sum(); k=math.sqrt(a3/a2); n0_=me.n; me.add(Y,fw,uf*k,M,'hand')
    ids=us[first]; WL.append((n0_,len(Y),b.W[ids]))
    # cuff
    c0=h+ax*.004; u1=unit(np.cross(ax,[0,1.,0])); u2=np.cross(ax,u1); A_=np.arange(56)/56*2*np.pi; D=np.stack([np.cos(A_),np.sin(A_)],1); rows=[]; T=np.linspace(-.006,.074,15); prv=None; ring=[]
    allp=P[near&aw]; ta=(allp-h)@ax
    for k_,t_ in enumerate(T):
        s=allp[abs(ta-t_)<.006]; q=np.stack([(s-h)@u1,(s-h)@u2],1); c=(q.max(0)+q.min(0))/2; R=((q-c)@D.T).max(0); ring.append((c,R))
    cs=np.array([r[0] for r in ring]); Rs=np.array([r[1] for r in ring]); v=(T-T[0])/(T[-1]-T[0]); G=[]
    for k_,t_ in enumerate(T):
        gath=1+.0; off=.0042+.0135*smooth01(v[k_],.10,1.)**1.1+.0012*np.sin(9*A_+k_*.1)*np.exp(-((v[k_]-.12)/.12)**2)+.0022*np.sin(2*A_+1+sg)*v[k_]+.0012*np.sin(5*A_+k_*.25)*v[k_]; r=np.maximum(Rs[k_],Rs[2]*.98)+off; c=cs[k_]; G.append(h+ax*(t_+.0025*np.sin(A_+.7)*v[k_])+u1*(c[0]+r*D[:,0])[:,None]+u2*(c[1]+r*D[:,1])[:,None] if 0 else h+ax[None]*(t_+.0025*np.sin(A_+.7)*v[k_])[:,None]+u1*(c[0]+r*D[:,0])[:,None]+u2*(c[1]+r*D[:,1])[:,None])
    G=np.stack(G,1); O_=unit(G-(h+ax*((G-h)@ax)[...,None])); hth=.0011; s_=np.r_[0,np.cumsum(np.linalg.norm(np.roll(G[:,8],-1,0)-G[:,8],axis=1))]; full=np.concatenate([(G[:,:1]-O_[:,:1]*.0030-ax*.004),G+O_*hth,G[:,-1:]+ax*.0012,(G-O_*hth)[:,::-1]],1); vv=np.r_[0,np.cumsum(np.linalg.norm(np.diff(full,axis=1),axis=2).mean(0))]; n0_=me.n; me.grid(full,np.stack(np.broadcast_arrays(s_[:,None],vv[None]),-1),M,'cuff',closed=True)
    for j,o in((-2,0),(2,0),(3,-.002)): c=G[:,j]+O_[:,j]*(hth+.0005)+ax*o; me.grid(np.stack([c-ax*.0006,c+ax*.0006],1),np.stack([np.stack([s_,0*s_],1),np.stack([s_,0*s_+.0012],1)],1),'M_glove_stitch','stitch',closed=True)
    # three sewn lines on the back of the hand
    F_=['index','middle','ring']; kd=cKDTree(Y); back=None
    for fn in F_:
        a,b_=q_(f'{fn}_01_{S}'),q_(f'{fn}_metacarpal_{S}') if f'{fn}_metacarpal_{S}' in b.ix else h; dn=unit(q_('hand_'+S)-q_('middle_01_'+S)); acr=unit(q_('index_01_'+S)-q_('pinky_01_'+S)); no=unit(np.cross(dn,acr)); no*=np.sign(no@np.array([sg,0,0.])) ; line=a+(b_-a)*np.linspace(.12,.80,16)[:,None]; 
        nv=vnormals(Y,fw); nv*=np.sign((nv*nw).sum()); pt,nn,ff,_,_=nearest(line+no*.035,Y,fw,nv,.05); 
        if (ff<0).any(): print('Q line not found',S,fn); continue
        for _ in range(3): pt[1:-1]=.5*pt[1:-1]+.25*(pt[2:]+pt[:-2]); nn[1:-1]=.5*nn[1:-1]+.25*(nn[2:]+nn[:-2])
        nn=unit(nn); T_=unit(np.gradient(pt,axis=0)); W_=np.cross(nn,T_); prf=((-.0022,-.0004),(-.0008,.0010),(.0008,.0010),(.0022,-.0004)); sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pt,axis=0),axis=1))]; me.grid(np.stack([pt+W_*x+nn*y for x,y in prf],1),np.stack(np.broadcast_arrays(sl[:,None],np.arange(4)[None]*.0015),-1),M,'seam')
d=me.done(); W0=mainW(b,b.W); kd=cKDTree(P[:b.nb]); arm=np.where(b.W[:b.nb][:,b.group(('arm','hand','index','middle','ring','pinky','thumb'))].sum(1)>.5)[0]; kd=cKDTree(P[arm]); dd,j=kd.query(d['V'],6); w=1/(dd+.002)**2; w/=w.sum(1,keepdims=True); W=(b.W[arm][j]*w[...,None]).sum(1)
for a,n,w_ in WL: W[a:a+n]=w_
W=top4(W); d['R']=b.unskin(d['V'],W,1.); d['W']=W; d['bones']=np.array(b.bn); d=orient(d,b); del d['V']; np.savez_compressed(HERE+'/work/Enzo_Gloves.npz',**d); print('Q gloves tris',len(tris(d['F'])),'nan',np.isnan(d['R']).sum())
