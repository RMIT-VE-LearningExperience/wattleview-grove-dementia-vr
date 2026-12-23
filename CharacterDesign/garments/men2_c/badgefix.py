"""badgefix.py IN.npz OUT.npz PHOTO.png : the card and the lower ribbon hang 4 mm / 1.2 mm more in front of the polo (the polo came through in the walk); the photo plate gets a portrait (fabrics/DavidID_*.png, .032 m tile). Runs one time on the badge of motionfix.py."""
import sys,numpy as np; from PIL import Image,ImageOps
i,o,ph=sys.argv[1:]; d=dict(np.load(i,allow_pickle=True)); R=d['R'].copy(); p=d['part'].astype(str); s=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); assert 'fixed' not in d
c=p!='lanyard'; top=R[c][:,2].max(); z=R[:,2]; print({k:(int((p==k).sum()),R[p==k].min(0).round(3).tolist(),R[p==k].max(0).round(3).tolist()) for k in np.unique(p)})
R[c,1]-=.0040; l=~c; f=1-s(z[l],top+.0,top+.10); g=1-s(z[l],top+.17,top+.24); R[l,1]-=.0040*f+.0014*(1-f)*g
q=p=='photo'; R[q,1]-=.0005; d['R']=R; U=d['U'].copy(); F=d['F']; m=np.isin(F[:,0],np.nonzero(q)[0]); u=U[m]; print('photo uv',u.reshape(-1,2).min(0),u.reshape(-1,2).max(0)); U[m]=u+.016; d['U']=U; d['fixed']=np.array(1); np.savez_compressed(o,**d)
import os; a=Image.open(ph).convert('RGB').point(lambda v:min(255,int((v/255)**.62*255))); W,H=a.size; c=[float(x) for x in os.environ.get('CROP','0,0,1,1').split(',')]; a=a.crop((int(c[0]*W),int(c[1]*H),int(c[2]*W),int(c[3]*H))).resize((356,452),3)
q=np.pad(np.array(a),((30,30),(78,78),(0,0)),mode='edge'); D=os.path.dirname(os.path.abspath(__file__))+'/fabrics/DavidID_'; Image.fromarray(q).save(D+'Colour.png'); n=np.zeros_like(q); n[...]=(128,128,255); Image.fromarray(n).save(D+'NormalDX.png'); n[...]=(255,90,0); Image.fromarray(n).save(D+'Surface.png')
