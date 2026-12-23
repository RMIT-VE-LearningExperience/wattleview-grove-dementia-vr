import sys; sys.argv=['x','Saved/star16/pose_o.json','Saved/star15/photo_rest.json','/tmp/x.json']
s=open('motion/photo_fit.py').read().split('# ---- Enzo\'s neck: the head')[0].replace("__file__","'x'"); exec(s)
FI=json.load(open('Saved/star16/fit.json'))
out={}
for who in('Enzo_Q','Maria40_P'):
    V=g(P,who+'.Body'); F=orient(V,tri(who+'.Body')); F=F[(~arm)[F].all(1)]; out[who+'_V']=V; out[who+'_F']=F
XD=np.array(FI['PM_Dress'])/100; ld=isl('PM_Dress'); FD=orient(None,tri('PM_Dress')); out['dress_V']=XD; out['dress_top']=FD[(ld==np.argsort(-np.bincount(ld))[1])[FD].all(1)]; out['dress_skirt']=FD[(ld==np.argsort(-np.bincount(ld))[0])[FD].all(1)]
out['arm']=arm; np.savez('/path/to/CharacterDesign/Saved/star16/g.npz',**out)
# radii of the arms along the bones (cm)
J=dict(Enzo_Q=[(-1.1,-7.3,110.8),(-2.1,-15.5,137.4),(8.4,17.6,108.6)],Maria40_P=[(-28.4,6.1,116.2),(-32.7,-8.1,137.3),(-4.3,13,113.6)])
for who,(L,S_,H_) in J.items():
    V=out[who+'_V']*100
    for a,b,nm in((S_,L,'upper'),(L,H_,'fore')):
        a,b=np.array(a),np.array(b); u=((V-a)@(b-a))/((b-a)@(b-a)); d=np.linalg.norm(V-a-u[:,None]*(b-a),axis=1); print(who,nm,[(t,*np.percentile(d[(abs(u-t)<.05)&arm&(d<9)],[50,90]).round(1)) for t in(.2,.4,.6,.8,1.)])
# free space between the bodies at each height: her most +X surface, his most -X surface, for y slices
for z in(112,118,124,130,136):
    r=[]
    for y in(-18,-12,-6,0,6):
        m=XD*100; q=m[(abs(m[:,2]-z)<1.5)&(abs(m[:,1]-y)<1.5)]; t=out['Enzo_Q_V'][~arm]*100; e=t[(abs(t[:,2]-z)<1.5)&(abs(t[:,1]-y)<1.5)]; r.append((y,round(q[:,0].max(),1) if len(q) else None,round(e[:,0].min(),1) if len(e) else None))
    print(z,r)
