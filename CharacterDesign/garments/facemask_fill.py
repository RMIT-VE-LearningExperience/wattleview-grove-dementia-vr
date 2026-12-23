"""facemask_fill.py IN.npy OUT.png [SHIFT px]: collar_low.py mask -> one clean edge for each column (all below the edge is hidden)"""
import sys,numpy as np; from PIL import Image
I=np.load(sys.argv[1]); S=1024; h=I==255; sh=float(sys.argv[3]) if len(sys.argv)>3 else 0
t=np.array([np.argmax(h[:,x]) if h[:,x].any() else -1 for x in range(S)],float); g=t>=0; t=np.interp(np.arange(S),np.arange(S)[g],t[g])
p=np.pad(t,20,'edge'); m=np.array([np.median(p[i:i+41]) for i in range(S)]); k=np.ones(25)/25; m=np.convolve(np.pad(m,12,'edge'),k,'valid')+sh
o=np.full((S,S),255,np.uint8); o[np.arange(S)[:,None]>=m[None]]=0; Image.fromarray(o).save(sys.argv[2]); print('EDGE',m[::100].round())
