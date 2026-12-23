"""clean.py FILE.. : result of manmask.py -> final mask. Grey pixels take the value of the nearest skin; small pieces go away"""
import sys,numpy as np; from PIL import Image; from scipy import ndimage as N
def drop(a,k):
    l,n=N.label(a); z=N.sum(a,l,range(1,n+1)); return np.isin(l,[i+1 for i,x in enumerate(z) if x>k])
for f in sys.argv[1:]:
    g=np.array(Image.open(f).convert('L')); cov=(g<60)|(g>200); see=drop(g>200,4000 if 'body' in f else 300); see=(~drop(cov&~see,600))&cov; i=N.distance_transform_edt(~cov,return_distances=False,return_indices=True); a=see[tuple(i)]
    if 'face' in f: a=~drop(~N.binary_opening(np.pad(a,9,mode='edge'),iterations=3)[9:-9,9:-9]&~a|~a,600)
    Image.fromarray((a*255).astype('uint8')).convert('RGB').save(f)
