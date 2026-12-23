"""collar6.py: after collar5.py. (1) layer order: before the self collision starts, the under flap (wearer's right) is put behind the upper band (men's shirt: left over right); (2) the leaf settles down at the back and the sides, but towards the chest at the front, so that the tips keep their spread. Run once."""
for d in('men2_c','gardener_c'):
    s=open(f'{d}/shirt.py').read(); t=open(f'{d}/shirt_finish.py').read()
    def rep(s,a,b,n=1):
        assert s.count(a)==n,(d,a[:70],s.count(a)); return s.replace(a,b)
    s=rep(s,"SPK=400.; clock=[0]\n","""SPK=400.; clock=[0]
def under(): # the under flap goes 5 mm behind the upper band
    x=C.x; fl=C.F[C.fp==C.names.index('FL')]; q_=np.unique(C.g[(C.pid==C.names.index('FR'))&(C.uv[:,0]>-e+.002)&(C.uv[:,1]>-slit-.02)&(C.uv[:,1]<0)]); N_=vnormals(x,fl); pin=np.isin(q_,list(C.pins)); q_=q_[~pin]
    pt,nn,f_,bc,sd=nearest(x[q_],x,fl,N_,.05); inn=(bc.min(1)>.001)|(sd>-.05); m_=(f_>=0)&(sd>-.005)&(np.linalg.norm(x[q_]-pt,axis=1)<abs(sd)+.004); x[q_[m_]]-=nn[m_]*(sd[m_]+.005)[:,None]; C.v[q_[m_]]=0; print('Q under flap: points put behind',int(m_.sum()),'of',len(q_))
""")
    n0=s.count("setpins(28,60.);"); assert n0==2; s=s.replace("setpins(28,60.);","under(); setpins(28,60.);"); n0=s.count("C.thick[:]=.0034;"); assert n0==2; s=s.replace("C.thick[:]=.0034;","under(); C.thick[:]=.0034;")
    if d=='gardener_c': s=rep(s,"OV('VD',.092)","OV('VD',.118)")
    else: s=rep(s,"OV('VD',.056)","OV('VD',.070)")
    t=rep(t,"G=G-zz*.0011*_rp;","_fr=smooth01(abs(s_),.38,.62)[:,None,None]; G=G-(zz*(1-_fr)+ur[:,None]*_fr*.8)*.0011*_rp;"); t=rep(t,"OV('SET',36)","OV('SET',18)")
    open(f'{d}/shirt.py','w').write(s); open(f'{d}/shirt_finish.py','w').write(t); print(d,'ok')
