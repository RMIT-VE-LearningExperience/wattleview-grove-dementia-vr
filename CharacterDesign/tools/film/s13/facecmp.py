import json,numpy as np,sys
A=np.array(json.load(open('/tmp/star3/c0.json'))['Face']); m=A[:,2]>A[:,2].max()-20
for t in sys.argv[1:]:
    B=np.array(json.load(open('/tmp/star3/%s.json'%t))['Face']); a,b=A[m],B[m]; a0,b0=a-a.mean(0),b-b.mean(0); U,S,Vt=np.linalg.svd(a0.T@b0); D=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]); R=U@D@Vt; s=(S*np.diag(D)).sum()/(a0**2).sum(); r=s*a0@R-b0; e=np.linalg.norm(r,axis=1)
    i=e.argsort()[-5:]; ang=np.degrees(np.arccos((np.trace(R)-1)/2)); print(t,'head scale %.4f turn %.2f deg rest error cm mean %.3f p95 %.3f max %.3f'%(s,ang,e.mean(),np.percentile(e,95),e.max()),'worst at',a[i][:2].round(1).tolist())
