"""masks.py KEY POSED.npz FACE.png OUTDIR : new mask for the body skin (black = hidden) from the drape: all skin that the clothes cover in every tested frame, more than MARGIN from an edge of the cloth. The face mask stays (FACE.png). Also writes KEY_hid.npz (hidden points) for seen_pose.py."""
from poke import *
from PIL import Image
HANDS=dict(david=.022,maria=.022,garden=.02)
def paint(uv,T,hid,S=2048):
    im=np.full((S,S),255,np.uint8)
    for u in (uv[hid[T].all(1)]%1.0001)*S:
        lo=np.floor(u.min(0)).astype(int).clip(0,S-1); hi=np.ceil(u.max(0)).astype(int).clip(0,S-1); X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5); a,b,c=u; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9 or (hi-lo).max()>200: continue
        w1=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; im[lo[1]:hi[1]+1,lo[0]:hi[0]+1][(w1>-.05)&(w2>-.05)&(w1+w2<1.05)]=0
    return Image.fromarray(im[::-1])
def main(key,npz,face,out):
    D=np.load(ROOT+f'Saved/star15/drape/{key}.npz',allow_pickle=True); U=np.load(ROOT+'Saved/star15/drape/uv.npz'); sk=Skel(key,KEYS[key],195,quiet=True); T={n:Part(D,n,sk) for n in {x for p in PAIR[key] for x in p}|{'FaceHead'}}; N=np.load(npz,allow_pickle=True); b=T['Body']; ab=armness(b,sk); hid=np.zeros(len(b.V),bool); mg=float(os.environ.get('MARGIN',HANDS[key]))
    for x,c in PAIR[key]:
        if x!='Body': continue
        q=T[c]; m=big(q); F=q.F[m[q.F].all(1)]; bd=np.isin(np.arange(len(q.V)),border(F))
        for V in (q.V,N[c+'.V']*MY if c+'.V' in N.files else q.V): o=Part.__new__(Part); o.__dict__.update(q.__dict__); o.V=V; cv=cover(b,o,F,bd,ab,armness(q,sk)); e=cKDTree(V[bd]).query(b.V)[0]; h=cv&(e>mg); H=h if V is q.V else H&h
        hid|=H
        if c=='Maria_Blouse': bl=cover(b,q,F,bd,ab,armness(q,sk))
    op=float(os.environ.get('OPEN',0)); show=np.zeros(len(hid),bool)
    if op:   # open rolled cuffs: the skin goes on far into the sleeve, no visible end
        c=dict(garden='Enzo_Shirt',david='David_Polo',maria='Maria_Cardigan')[key]; q=T[c]; m=big(q); bd=np.isin(np.arange(len(q.V)),border(q.F[m[q.F].all(1)])); w=N[c+'.V']*MY; k=bd&(abs(w[:,0])>.25); show=(cKDTree(w[k]).query(b.V)[0]<op)&(abs(b.V[:,0])>.25); hid&=~show; print('Q open cuff',show.sum())
        if key=='maria': neck=(b.V[:,1]>-.02)&(b.V[:,2]>1.19)&(b.V[:,2]<1.34)&(abs(b.V[:,0])<.105)&~bl; show|=neck; hid&=~show; print('Q open neck',neck.sum())   # the neckline of the cardigan moves: no dark gap beside the neck
    if key=='maria': hid|=(abs(b.V[:,0])>.10)&(abs(b.V[:,0])<.24)&(b.V[:,2]>1.0)&(b.V[:,2]<1.2)   # armpit: no single open point
    foot=b.V[:,2]<.05; hid|=foot; E=np.unique(np.sort(np.vstack([b.F[:,[0,1]],b.F[:,[1,2]],b.F[:,[2,0]]]),1),axis=0); A=lap(len(b.V),E)
    for _ in range(4): hid=(hid|(A@hid.astype(float)>.5))&~show
    if key=='maria': hid|=(abs(b.V[:,0])>.10)&(abs(b.V[:,0])<.24)&(b.V[:,2]>1.0)&(b.V[:,2]<1.2)
    im=np.asarray(paint(U['Body.UV'],U['Body.T'],hid)); old=os.environ.get('OLD')
    if old:   # what the first mask hides stays hidden
        o=np.asarray(Image.open(old).convert('L').resize((2048,2048),0)); im=np.minimum(im,o); t,uv=U['Body.T'],U['Body.UV']%1.0001; v=np.ones(len(hid)); px=(uv*2047).astype(int); v[t.ravel()]=(o[2047-px[...,1],px[...,0]]/255.).ravel(); hid|=(v<.5)&~show; im=np.where(np.asarray(paint(U['Body.UV'],U['Body.T'],show))<128,np.asarray(paint(U['Body.UV'],U['Body.T'],hid)),im) if op else im
    # seams of the UV map: black goes 2 px over its edge, and 14 px into the empty space between the islands (no open line at a seam)
    from scipy.ndimage import binary_dilation as bd_
    im=np.array(im); used=np.asarray(paint(U['Body.UV'],U['Body.T'],np.ones(len(hid),bool)))<128; k=im<128; im[bd_(k,iterations=2)|(bd_(k,iterations=14)&~used)]=0
    Image.fromarray(im).save(out+'/body_d.png'); im=np.asarray(Image.open(face).convert('L')); S=im.shape[0]; t,uv=U['FaceHead.T'],U['FaceHead.UV']%1.0001; v=np.ones(len(T['FaceHead'].V)); px=(uv*(S-1)).astype(int); v[t.ravel()]=(im[S-1-px[...,1],px[...,0]]/255.).ravel()
    if key=='maria' and op:   # skin beside the neck stays visible under the edge of the cardigan
        f=T['FaceHead']; z=f.V[:,2]; g=(f.V[:,1]>.0)&(z>1.235)&(z<1.29)&(abs(f.V[:,0])<.11); k=g&(v<.5)&(cKDTree(f.V[(v>.5)&g]).query(f.V)[0]<float(os.environ.get('NECK',.014))); v[k]=1.; q2=k[t].any(1); m=np.asarray(paint(uv[q2],t[q2],np.ones(len(v),bool),S))<128; im=im.copy(); im[m]=255; Image.fromarray(im).save(face); print('Q open face neck',k.sum())
    print('Q hidden body',hid.sum(),'of',len(hid),'face',(v<.5).sum()); np.savez(ROOT+f'Saved/star15/drape/{key}_hid.npz',Body=hid,FaceHead=v<.5)
if __name__=='__main__': main(*sys.argv[1:])
