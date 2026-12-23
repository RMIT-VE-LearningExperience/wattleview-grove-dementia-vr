"""collar3b.py: the collar part of shirt_finish.py again: the stand follows the neck (6-7 mm air), the ends meet the front corners, the front edge falls steeper. Reads the approved file, writes the *_c file."""
import sys
for d,src in(('men2_c','men2'),('gardener_c','gardener')):
    s=open(f'{src}/shirt_finish.py').read()
    def rep(a,b,n=1):
        global s
        assert s.count(a)==n,(d,a[:70],s.count(a)); s=s.replace(a,b)
    rep("A=np.vstack([X[C.g[idl]],X[C.ids('FL','nx')][1:]])","A=X[C.g[idl]]"); rep("D_=np.vstack([X[C.ids('FR','nx')][:-1],X[C.ids('FR','neck')]])","D_=X[C.ids('FR','neck')]")
    rep("hs=np.interp(abs(s_),[0,.6,1],[.025,.021,.0015] if polo else [.031,.026,.010])","hs=np.interp(abs(s_),[0,.6,.9,1],[.028,.025,.014,.008] if polo else [.032,.030,.024,.020])")
    rep("hf_=np.interp(abs(s_),[0,.35,.75,1],[.044,.045,.055,.070] if polo else [.046,.047,.056,.066])","hf_=np.interp(abs(s_),[0,.35,.75,1],[.043,.044,.054,.066] if polo else [.046,.047,.057,.068])")
    rep("rows=[c-Dv*.004]+[c+Dv*(hs*v)[:,None] for v in(.0,.33,.66,.95)]; rows[1:]=[clear(r,None,.0035) for r in rows[1:]]; top=rows[-1];",'''ph_=abs(np.arctan2(c[:,0],-(c[:,1]-.02))); r0_=np.hypot(c[:,0],c[:,1]-.02); ur=(c-np.array([0,.02,0]))*np.array([1,1,0])/r0_[:,None]
rt_=np.array([skinr(c[i,2]+hs[i]*.95,ph_[i]) for i in range(n+1)])+OV('AIR',.0065)+OV('OPN',.004)*smooth01(abs(s_),.6,1)
for _ in range(12): rt_[1:-1]=.5*rt_[1:-1]+.25*rt_[2:]+.25*rt_[:-2]
rt_=np.minimum(rt_,r0_+.002); rv=lambda v:np.array([0,.02,0])+ur*(r0_*(1-v)+rt_*v)[:,None]+zz*(c[:,2]+hs*v)[:,None]
rows=[c-Dv*.004]+[rv(v) for v in(.0,.33,.66,.95)]; top=rows[-1]; Dv=unit(rows[-1]-rows[-2]); O_=unit(ur-Dv*(ur*Dv).sum(1,keepdims=True));''')
    rep("dirv=unit(-zz+O_*(.55-.15*f_)*(1-.45*smooth01(abs(s_),.15,.45)*(1-smooth01(abs(s_),.6,.85)))[:,None]+np.stack([sx_*(1.05 if polo else .50)*fe,0*s_,0*s_],1))","dirv=unit(-zz+ur*(.55-.25*f_)+np.stack([sx_*OV('FE',.62 if polo else .50)*fe,0*s_,0*s_],1))")
    open(f'{d}/shirt_finish.py','w').write(s); print(d,'ok')
