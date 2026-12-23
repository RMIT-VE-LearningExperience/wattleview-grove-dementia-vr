from PIL import Image; import numpy as np; from scipy.ndimage import uniform_filter as u
a=np.asarray(Image.open('/tmp/s14/r/a_0081.png').convert('RGB'),float)
w=a[60:360,700:1000]; g=(w[...,1]-w[...,1].mean())*6+128; Image.fromarray(np.clip(g,0,255).astype('uint8')).resize((900,900),0).save('/tmp/s14/wall.png')
r=w[...,1]-u(w[...,1],5); print('repeats: correlation with a shift of 4,8,16,32,64 px',[round(float(np.corrcoef(r[:,:-s].ravel(),r[:,s:].ravel())[0,1]),2) for s in(4,8,16,32,64)]); 
b=np.asarray(Image.open('/tmp/s14/r/b_0081.png').convert('RGB'),float)[60:360,700:1000,1]; rb=b-u(b,5); print('same pattern with 40 passes: correlation %.2f'%np.corrcoef(r.ravel(),rb.ravel())[0,1])
