import sys; sys.path.insert(0,'motion'); from poke import *; from PIL import Image
w=json.load(open('/tmp/star3/w_Cardigan.json')); uv=json.load(open('/tmp/star3/uv_Maria82.json')); M=np.array(Image.open(sys.argv[1]).convert('L'))
D=json.load(open('/tmp/star3/po_2.json')); T=np.array(D['Face']['T']); vis=np.zeros(len(D['Face']['V']),bool); VU={}
for t,u in zip(T,uv):
    if len(u)==3:
        for v,(a,b) in zip(t,u): vis[v]|=M[int(np.clip(b,0,.9999)*1024),int(np.clip(a,0,.9999)*1024)]>127
sel=None; R=[]
for i in (2,0,1,3,4,5):
    s,up,dn,F,C,_,_=state('/tmp/star3/po_%d.json'%i,w,sel); sel=s; ov=np.isfinite(dn)&~np.isfinite(up); un=np.isfinite(up)&~np.isfinite(dn); free=~np.isfinite(up)&~np.isfinite(dn); R.append((ov,un,free)); print(i,'over',ov.sum(),'visible over',(ov&vis[s]).sum(),'free',free.sum(),'free but hidden',(free&~vis[s]).sum(),'depth %.2f'%(dn[ov&vis[s]].max() if (ov&vis[s]).any() else 0))
ov=np.any([r[0] for r in R],0); fr=np.any([r[2] for r in R],0); print('over in one',ov.sum(),'also free in another',(ov&fr).sum()); np.savez('/tmp/star3/pk.npz',sel=sel,ov=np.array([r[0] for r in R]),un=np.array([r[1] for r in R]),fr=np.array([r[2] for r in R]),vis=vis)
