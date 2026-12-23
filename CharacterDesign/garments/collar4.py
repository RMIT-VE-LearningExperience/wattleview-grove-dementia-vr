"""collar4.py: after collar3.py + collar3b.py (men2_c, gardener_c). The free top corners of the front opening (the last 1.5 cm past the collar ends) are held on the same neck line, and the front band is firmer (env PB), so that the opening stays flat and straight as on the reference photos. Run once."""
for d in('men2_c','gardener_c'):
    s=open(f'{d}/shirt.py').read()
    def rep(a,b,n=1):
        global s
        assert s.count(a)==n,(d,a[:70],s.count(a)); s=s.replace(a,b)
    rep("q=q[:i[0]] if len(i) else q; q[0,0]=0; return q","q[0,0]=0; i0=i[0] if len(i) else len(q)-1; return q[:i0],q[i0:]")
    rep("DL=design(); LD=","DL,DLX=design(); LD=")
    rep("c=resample(DL,239); return","c=np.vstack([resample(DL,239),resample(DLX,40)]); return")
    rep("Tn=np.linspace(0,1,9); NCs=","""_e=C.bd['FL','nx']; pinlist+=[(C.g[i],LB+cl(idl)[-1]+s,1) for i,s in list(zip(_e,cl(_e)))[1:]]; _e=C.bd['FR','nx']; _r=cl(_e); pinlist+=[(C.g[i],LB+cl(idl)[-1]+_r[-1]-s,-1) for i,s in list(zip(_e,_r))[:-1]]
Tn=np.linspace(0,1,9); NCs=""")
    rep("OV('PB',9)","OV('PB',28)")
    open(f'{d}/shirt.py','w').write(s); print(d,'ok')
