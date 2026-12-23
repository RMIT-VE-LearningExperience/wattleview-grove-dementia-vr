import numpy as np,sys
sys.path.insert(0,'motion'); from act import *
for K in sys.argv[1:]:
    z=np.load(f'Saved/star15/{K}.npz',allow_pickle=True); P,G,N=z['P'],z['G'],list(z['N']); ix={n:i for i,n in enumerate(N)}
    for f in (90,200,min(280,len(P)-1)):
        p=P[f]; o=[]
        for k,sg in(('l',1),('r',-1)):
            h=p[ix['hand_'+k]]; e=p[ix['lowerarm_'+k]]; s=p[ix['upperarm_'+k]]; m=unit(p[ix['middle_01_'+k]]-h); sd=p[ix['index_01_'+k]]-p[ix['pinky_01_'+k]]; pn=np.cross(m,unit(sd)); c=p[ix['middle_03_'+k]]-p[ix['middle_01_'+k]]; pn=pn if c@pn>0 else -pn
            inw=-sg*pn[0]; o.append(f"{k}: sh {s.round(0)} elb {(e-s).round(1)} hand {(h-s).round(1)} palmdir {np.degrees(np.arctan2(inw,pn[1])):.0f} flex {np.degrees(np.arccos(unit(e-s)@unit(h-e))):.0f} ab {np.degrees(np.arctan2(sg*(e-s)[0],-(e-s)[2])):.0f}")
        a=p[ix['foot_l']]*.5+p[ix['foot_r']]*.5; pv=p[ix['pelvis']]; nk=p[ix['neck_01']]; hd=p[ix['head']]; up=qr(qm(G[f,ix['head']],qi(G[f,ix['head']])),np.array([0,0,1.]))
        ln=lambda u,v:np.degrees(np.arctan2(v[1]-u[1],v[2]-u[2])).round(1)
        print(K,f,'pelvis',(pv-a).round(1),'neck',(nk-a).round(1),'lean p-n',ln(pv,nk),'low',ln(pv,p[ix['spine_03']]),'up',ln(p[ix['spine_04']],nk),'hips dz',(p[ix['thigh_l']]-p[ix['thigh_r']]).round(1)[2],'\n    ',o[0],'\n    ',o[1])
