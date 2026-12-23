"""collar7.py: after collar6.py. The layer order of the opening is checked again during the whole simulation (each 20 frames) and at the end. Run once."""
import re
for d in('men2_c','gardener_c'):
    s=open(f'{d}/shirt.py').read(); s=re.sub(r"np\.savez\('/tmp/star3/col/u%d\.npz'.*?f=f_\); ","",s)
    a=s.index("elif tuck:\n"); b=s.index("\nelse:\n",a)
    s=s[:a]+"""elif tuck:
    setpins(0,15.); C.run(28,cols(0),g=0,damp=25,rself=0,nsub=30); setpins(28,60.); under(); C.run(12,cols(28),g=4,damp=12,rself=.0045,nsub=24); C.thick[:]=.0034
    for q in range(40,140,20): setpins(q,200.); under(); C.run(20,cols(q),damp=4,rself=.0052,nsub=30,mu=.05,g=12.,quiet=q<120)
    for q in range(140,180,20): setpins(q,200.); under(); C.run(20,cols(q),damp=3,rself=.0052,nsub=30,mu=.08,quiet=True)
    for q in range(180,220 if quick else 300,20): setpins(q,200.); under(); C.run(20,cols(q),damp=2.5 if q<260 else 8,rself=.0052,nsub=30,mu=.14,quiet=q<200)
    under(); np.savez(f,x=C.x)"""+s[b:]
    open(f'{d}/shirt.py','w').write(s)
s=open('men2_c/shirt_finish.py').read(); assert s.count("[-nd-.020]")==1; open('men2_c/shirt_finish.py','w').write(s.replace("[-nd-.020]","[-nd-.027]")); print('ok')
