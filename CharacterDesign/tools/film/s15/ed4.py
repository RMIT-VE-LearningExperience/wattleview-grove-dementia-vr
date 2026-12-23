p='garments/posedrape.py'; s=open(p).read()
s=s.replace("def ease_out(",'''def folds(V0,X,F,L,k=1.):
    """small tension folds of a snug shirt. L: (side +1 front / -1 back, (x,z) start, (x,z) end, height mm, half width mm) on the rest shape V0; the ridge fades to its end, a soft valley lies on each side"""
    N0=vnormals(V0,F); N=vnormals(X,F); h=np.zeros(len(X))
    for sd,a,b,mm,wd in L:
        a,b=np.array(a),np.array(b); u=b-a; l=np.linalg.norm(u); u=u/l; n=np.array([-u[1],u[0]]); q=V0[:,[0,2]]-a; s_=q@u/l; d=q@n-.10*l*np.sin(np.pi*np.clip(s_,0,1))*(.6 if a[0]>0 else -.6); w=wd/1000*(1+.5*np.clip(s_,0,1)); e=sm(s_,-.08,.12)*(1-sm(s_,.45,1.05)); f=sm(sd*N0[:,1],-.15,.25)
        h+=mm/1000*e*f*(np.exp(-.5*(d/w)**2)-.45*np.exp(-.5*((abs(d)-2.1*w)/w)**2))
    print('Q folds up to %.1f mm down to %.1f mm'%(h.max()*1000*k,h.min()*1000*k)); return X+N*(h*k)[:,None]
def ease_out(''',1); open(p,'w').write(s)
p='garments/drape_david.py'; s=open(p).read()
s=s.replace("def subm(","""FOLD=[(1,(-.172,1.318),(-.055,1.262),3.4,8),(1,(-.176,1.288),(-.075,1.196),3.0,8.5),(1,(-.178,1.250),(-.110,1.140),2.0,9),(1,(.172,1.322),(.045,1.285),3.8,8),(1,(.176,1.292),(.070,1.215),3.4,8.5),(1,(.180,1.256),(.095,1.160),2.6,9),
      (1,(-.172,1.112),(-.060,1.066),2.6,8),(1,(.176,1.128),(.050,1.070),3.0,8),(1,(.170,1.092),(.085,1.052),2.2,7.5),(-1,(-.150,1.118),(.060,1.132),2.8,8.5),(-1,(.165,1.155),(-.040,1.160),2.4,9),(-1,(-.165,1.085),(-.020,1.092),2.2,8),(-1,(-.172,1.310),(-.070,1.225),3.0,9),(-1,(.172,1.310),(.065,1.232),3.2,9)]
def subm(""",1)
s=s.replace("amt=EN('TA',.95)); stitch","amt=EN('TA',.95)); P[ids]=folds(po.V[ids],P[ids],F,FOLD,EN('FK',1.)); stitch",1); assert "FK" in s; open(p,'w').write(s)
