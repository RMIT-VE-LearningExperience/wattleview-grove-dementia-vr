"""sticks3.py NAME : front and side stick figures of the solved take -> /tmp/s14/st_NAME.jpg"""
import sys,numpy as np; from PIL import Image,ImageDraw
z=np.load('/tmp/s14/%s3.npz'%sys.argv[1]); P,par,N=z['P'],z['par'],[str(n) for n in z['N']]; C=14; W,H=150,330; im=Image.new('RGB',(W*C,H*2),(18,18,18)); d=ImageDraw.Draw(im); K=[i for i,n in enumerate(N) if par[i]>=0 and not any(x in n for x in('twist','correct','ik_','root','bulge','_out','_in_','fwd','bck','cor','half','metac','toe'))]
for k in range(C):
    f=int((len(P)-1)*k/(C-1)); c=P[f,N.index('pelvis')]
    for row,(u,s) in enumerate(((0,1),(1,1))):
        X=W/2+(P[f,:,u]-c[u])*1.75*s; Y=(row+1)*H-10-P[f,:,2]*1.75
        for i in K: d.line([k*W+X[par[i]],Y[par[i]],k*W+X[i],Y[i]],fill=(90,190,255) if N[i].endswith('_l') else (255,150,90) if N[i].endswith('_r') else (230,230,230),width=2)
    d.text((k*W+3,3),'%.1f'%(f/30),fill=(255,255,0))
im.save('/tmp/s14/st_%s.jpg'%sys.argv[1],quality=88)
