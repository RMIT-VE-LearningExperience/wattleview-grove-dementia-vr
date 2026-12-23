"""neckmask.py POSED.npz OUTDIR [WIDTH] : Maria: the skin beside and under the neck band stays visible for WIDTH (.032 m) in all poses (no cut skin edge inside the band). Changes body.png, face4.png in OUTDIR and maria_hid.npz. Run after masks.py."""
import sys; from masks import *
npz,out=sys.argv[1:3]; W=float(sys.argv[3]) if len(sys.argv)>3 else .055
from scipy.ndimage import binary_dilation as bd_
N=np.load(npz,allow_pickle=True); U=np.load(ROOT+'Saved/star15/drape/uv.npz'); hf=ROOT+'Saved/star15/drape/maria_hid.npz'; H=dict(np.load(hf)); C={k:N['Maria_Cardigan'+k][8494:11912] for k in ('.P','.V')}
bl=cKDTree(N['Maria_Blouse.V'])
for n,f in (('FaceHead','face4.png'),):
    V=N[n+'.V']; d=np.min([cKDTree(C[k]).query(N[n+k],distance_upper_bound=.08)[0] for k in C],0); k=(d<W)&(V[:,2]>1.17)&(V[:,1]<float(os.environ.get('NY',.0)))&(bl.query(V)[0]>float(os.environ.get('NB','.003')))&H[n]
    t,uv=U[n+'.T'],U[n+'.UV']%1.0001; q=k[t].any(1); im=np.array(Image.open(out+'/'+f).convert('L')); S=im.shape[0]; m=np.asarray(paint(uv[q],t[q],np.ones(len(V),bool),S))<128; im[bd_(m,iterations=2)]=255; Image.fromarray(im).save(out+'/'+f); s=np.zeros(len(V),bool); s[t[q].ravel()]=True; print('Q neckmask',n,'was hidden',H[n].sum(),'open',(H[n]&s).sum()); H[n]=H[n]&~s
np.savez(hf,**H)
