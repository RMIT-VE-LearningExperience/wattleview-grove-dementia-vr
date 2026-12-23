"""shirtclean.py: take away the shirt below the waistband (it is not seen, and small pieces came through the trousers); draw the shirt in under the strap. Enzo_Shirt.npz -> same file (the full one stays as enzo_shirt_full.npz)"""
import shutil,os; from tailor import *
f=HERE+'/work/Enzo_Shirt.npz'; full=HERE+'/work/enzo_shirt_full.npz'
if not os.path.exists(full): shutil.copy(f,full)
b=Body('enzo'); b.level(); d=dict(np.load(full)); V=b.skin(d['R'],d['W'],1.); arm=d['W'][:,b.group(('arm','hand'))].sum(1)>.5; low=(V[:,2]<.936)&~arm; F=d['F']; k=~np.array([low[q[q>=0]].any() for q in F])
F=F[k]; us=np.unique(F[F>=0]); mp=-np.ones(len(V),int); mp[us]=np.arange(len(us)); d['F']=np.where(F>=0,mp[F],-1); d['U']=d['U'][k]; d['M']=d['M'][k]; d['comp']=d['comp'][k]
c=np.median(V[(abs(V[:,2]-.96)<.02)&~arm],0); t=np.where(arm,0,1-smooth01(V[:,2],.950,.985)); r=(V-c)*[1,1,0]; V=V-unit(r)*(.006*t)[:,None]; d['R']=b.unskin(V,d['W'],1.)[us]
for q in('W','part'): d[q]=d[q][us]
np.savez_compressed(f,**d); print('Q shirt faces',len(k),'->',k.sum())
