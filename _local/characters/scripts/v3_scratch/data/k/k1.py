import sys
exec(open("b6.py").read().split("img=Image.new")[0])
K='C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/k/'
PAIRS=(('spine_03','spine_04'),('spine_04','spine_05'),('spine_05','neck_01'),('neck_01','neck_02'),('neck_02','head'))
def relp(CSa,a,b,uu=None):
    uu=u if uu is None else uu
    Ra=R3(CSa[a]);Rb=R3(CSa[b]); Rr=R3(mat(D['Body_ref'][a])).T@R3(mat(D['Body_ref'][b]))
    Rd=Rb@Rr.T@Ra.T
    return np.degrees(m2rv(Rd)@uu)
def steps(CS): return np.array([relp(CS,a,b) for a,b in PAIRS])
def trunk(CS):
    f=np.cross([0,0,1.],u); v=CS['neck_01'][:3,3]-CS['pelvis'][:3,3]
    return np.degrees(np.arctan2(v@f,v[2]))
def headpitch(CS): # world head rotation about u vs CS0, + = extension(face up)
    return np.degrees(m2rv(R3(CS['head'])@R3(CS0['head']).T)@u)
S0=steps(CS0); print('v3i f150 steps',S0.round(2),'trunk %.2f'%trunk(CS0))
def cand(T,s3=0.0):
    d=[s3]+list(np.array(T)-S0)
    return d
def report(n,d):
    CS=pose_edit(pitch_edit(d)); R,Xt=measure(CS)
    st=steps(CS); fp=-headpitch(CS)  # facepitch + = face down; v3i f150 = 0.00
    dh=CS['head'][:3,3]-CS0['head'][:3,3]
    print('%-10s d=%s steps=%s facepitch %.2f trunk %.2f CVA %.1f tragfwd %.2f C7dev %.2f shdz %.2f seam %.3f headb %.2f headh %.2f dhead %s'%(n,np.round(d,1),st.round(1),fp,trunk(CS),R['CVA'],R['tragus_fwd_acr'],R['C7_dev'],R['shoulder_dz'],R['seam_max'],R['head_breadth'],R['head_height'],dh.round(2)))
    return CS
if __name__=='__main__':
    C={'v3j':[0,6,0,-6,0,0]}
    C['A -2.5x2 +2x3']=cand([-2.5,-2.5,2,2,2])
    C['B -2.5x2 +2x3 s3-3']=cand([-2.5,-2.5,2,2,2],-3)
    C['C -2x2 +1.3x3 s3-3']=cand([-2.5,-2.5,1.3,1.3,1.3],-3)
    img=Image.new('RGB',(W*(len(C)+1),Hh+30),'white'); dr=ImageDraw.Draw(img)
    nzr=D['Body_ref']['neck_01'][2]
    panel(dr,0,FR,BREF,nzr,'ref',-8.0)
    for k,(n,d) in enumerate(C.items()):
        CS=report(n,d); F=skin('Face',CS); B=skin('Body',CS); nz=CS['neck_01'][2,3]
        yb=F[(np.abs(F[:,0])<0.8)&(np.abs(F[:,2]-nz-4)<0.5)][:,1].min()+1
        panel(dr,k+1,F,B,nz,n,yb)
    img.save(K+'k1.png')
