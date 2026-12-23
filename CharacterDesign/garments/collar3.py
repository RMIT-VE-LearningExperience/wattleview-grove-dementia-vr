"""collar3.py: edits men2_c/shirt.py + gardener_c/shirt.py : a neck line that follows the neck (designed in the arms-down pose), a neck size that fits it, and front corners that stay together. Run once on fresh copies."""
import shutil
for d,src in(('men2_c','men2'),('gardener_c','gardener')):
    s=open(f'{src}/shirt.py').read()
    def rep(a,b,n=1):
        global s
        assert s.count(a)==n,(d,a[:60],s.count(a)); s=s.replace(a,b)
    # 1 design line, before the pattern
    rep("slit=nd+(.046 if polo else .118)",'''V1_=b.posed(1.); nk_=b.W[:,b.group(('arm','hand'))].sum(1)<.3
def skinr(z,ph,_c={}): # radius of the neck skin round (0,.02) at height z and angle ph (0 = front), left and right together
    q=(round(float(z),4),round(float(ph),3))
    if q not in _c:
        for w_ in(.10,.16,.25,.4):
            m_=(abs(V1_[:,2]-z)<.007)&nk_; p=V1_[m_]; a=abs(np.arctan2(p[:,0],-(p[:,1]-.02))); r=np.hypot(p[:,0],p[:,1]-.02); t_=(abs(a-ph)<w_)&(r<.15)
            if t_.sum()>3: _c[q]=float(np.percentile(r[t_],70)); break
        else: _c[q]=.12
    return _c[q]
XC=OV('XC',.030 if polo else .040); zk=k*OV('ZK',1.); DG=np.array([(180,1.590),(150,1.606),(120,1.620),(90,1.606),(60,1.583),(42,1.563),(20,1.545),(0,1.535)])
def design(m=200):
    ph=np.radians(np.linspace(180,2,m)); z=np.interp(np.degrees(ph)[::-1],DG[::-1,0],DG[::-1,1])[::-1]*zk+OV('DZ',0.); 
    for _ in range(60): z[1:-1]=.5*z[1:-1]+.25*z[2:]+.25*z[:-2]
    r=np.array([skinr(z_,p_) for z_,p_ in zip(z,ph)])
    for _ in range(90): r[1:-1]=.5*r[1:-1]+.25*r[2:]+.25*r[:-2]
    r=r+.0075; q=np.stack([r*np.sin(ph),.02-r*np.cos(ph),z],1); i=np.where((ph<1.3)&(q[:,0]<XC))[0]; q=q[:i[0]] if len(i) else q; q[0,0]=0; return q
DL=design(); LD=np.linalg.norm(np.diff(DL,axis=0),axis=1).sum(); print('Q design neck line: half length cm %.1f corner'%(LD*100),(DL[-1]*100).round(1),'side',(DL[np.argmax(DL[:,0])]*100).round(1),'radius cm',(np.hypot(DL[::25,0],DL[::25,1]-.02)*100).round(1))
_nf=lambda q:plen(bez((nw*q,0),(nw*q-.004,-.050*q),(nw*q*.55,-nd*q),(0,-nd*q),30))+plen(bez((nw*q,0),(nw*q-.012*q,-.014*q),(nw*q*.5,-nb_*q),(0,-nb_*q),20)); _q=[_nf(q) for q in np.linspace(.5,1.3,161)]; _s=float(np.interp(LD*1.004,_q,np.linspace(.5,1.3,161))); print('Q neck pattern scale %.3f'%_s); nw*=_s; nd*=_s; nb_*=_s
slit=nd+(OV('VD',.056) if polo else OV('VD',.112))''')
    # 2 the pins follow the design line
    a=s.index("    c=CubicSpline(np.arange(len(cp)),cp)"); e=s.index("def frompat("); s=s[:a]+'''    i5=b.ix['spine_05']; R0,T0_=b.mats(1.); R_,T_=b.mats(t); c=resample(DL,239); return ((c-T0_[i5])@R0[i5])@R_[i5].T+T_[i5]
'''+s[e:]
    rep("[0,LB+.05,LB+.12],[1,1,.35]","[0,LB+.05,LB+.12],[1,1,1]")
    open(f'{d}/shirt.py','w').write(s); print(d,'ok')
