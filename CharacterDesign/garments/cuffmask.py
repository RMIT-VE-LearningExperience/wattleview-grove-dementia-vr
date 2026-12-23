"""cuffmask.py maria|garden|david POSED.npz OUTDIR [WIDTH .05] : the forearm skin stays visible for WIDTH inside each sleeve end (no dark gap in an open cuff); env ANKLE = z (m): body skin below it is hidden. Run last; changes body.png in OUTDIR."""
import sys; from masks import *; from scipy.ndimage import binary_dilation as bd_
key,npz,out=sys.argv[1:4]; W=float(sys.argv[4]) if len(sys.argv)>4 else .05; c=dict(garden='Enzo_Shirt',david='David_Polo',maria='Maria_Cardigan')[key]
D=np.load(ROOT+f'Saved/star15/drape/{key}.npz',allow_pickle=True); U=np.load(ROOT+'Saved/star15/drape/uv.npz'); sk=Skel(key,KEYS[key],195,quiet=True); q=Part(D,c,sk); b=Part(D,'Body',sk); w=np.load(npz,allow_pickle=True)[c+'.V']*MY
m=big(q); bd=np.isin(np.arange(len(q.V)),border(q.F[m[q.F].all(1)])); k=bd&(abs(w[:,0])>.25); s=(cKDTree(w[k]).query(b.V)[0]<W)&(abs(b.V[:,0])>.25)
f=out+'/body.png'; I=Image.open(f); im=np.array(I.convert('L')); S=im.shape[0]; t,uv=U['Body.T'],U['Body.UV']; g=np.asarray(paint(uv,t,s,S))<128; n=(im[g]<128).sum(); im[bd_(g,iterations=2)]=255
z=float(os.environ.get('ANKLE',0)); 
if z: h=np.asarray(paint(uv,t,(b.V[:,2]<z),S))<128; im[bd_(h,iterations=2)]=0
Image.fromarray(im).save(f); print('Q cuff points',s.sum(),'pixels opened',n,'size',S)
