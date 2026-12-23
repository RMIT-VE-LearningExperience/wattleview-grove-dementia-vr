"""collar5.py: after collar4.py. (1) the under flap of the opening stays under the upper band: springs between the two layers at the end of the opening; (2) the collar leaf settles on the shoulder and the chest by its weight, with constant cloth length; (3) the cloth pattern goes round the front rim of the collar (no saw-tooth). Run once."""
for d in('men2_c','gardener_c'):
    s=open(f'{d}/shirt.py').read(); t=open(f'{d}/shirt_finish.py').read()
    def rep(s,a,b,n=1):
        assert s.count(a)==n,(d,a[:70],s.count(a)); return s.replace(a,b)
    s=rep(s,"clock=[0]\n","""clock=[0]
_q=np.where((C.pid==C.names.index('FR'))&(C.uv[:,0]>-.004)&(C.uv[:,1]<-slit+OV('SPH',.016))&(C.uv[:,1]>-slit-.001))[0]; _l=np.where(C.pid==C.names.index('FL'))[0]; _dd,_jj=cKDTree(C.uv[_l]).query(C.uv[_q]); C.springs=[(int(C.g[i]),int(C.g[_l[j]]),.0055,OV('SPK',SPK)) for i,j in zip(_q,_jj) if C.g[i]!=C.g[_l[j]]]; print('Q springs at the end of the opening',len(C.springs))
""")
    s=rep(s,"clock=[0]\n","SPK=400.; clock=[0]\n")
    if d=='gardener_c': s=rep(s,"OV('VD',.112)","OV('VD',.092)"); s=rep(s,"else .040); zk","else .036); zk")
    t=rep(t,"e=np.stack([P[i]+n[i]*h,r,P[i]-n[i]*h],1); me.grid(e,np.stack([U[i]]*3,1),mat,part)","e=np.stack([P[i]+n[i]*h,r,P[i]-n[i]*h],1); w_=np.array([o*h*1.6,0]); me.grid(e,np.stack([U[i],U[i]+w_,U[i]+2*w_],1),mat,part)")
    t=rep(t,"G[:,k0:]=.5*G[:,k0:]+.5*(G[::-1,k0:]*np.array([-1,1,1])); G[:,k0:]=clear(G[:,k0:],g*.8,.004)","""G[:,k0:]=.5*G[:,k0:]+.5*(G[::-1,k0:]*np.array([-1,1,1])); G[:,k0:]=clear(G[:,k0:],g*.8,.004)
_ln=np.linalg.norm(np.diff(G,axis=1),axis=2); _rp=smooth01(np.arange(G.shape[1]),k0,G.shape[1]-1)[None,:,None]; _g0=G.copy()
for it in range(int(OV('SET',36))): # the leaf settles by its weight; the cloth length from the fold to the edge stays
    G=G-zz*.0011*_rp; G[:,k0:]=clear(G[:,k0:],g*.62,.004)
    H_=G.copy(); H_[1:-1]=.6*G[1:-1]+.2*(G[2:]+G[:-2]); H_[:,1:-1]=.8*H_[:,1:-1]+.1*(H_[:,2:]+H_[:,:-2]); G[:,k0:]=H_[:,k0:]
    for j in range(k0,G.shape[1]): G[:,j]=G[:,j-1]+unit(G[:,j]-G[:,j-1])*_ln[:,j-1:j]
    G[:,k0:]=.5*G[:,k0:]+.5*(G[::-1,k0:]*np.array([-1,1,1]))
G[:,k0:]=clear(G[:,k0:],g*.6,.004); print('Q line leaf settled cm: edge down %.2f max %.2f'%((_g0-G)[:,-1,2].mean()*100,(_g0-G)[:,-1,2].max()*100))""")
    open(f'{d}/shirt.py','w').write(s); open(f'{d}/shirt_finish.py','w').write(t); print(d,'ok')
