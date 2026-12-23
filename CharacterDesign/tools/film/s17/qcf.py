"""qcf.py DIR : frame checks (black, frozen, jumps) and contact sheet"""
import sys,glob,numpy as np; from PIL import Image; from concurrent.futures import ThreadPoolExecutor as T
F=sorted(glob.glob(sys.argv[1]+'/*.png')); L=lambda f:np.asarray(Image.open(f).convert('L').resize((480,270)),'f4')
with T(8) as p: A=list(p.map(L,F))
d=np.array([np.abs(a-b).mean() for a,b in zip(A,A[1:])]); m=np.array([a.mean() for a in A]); med=np.median(d)
print(len(F),'mean min/max',m.min().round(1),m.max().round(1),'diff med %.2f min %.2f'%(med,d.min())); cuts=[i+1 for i in np.nonzero(d>8)[0]]; print('cuts',cuts)
for i in range(1,len(d)-1):
    if d[i]>2.2*max(d[i-1],d[i+1],.15) and i+1 not in cuts and i not in cuts and i+2 not in cuts: print('jump at',i+1,d[i].round(2),d[i-1].round(2),d[i+1].round(2))
print('frozen',[i+1 for i in range(len(d)) if d[i]<.02])
n=12; ix=np.linspace(0,len(F)-1,n).round().astype(int); c=Image.new('RGB',(4*480,3*270)); [c.paste(Image.open(F[i]).convert('RGB').resize((480,270)),((k%4)*480,k//4*270)) for k,i in enumerate(ix)]; c.save(sys.argv[2])
