"""assess.py: the ONE fixed assessment of a person (run it before each render). Same views for every person; no film light, no blur.
points(TAKE, times) (plain Python) -> /tmp/assess/TAKE.json with joint points; go(label,TAKE,sole,hook) (Unreal) -> /tmp/assess/TAKE/NN_name.png. Then: sheets with assess.sh."""
import json,os,math
R='/path/to/CharacterDesign/'; O='/tmp/assess/'
def points(K,times):
    import numpy as np; z=np.load(R+'Saved/star15/%s.npz'%K,allow_pickle=True); N=[str(n) for n in z['N']]; os.makedirs(O+K,exist_ok=True); W=[n for n in('head','neck_01','spine_01','spine_03','pelvis')]+[b+k for b in('upperarm_','lowerarm_','hand_','middle_01_','foot_','calf_','thigh_') for k in 'lr']
    json.dump([dict(t=t,P={n:z['P'][min(int(round(t*30)),len(z['P'])-1),N.index(n)].tolist() for n in W}) for t in times],open(O+K+'.json','w')); print('points',K,times)
def views(P,sole):
    q=lambda n,d=(0,0,0):tuple(P[n][i]+d[i]+(sole if i==2 else 0) for i in range(3)); c=(P['pelvis'][0],P['pelvis'][1],91.); off=lambda a,d,ang,h=0.:(a[0]+d*math.sin(math.radians(ang)),a[1]+d*math.cos(math.radians(ang)),a[2]+h)
    V=[('body%03d'%a,off(c,520 if a!=180 else 330,a,15),c,50 if a!=180 else 32) for a in(0,45,90,180,270,315)]; h=q('head',(0,4,4)); u=(P['spine_03'][0],P['spine_03'][1],P['spine_03'][2]+sole+8)
    V+=[('face',off(h,95,0,2),h,50),('face45',off(h,95,40,2),h,50),('upper',off(u,190,0,6),u,50),('upperback',off(u,190,180,10),u,50)]
    for k,s in(('r',-1),('l',1)):
        e=tuple((P['lowerarm_'+k][i]*.7+P['upperarm_'+k][i]*.3+(sole if i==2 else 0)) for i in range(3)); m=q('middle_01_'+k); V+=[('arm_'+k,off(e,120,s*12,2),e,50),('armback_'+k,off(e,120,180-s*20,4),e,50),('hand_'+k,off(m,75,s*30,8),m,50),('hand2_'+k,off(m,75,s*100,5),m,50)]
    w=q('spine_01',(0,0,-2)); f=((P['foot_l'][0]+P['foot_r'][0])/2,P['foot_l'][1]+6,14); V+=[('belt',off(w,120,0,0),w,50),('beltside',off(w,120,-75,0),w,50),('hips',off(q('pelvis',(0,0,-12)),150,160,0),q('pelvis',(0,0,-12)),50),('feet',off(f,150,25,45),f,50)]
    return V
def go(label,K,sole=2.5,hook=None,which=None,full=(0,),brief=('body000','body045','body270','body315','upper','face','arm_r','arm_l','hand_r','hand_l')):
    import unreal,runpy; F=runpy.run_path(R+'motion/film.py'); F['clear'](); F['studio_off'](False); [a.set_is_temporarily_hidden_in_editor(True) or a.set_actor_hidden_in_game(True) for a in F['E'].get_all_level_actors() if not hook and any(k in a.get_actor_label() for k in('Clip','Board','Pen','Paper'))]; [c.set_visibility(False) for a in F['E'].get_all_level_actors() if a.get_actor_label() in('Studio_BackWall','Studio_Key','Studio_Fill','Studio_Rim') for c in a.get_components_by_class(unreal.PrimitiveComponent)+a.get_components_by_class(unreal.LightComponentBase)]; [F['rect']((420*math.sin(math.radians(a)),420*math.cos(math.radians(a)),190),(0,0,105),c,200,200,k=5600,label='As%d'%a,shadow=a in(35,-60,180),spec=.4) for a,c in((35,48.),(-60,24.),(110,24.),(180,40.),(-125,26.))]; D=json.load(open(O+K+'.json')); J=[]; B='/Game/Stage1/Motion/AS_%s_Body'%K
    for i,d in enumerate(D):
        t=d['t']
        for j,(n,p,a,mm) in enumerate(views(d['P'],sole)):
            if (which and n not in which) or (not which and i not in full and n not in brief): continue
            J.append(dict(body=(B,t),face=(B.replace('Body','Face'),t),cam=(p,a,F['lens'](mm)),pp=F['pp'](dict(f=16.,ev=.3),a),hook=(lambda j,t=t:hook(t)) if hook else None,cut=True,out=O+K+'/%d_%02d_%s.png'%(i,j,n)))
    F['M']['run'](label,J,size=(800,800),warm=4,film=True,first=20); print('QUEUED',len(J))
