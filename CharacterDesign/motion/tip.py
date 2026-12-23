"""tip.py NAME t : fingertips against the brim point (cm, from the brim point; + x = person's left, + y = front, + z = up)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import act,face,takes,json,numpy as np
for m in(act,face): takes.__dict__.update({k:v for k,v in m.__dict__.items() if not k.startswith('__')})
takes.D=takes.HERE+'data/'; takes.IDLE=face.load(takes.D+'idle_face.json'); takes.HAPPY=face.load(takes.D+'happy.json')
r,f=takes.gardener(); P,G=r.fk(); i=r.ix; h=i['head']
R0=act.Rig(takes.D+'Gardener_skel.json',takes.D+'idle_all.json'); P0,G0=R0.fk(f=5); loc=act.qr(act.qi(G0[0,h]),np.array(json.load(open(takes.D+'hat.json'))['brim']))
T=P[:,h]+act.qr(G[:,h],loc)
for t in map(float,sys.argv[2:]):
    k=int(t*r.fps); print('t',t,'head',P[k,h].round(1),'brim',T[k].round(1),'wrist',(P[k,i['hand_r']]-T[k]).round(1))
    for b in('thumb','index','middle','pinky'):
        a,c=P[k,i[b+'_02_r']],P[k,i[b+'_03_r']]; print('   ',b,'joint3',(c-T[k]).round(1),'tip',(c+(c-a)*.9-T[k]).round(1))
