import sys; sys.argv=['x','/tmp/s15/pose.json','Saved/star15/photo_rest.json','/tmp/x.json']
s=open('motion/photo_fit.py').read().split('# ---- Enzo\'s neck: the head')[0].replace("__file__","'x'"); exec(s)
FI=json.load(open('/tmp/s15/fit.json')); Z=np.array(FI['PE_Shirt'])/100; X=np.array(FI['PM_Dress'])/100; F=tri('PM_Dress'); l=isl('PM_Dress'); print('dress islands',np.sort(np.bincount(l))[::-1][:6]); top=l==np.argsort(-np.bincount(l))[1]
B=g(P,'Enzo_Q.Body'); at=AT[cKDTree(B).query(Z)[1]]; 
MV=g(P,'Maria40_P.Body'); MF=orient(MV,tri('Maria40_P.Body')); tr=~arm; MF=MF[tr[MF].all(1)]
DF=orient(None,F[top[F].all(1)])
for nm,V_,F_ in(('dress',X,DF),('trunk',MV,MF)):
    for wn,q in(('shirt',Z),('enzo skin',B)):
        near=np.linalg.norm(q-np.array([.0,0,1.22]),axis=1)<.35; pt,nn,f,bc,sd=nearest(q[near],V_,F_,rad=.10); i=(f>=0)&(sd<0); p=q[near][i]; print(nm,wn,'inside',i.sum(),'deepest mm',(sd[i].min()*1e3 if i.any() else 0),'box',(p.min(0)*100).round(1) if i.any() else '',(p.max(0)*100).round(1) if i.any() else '')
        if i.any(): n_=(V_[F_[f[i],1]]-V_[F_[f[i],0]]); N_=vnormals(V_,F_)[F_[f[i],0]]; print('  mean out normal',N_.mean(0).round(2),'percentiles',np.percentile(-sd[i]*1e3,[50,80,95]).round(1))
