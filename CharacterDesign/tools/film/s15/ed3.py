p='motion/perf5.py'; s=open(p).read()
a="dict(spine_01=15,spine_02=11,spine_03=0,spine_04=-4,spine_05=-4.5)"; assert a in s
s=s.replace(a,"dict(spine_01=W_('B1',7),spine_02=W_('B2',7),spine_03=W_('B3',3),spine_04=W_('B4',-1),spine_05=W_('B5',-2))"); s=s.replace("X.hands(r,rest,curl=9.,close=1.5)","X.hands(r,rest,curl=W_('CU',17),close=W_('CL',4))")
s=s.replace("def main(name='Maria1'):","W_=lambda k,v:float(os.environ.get(k,v))\ndef main(name='Maria1'):"); open(p,'w').write(s)
p='motion/perf9.py'; s=open(p).read(); a="('r',TR,(.40,.88,.0),(-.72,.25,.62),(-.62,-.25,-.75))"; assert a in s
s=s.replace(a,"('r',TR,(.40,.88,.0),(-.72,.25,.62),(-.86,-.12,-.50))"); open(p,'w').write(s)
p='garments/posedrape.py'; s=open(p).read()
s=s.replace("smooth=1,noise=.01,pre=None):","smooth=1,noise=.01,pre=None,post=None):").replace("    P=p.pose(M(T0)); P[ids]=X; oth=","    if post is not None: X=post(X,F)\n    P=p.pose(M(T0)); P[ids]=X; oth=",1)
s=s.replace("def big(p,mats=None):",'''def ease_out(X,F,spots,n=30,push=.002):
    """takes sharp corners and crushed folds out of the posed cloth round the spots [(point, radius)]; a small push along the normal keeps the volume"""
    w=np.zeros(len(X))
    for c,r in spots: w=np.maximum(w,1-sm(np.linalg.norm(X-c,axis=1),.55*r,r))
    Y=relax(X,F,w,n); N=vnormals(Y,F); print('Q ease_out: %d points, max %.1f mm'%((w>.05).sum(),np.linalg.norm(Y-X,axis=1).max()*1000)); return Y+N*(push*w)[:,None]
def hem(p,P,ed,h=.012,h2=.045):
    """the lowest h metres of a free edge (and the button on it) go straight on from the cloth above: no curl, no teeth. ed(V) = height of the edge in the rest shape at each point"""
    z=p.V[:,2]-ed(p.V); i=np.nonzero(z<h)[0]; a=np.nonzero((z>=h)&(z<h2))[0]; w=(1-sm(z[i],.6*h,h))[:,None]; Q=carry(p.V[i],p.V[a],P[a],sig=.02,k=48); P[i]=P[i]*(1-w)+Q*w
    for k in np.unique(p.isl[i]):
        q=np.nonzero(p.isl==k)[0]
        if np.ptp(p.V[q],axis=0).max()<.035: P[q]=rigid(p.V[q],carry(p.V[q],p.V[a],P[a],sig=.02,k=48))
    print('Q hem %d points'%len(i)); return P
def big(p,mats=None):''',1); open(p,'w').write(s)
p='garments/drape_garden.py'; s=open(p).read()
s=s.replace("smooth=int(EN('PN',4))); sleeve(st,P,b,sk)","smooth=int(EN('PN',4)),post=lambda X,F:ease_out(X,F,spots,int(EN('EO',30)),EN('EP',.003))); sleeve(st,P,b,sk)")
s=s.replace("soft=soften(b,sk)\n","soft=soften(b,sk); J=sk.mats(1.); jp=lambda n:np.asarray(J[sk.ix[n]][:,:3]@ref[n]+J[sk.ix[n]][:,3]); spots=[(jp('upperarm_'+k)+np.array([0,0,dz]),r) for k in 'lr' for dz,r in((.03,.12),(-.09,.09))]\n"); assert 'spots=' in s; open(p,'w').write(s)
