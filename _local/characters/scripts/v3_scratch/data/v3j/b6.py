exec(open("b3.py").read().split(chr(10)+"if MAIN_:")[0])
from PIL import Image,ImageDraw
S=40; W=10*S; Hh=12*S
BREF=MS['Body']['X']; FR=MS['Face']['X']
def panel(dr,k,F,B,nz,ttl,y0):
    for zz in range(-4,9,1): dr.line([(k*W,(8-zz)*S+30),(k*W+W,(8-zz)*S+30)],fill=(225,225,225))
    for X,col in ((B,'black'),(F,'red')):
        m=(np.abs(X[:,0])<0.8)&(X[:,2]>nz-4)&(X[:,2]<nz+8)&(X[:,1]<y0+5)&(X[:,1]>y0-5)
        for yy,zz in zip(X[m,1]-y0,X[m,2]-nz):
            px=k*W+(yy+5)*S; py=(8-zz)*S+30; dr.rectangle([px-2,py-2,px+2,py+2],fill=col)
    dr.text((k*W+5,5),ttl,fill='blue'); dr.line([(k*W,0),(k*W,Hh+30)],fill='blue')
img=Image.new('RGB',(W*3,Hh+30),'white'); dr=ImageDraw.Draw(img)
nzr=D['Body_ref']['neck_01'][2]
panel(dr,0,FR,BREF,nzr+0,'ref (z vs neck_01)',-8.0)
CS=pose_edit({}); F=skin('Face',CS); B=skin('Body',CS); nz=CS['neck_01'][2,3]
panel(dr,1,F,B,nz,'v3i f150',-4.5)
CS=pose_edit(pitch_edit([0,-4,4,4,-2,-2])); F=skin('Face',CS); B=skin('Body',CS)
panel(dr,2,F,B,nz,'A',-4.5)
img.save(J+'b6.png')
# seam z in ref
sp=np.load(J+'seam_pairs.npy'); print('seam pairs',sp.shape)
