#!/bin/zsh
# hangtest.sh NAME : hanging hands and arms of a person after relax() -> /tmp/star3/tb_TestD.jpg
cd /path/to/CharacterDesign/motion; ~/Documents/Unreal-Projects/_facefit/.venv/bin/python - $1 <<'P'
import sys; sys.path.insert(0,'.')
import retarget as X; from act import *; from face import mix,load; from hang import show
D='data/'; n=sys.argv[1]; ST=dict(David='idle_33',Enzo='idle_21',Gardener='idle_28',Maria82='idle_28'); r=X.relax(Rig(D+n+'_skel.json',D+ST[n]+'.json')); c=X.join([('static__m_idle_neutral_01',0,3,1.)]); X.apply(r,c); r.save(D+'take_TestD.json',mix(load(D+'idle_face.json'),21+r.t,load(D+'happy.json'),.1*np.ones(r.n)))
P
cd ..; COLS=4 ./motion/tb.sh $1 TestD "[0,0,0,0,0,0,0,0]" "[(0,75,${Z:-95},30,-28),(-45,85,${Z:-95},30,-28),(-10,330,${ZB:-115},28),(-150,75,${Z:-95},30,-28),(0,75,${Z:-95},30,28),(45,85,${Z:-95},30,28),(35,330,${ZB:-115},28),(150,75,${Z:-95},30,28)]"
