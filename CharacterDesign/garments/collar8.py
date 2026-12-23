"""collar8.py: Enzo (shirt outside the trousers) gets the same check of the front layers in every 20 frames; David's belt stitch goes to the buckle"""
p='men2_c/shirt.py'; s=open(p).read()
a="C.run(100,fcols(40),damp=4,rself=.0052,nsub=30,mu=.05,g=22.); setpins(140,200.); C.run(40,fcols(140),damp=3,rself=.0052,nsub=30,mu=.05,g=lambda q:22. if q<25 else 9.8); C.fg=fg_real; C.run(40 if quick else 125,cols(180),damp=lambda q:2.5 if q<80 else 8,rself=.0052,nsub=30,mu=.14); np.savez(f,x=C.x)"
assert s.count(a)==1
b="""
    for q in range(40,140,20): setpins(q,200.); under(); C.run(20,fcols(q),damp=4,rself=.0052,nsub=30,mu=.05,g=22.,quiet=q<120)
    for q in range(140,180,20): setpins(q,200.); under(); C.run(20,fcols(q),damp=3,rself=.0052,nsub=30,mu=.05,g=22. if q<160 else 9.8,quiet=True)
    C.fg=fg_real
    for q in range(180,220 if quick else 300,20): setpins(q,200.); under(); C.run(20,cols(q),damp=2.5 if q<260 else 8,rself=.0052,nsub=30,mu=.14,quiet=q<200)
    under(); np.savez(f,x=C.x)"""
s=s.replace("setpins(40,200.); "+a,b.lstrip(' ')); assert a not in s
s=s.replace("C.thick[:]=.0034; \n    for","C.thick[:]=.0034\n    for"); open(p,'w').write(s); compile(s,p,'exec')
