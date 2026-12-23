import sys; sys.path.insert(0,'/path/to/CharacterDesign/motion')
from act import *; import retarget as X,numpy as np
from PIL import Image,ImageDraw
D='data/'; J=[('David','idle_33','static__m_invite_sit'),('David','idle_33','static__m_documents_check'),('Enzo','idle_21','static__m_gestic_talk_relaxed_01'),('Gardener','idle_28','static__m_idle_dust_01'),('Gardener','idle_28','xyz__m_turn_left_90'),('Maria82','idle_28','static__f_idle_finger_nail_01')]
C=8; H=330; W=235; im=Image.new('RGB',(W*C,H*len(J)),(18,18,18)); dr=ImageDraw.Draw(im)
for r0,(p,i,cl) in enumerate(J):
    r=Rig(D+p+'_skel.json',D+i+'.json'); c=X.Clip(cl); X.apply(r,c); P,G=r.fk(); print(p,cl,r.info)
    K=[j for j,n in enumerate(r.N) if r.par[j]>=0 and (n.split('_')[0] in('spine','neck','head','clavicle','upperarm','lowerarm','hand','thigh','calf','foot','ball','index','middle','ring','pinky','thumb')) and not any(q in n for q in('twist','orrective','bck','fwd','_in_','_out_','bulge','side','half','dip','pip','mcp','palm','slide','tricep','bicep','inn','kneeBack','knee'))]
    for k in range(C):
        f=int((r.n-1)*k/(C-1)); a=np.radians(-20)
        def prj(Q,x0,z0,s): return x0-(Q[:,0]*np.cos(a)+Q[:,1]*np.sin(a))*s*-1, z0-Q[:,2]*s
        for q,ix_,par,x0,Ks in((P[f],None,r.par,W*k+165,K),):
            X_,Y_=prj(q-[q[1,0],q[1,1],0],x0,H*(r0+1)-8,1.75)
            for j in Ks: col=(90,190,255) if r.N[j].endswith('_l') else (255,150,90) if r.N[j].endswith('_r') else (230,230,230); dr.line([X_[par[j]],Y_[par[j]],X_[j],Y_[j]],fill=col,width=2)
        q=c.P[f]; q=q-[q[0,0],q[0,1],0]; X_,Y_=prj(q,W*k+65,H*(r0+1)-8,1.75); z=np.load(X.MO+cl+'.npz'); N=[str(n).replace('Bip01 ','') for n in z['N']]
        for j,n in enumerate(c.N):
            p_=N[z['par'][N.index(n)]]
            if p_ in c.ix and n!='Pelvis': dr.line([X_[c.ix[p_]],Y_[c.ix[p_]],X_[j],Y_[j]],fill=(120,120,120),width=1)
    dr.text((4,H*r0+4),p+' '+cl,fill=(255,255,0))
im.save('/tmp/star3/rt.jpg',quality=90)
