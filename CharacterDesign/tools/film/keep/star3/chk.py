import numpy as np,sys; from PIL import Image
for w in('enzo','david'):
    z=np.load(f'men2/work/{w}.npz'); 
    for nm,V,F,U,f in(('Body','BV','BF','BUV',f'men2/unreal/t/{w}_body3.png'),('Face','HV','HF','HUV',f'men2/unreal/t/{w}_face3.png')):
        a=np.array(Image.open(f).convert('L')); S=a.shape[0]; c=z[U].mean(1)%1.0001; m=a[np.clip(((1-c[:,1])*S).astype(int),0,S-1),np.clip((c[:,0]*S).astype(int),0,S-1)]>128; P=z[V][z[F]].mean(1); q=m&(abs(P[:,0])<.16)&(P[:,2]>1.0); print(w,nm,'all trunk z %.2f..%.2f'%(P[abs(P[:,0])<.1][:,2].min(),P[abs(P[:,0])<.1][:,2].max()),'seen',q.sum(), 'front seen low z' ,np.round(np.sort(P[q&(P[:,1]<0)][:,2])[:3],3) if (q&(P[:,1]<0)).any() else None,'xs',np.round(P[q][:,0].min(),2) if q.any() else '', 'neck z',round(float(z['head'][[str(b) for b in z['bones']].index('neck_01')][2]),3))
d=np.load('men2/work/Enzo_Shirt.npz',allow_pickle=True); print({p:int((d['part']==p).sum()) for p in set(d['part'])})
