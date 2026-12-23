"""strapfix.py: (1) the waist strap follows the hips evenly all round (before: the two halves of the back followed different apron edges); (2) the trousers lose the separate waistband (the strap covers that line). Run after apron.py."""
import shutil,os; from tailor import *
b=Body('enzo'); b.level(); f=HERE+'/work/Enzo_Apron.npz'; d=dict(np.load(f)); V=b.skin(d['R'],d['W'],1.); m=(V[:,2]>.935)&(V[:,2]<.99)&np.isin(d['part'],['strap','stitch'])
cy=np.median(V[m][:,1]); th=np.arctan2(V[:,0],-(V[:,1]-cy)); r=np.arange(180)/180*2*np.pi-np.pi; ring=np.array([V[m][np.argmin(abs((th[m]-a+np.pi)%(2*np.pi)-np.pi))] for a in r]); ring[:,2]=.962
E=np.stack([np.arange(180),(np.arange(180)+1)%180],1); aw=b.W[:,b.group(('arm','hand','index','middle','ring','pinky','thumb'))].sum(1)>.05; Wr=cloth_weights(b,ring,1.,E,60,k=60,mask=~aw); j=np.argmin(abs((th[:,None]-r[None]+np.pi)%(2*np.pi)-np.pi),1)
back=m&~((d['part']=='stitch')&(abs(V[:,0])<.0)); t=smooth01(abs(th),np.radians(62),np.radians(92))*back; W=top4(d['W']*(1-t)[:,None]+Wr[j]*t[:,None]); d['R']=b.unskin(V,W,1.); d['W']=W; np.savez_compressed(f,**d); print('Q strap points',int((t>0).sum()))
f=HERE+'/work/Enzo_Trousers.npz'; full=HERE+'/work/enzo_trousers_full.npz'
if not os.path.exists(full): shutil.copy(f,full)
d=dict(np.load(full)); F=d['F']; k=np.array([d['part'][q[0]]!='waistband' for q in F]); F=F[k]; us=np.unique(F[F>=0]); mp=-np.ones(len(d['R']),int); mp[us]=np.arange(len(us)); d['F']=np.where(F>=0,mp[F],-1)
for q in('U','M','comp'): d[q]=d[q][k]
for q in('R','W','part'): d[q]=d[q][us]
print('Q trousers top z',b.skin(d['R'],d['W'],1.)[:,2].max().round(4)); np.savez_compressed(f,**d)
