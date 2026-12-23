"""finish10.py: men2_c and gardener_c: iron() takes away sharp folds of the simulated cloth (sleeves, sides); the chest pocket gets edges that lie on the shirt and a stitch line that follows its form"""
IR='''
def iron(x,lim=62.,it=60): # folds sharper than lim degrees become round; the front band, neck, waist and cuffs stay as they are
    x=x.copy(); T=C.F; e=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); fi=np.tile(np.arange(len(T)),3); k_=e[:,0]*C.n+e[:,1]; o=np.argsort(k_); s_=k_[o]; p_=np.where(s_[1:]==s_[:-1])[0]; a_,b_=fi[o[p_]],fi[o[p_+1]]; ed=e[o[p_]]
    nm=np.array(C.names)[C.pid]; u=C.uv; okp=np.zeros(C.n); sl=np.isin(nm,['SL','SR']); g_ok=np.where(sl,(u[:,1]>-SLn+.030),np.isin(nm,['FL','FR','BK'])&((abs(u[:,0])>.10)|(nm=='BK'))&(u[:,1]<-.13)&((u[:,1]>Hf[0,1]+.05)|~np.bool_(tuck))); bad=np.zeros(C.n,bool); bad[C.g[~g_ok]]=True; okp=(~bad).astype(float)
    A=lap(C.n,C.E); fb=b.F; Vb=b.posed(1.); Nb=vnormals(Vb,fb); m0=None
    for q in range(it):
        N=unit(np.cross(x[T[:,1]]-x[T[:,0]],x[T[:,2]]-x[T[:,0]])); ang=np.degrees(np.arccos(np.clip((N[a_]*N[b_]).sum(1),-1,1))); h_=ang>lim; w=np.zeros(C.n); w[ed[h_].ravel()]=1; w*=okp
        if q==0: m0=int(w.sum())
        if w.sum()<1: break
        for _ in range(3): w=np.maximum(w,.8*(A@w))
        w=np.clip(w*1.4,0,1)*okp
        for _ in range(2): x=x+(.6*w)[:,None]*((A@x)-x)
        i_=np.where(w>.02)[0]; pt,nn,f_,_,sd=nearest(x[i_],Vb,fb,Nb,.03); mm=(f_>=0)&(sd<.0035)&(sd>-.02); x[i_[mm]]+=nn[mm]*(.0035-sd[mm])[:,None]
    print('Q line ironed: sharp points',m0,'->',int(w.sum()),'steps',q+1,'moved cm max %.2f'%(np.linalg.norm(x-C.x,axis=1).max()*100)); return x
if OV('IRON',1): C.x=iron(C.x)
'''
PK='''    x0,x1,yt,yl=.045,.152,-.205,-.330; a_=np.r_[0,.018,np.linspace(.07,.93,17),.982,1]; bb_=np.r_[0,np.linspace(.05,.95,19),.982,1]; xs=x0+(x1-x0)*a_; bot=yl-.016*(1-abs(2*a_-1)); q=np.stack([np.stack([xs,yt+(bot-yt)*v],1) for v in bb_],1); ns=q.shape[:2]
    P0,Nq=C.at('FL',q.reshape(-1,2),0.); P0=P0.reshape(*ns,3); Nq=Nq.reshape(*ns,3); P=P0+Nq*.0021
    for _ in range(6):
        P[1:-1]=.5*P[1:-1]+.25*P[2:]+.25*P[:-2]; P[:,1:-1]=.5*P[:,1:-1]+.25*P[:,2:]+.25*P[:,:-2]; h_=((P-P0)*Nq).sum(-1); P=P+Nq*np.maximum(.0018-h_,0)[...,None]
    for i_,j_,o_ in((0,slice(None),.0006),(-1,slice(None),.0006),(slice(None),-1,.0006)): P[i_,j_]=P0[i_,j_]+Nq[i_,j_]*o_
    slab(P,q,.0011,MT,'pocket'); sl_=.0045; xm=(x0+x1)/2; top_=yt-.002
    from scipy.interpolate import RegularGridInterpolator as RG
    pf=RG((a_,bb_),P); nf=RG((a_,bb_),Nq)
    def pst(pts): # a stitch that lies on the pocket itself
        c_=resample(np.asarray(pts,float),max(4,round(plen(np.asarray(pts,float))/.004))); n_=dirn(c_); s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c_,axis=0),axis=1))]; r_=[]
        for sg_ in(-.5,.5): g_=c_+n_*.0009*sg_; aa=np.clip((g_[:,0]-x0)/(x1-x0),0,1); vv=np.clip((g_[:,1]-yt)/(yl-.016*(1-abs(2*aa-1))-yt),0,1); k_=np.stack([aa,vv],1); r_.append(pf(k_)+unit(nf(k_))*.0010)
        me.grid(np.stack(r_,1),np.stack([np.stack([s_,0*s_],1),np.stack([s_,0*s_+.0009],1)],1),ST,'stitch')
    for pts in([(x0+sl_,top_),(x0+sl_,yl+.0032)],[(x0+sl_,yl+.0032),(xm,yl-.016+.0047)],[(xm,yl-.016+.0047),(x1-sl_,yl+.0032)],[(x1-sl_,yl+.0032),(x1-sl_,top_)],[(x0+.003,yt-.021),(x1-.003,yt-.021)]): pst(pts)
'''
for d in('men2_c','gardener_c'):
    p=d+'/shirt.py'; s=open(p).read(); a='C.surf(smooth=3 if polo else 1)'; assert s.count(a)==1 and 'def iron' not in s; s=s.replace(a,IR.strip('\n')+'\n'+a); open(p,'w').write(s); compile(s,p,'exec')
    p=d+'/shirt_finish.py'; L=open(p).read().split('\n'); i=[k for k,l in enumerate(L) if l.startswith('    x0,x1,yt,yl=')]; assert len(i)==1; i=i[0]; assert L[i+1].startswith("    slab(P,q,.0016,MT,'pocket')"); print(d,L[i][:60]); L[i:i+2]=PK.rstrip('\n').split('\n'); s='\n'.join(L); open(p,'w').write(s); compile(s,p,'exec')
