import numpy as np,json
from scipy.spatial import cKDTree
b=open(__import__('sys').argv[1]+'.raw','rb').read(); nv,ns=np.frombuffer(b,'<u4',2)
P=np.frombuffer(b,'<f4',nv*3,0x39).reshape(-1,3)
def at(name,dt,n,k=1):
    p=b.rfind(name.encode()+b'\0'); p+=len(name)+1+4*7; return np.frombuffer(b,dt,n*k,p)
C=at('vertexcount','<i4',ns); G=at('groom_guide','<i4',ns); GI=at('groom_group_id','<i4',ns); W=at('groom_width','<f4',nv)
print(nv,ns,C.sum(),np.unique(C)[:9],'guides',(G==1).sum(),'groups',np.unique(GI),'w',W.min(),W.max(),P.min(0),P.max(0))
k=G!=1; st=np.r_[0,np.cumsum(C)][:-1]; M=24; out=np.empty((k.sum(),M,3),np.float32); q=0
for c in np.unique(C):
    j=np.nonzero(k&(C==c))[0]; X=P[st[j][:,None]+np.arange(c)]; ix=np.linspace(0,c-1,M); lo=np.minimum(ix.astype(int),c-2); g=(ix-lo)[None,:,None]; out[q:q+len(j)]=X[:,lo]*(1-g)+X[:,lo+1]*g; q+=len(j)
P=out; np.save(__import__('sys').argv[1]+'.npy',P)
r=P[:,0]; F=np.array(json.load(open('/path/to/CharacterDesign/garments/hair/data/Enzo_F5.verts.json')),float).reshape(-1,3)[:24049]
print('roots',r.min(0),r.max(0),'face',F.min(0),F.max(0)); L=np.linalg.norm(np.diff(P,axis=1),axis=2).sum(1); print('len q',np.quantile(L,[0,.1,.5,.9,1]).round(1))
