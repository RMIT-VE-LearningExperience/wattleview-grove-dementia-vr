#!/bin/zsh
# necktry.sh NAME "{...}" "{...}" : for each set of body measures, print the back line of the neck and the values the model took (not saved)
cd /path/to/CharacterDesign; N=$1; shift
for s in "$@"; do ./ue.sh "import runpy,studio,json,traceback
try:
    p='/Game/MetaHumans/Src/$N'; c=unreal.load_asset(p); m=runpy.run_path('$PWD/garments/bodyio.py'); m['setm'](c,$s); studio.remove(p,'$N'); studio.place(p,'$N',yaw=0.0); m['dump']('$N','try')
    d=json.load(open('/tmp/star3/try.json')); V=[v for k in('Body','Face') for v in d[k] if abs(v[0])<.7 and v[1]<0]; n=d['bones']['neck_01'][2]
    print('$s',[round(min([v[1] for v in V if abs(v[2]-n-z)<.8] or [9]),1) for z in range(-14,14,2)],{k:v[0] for k,v in m['measures'](c).items() if 'Neck' in k})
except Exception: print(traceback.format_exc())" | grep -E "Neck|rror"; done
