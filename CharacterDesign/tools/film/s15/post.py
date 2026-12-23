import numpy as np,sys
u=lambda v:v/np.linalg.norm(v)
for n in sys.argv[1:]:
    z=np.load('/path/to/CharacterDesign/Saved/star15/%s.npz'%n,allow_pickle=True); N=list(z['N']);P=z['P'];q=lambda b,f:P[f,N.index(b)]
    print(n,'frames',len(P),'travel shoulder z,l r',np.ptp(P[18:-18,N.index('upperarm_l'),2]).round(1),np.ptp(P[18:-18,N.index('upperarm_r'),2]).round(1),'pelvis',np.ptp(P[:,N.index('pelvis')],axis=0).round(1),'head',np.ptp(P[:,N.index('head')],axis=0).round(1))
    for f in (60,180,300):
        if f>=len(P): continue
        for k in 'lr':
            a,e,h,c,m=(q(b+k,f) for b in('upperarm_','lowerarm_','hand_','clavicle_','middle_01_')); hx=np.interp(h[2],[q('calf_'+k,f)[2],q('thigh_'+k,f)[2]],[q('calf_'+k,f)[0],q('thigh_'+k,f)[0]])
            print(f,k,'slope %.0f flex %.0f elbow y vs shoulder %.1f out %.1f hand y %.1f z %.0f outside thigh line %.1f wrist %.0f'%(np.degrees(np.arctan2(c[2]-a[2],abs(c[0]-a[0]))),np.degrees(np.arccos(u(e-a)@u(h-e))),e[1]-a[1],abs(e[0]-a[0]),h[1],h[2],abs(m[0]-hx),np.degrees(np.arccos(u(h-e)@u(m-h)))))
        s=[q('spine_0%d'%i,f) for i in(1,3,5)]+[q('neck_01',f),q('head',f)]; print('   back y',[round(float(v[1]-s[0][1]),1) for v in s])
