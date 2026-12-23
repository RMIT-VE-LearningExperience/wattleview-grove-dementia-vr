p='garments/posedrape.py'; s=open(p).read()
s=s.replace("def ease_out(",'''def evenweights(p,zmax,sk,r=.05,sig=.018,rows=8):
    """bone weights without steps below zmax (rest height): gaussian mean of the near points, the strongest 8 stay (Unreal keeps 8). The new weights go to the blend through NAME.w8 / .b8"""
    t=cKDTree(p.V); d,j=t.query(p.V,k=160,distance_upper_bound=r); ok=np.isfinite(d); i=np.nonzero(ok); K=csr_matrix((np.exp(-.5*(d[i]/sig)**2),(i[0],j[i])),shape=(len(p.V),)*2); K=diags(1/np.asarray(K.sum(1)).ravel())@K; W=p.W.toarray(); S=np.asarray(K@(K@W)); f=(1-sm(p.V[:,2],zmax-.05,zmax))[:,None]; W=W*(1-f)+S*f
    b=np.argsort(-W,1)[:,:rows]; w=np.take_along_axis(W,b,1); w/=w.sum(1,keepdims=True); N=np.zeros_like(W); np.put_along_axis(N,b,w,1); p.W=csr_matrix(N); p.w8,p.b8=w,b; print('Q even weights',(f>0).sum())
def ease_out(''',1)
s=s.replace("        if hasattr(T[n],'like'):","        if hasattr(T[n],'w8'): O[n+'.w8']=T[n].w8; O[n+'.b8']=np.array(sk.N)[T[n].b8]\n        if hasattr(T[n],'like'):",1); open(p,'w').write(s)
p='garments/drapeback.py'; s=open(p).read()
s=s.replace("    me.vertices.foreach_set('co'","""    if k+'.w8' in D.files:
        W,B=D[k+'.w8'],D[k+'.b8']; ob.vertex_groups.clear(); G={}
        for b in np.unique(B): G[b]=ob.vertex_groups.new(name=str(b))
        for i in range(len(W)):
            for w,b in zip(W[i],B[i]):
                if w>1e-4: G[b].add([i],float(w),'REPLACE')
    me.vertices.foreach_set('co'""",1); open(p,'w').write(s)
p='garments/drape_maria.py'; s=open(p).read()
s=s.replace("    m=big(ca); zn=","    evenweights(ca,.96,sk); m=big(ca); zn=",1)
s=s.replace("sleeve(ca,P,b,sk,.0025); R['Maria_Cardigan']=P","sleeve(ca,P,b,sk,.0025); R['Maria_Cardigan']=hem(ca,P,edge(ca.V[m]),EN('HH',.014))",1)
s=s.replace("def go(","""def edge(V):
    a=lambda q:np.degrees(np.arctan2(q[:,0]-c[0],q[:,1]-c[1])); c=V[V[:,2]<.95][:,:2].mean(0); q=V[V[:,2]<.95]; aq=a(q); A=np.arange(-180,180,8); z=np.array([np.percentile(q[abs((aq-k+180)%360-180)<8,2],2) for k in A]); z=(np.roll(z,1)+2*z+np.roll(z,-1))/4; print('Q hem edge',z.round(3)[::6]); return lambda P:np.interp(a(P),np.r_[A,180],np.r_[z,z[0]])
def go(""",1); open(p,'w').write(s)
