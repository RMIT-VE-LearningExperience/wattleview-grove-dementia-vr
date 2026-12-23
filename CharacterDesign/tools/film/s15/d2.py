exec(open('/tmp/s15/d1.py').read().rsplit("; S['go']",1)[0]); import json
B='/Game/Stage1/Motion/AS_David4_Body'; f=F['pp'](dict(f=11.),(0,8,95))
W=[dict(t=(1.5,1.5+1/24),p=((x,150,100),)*2,a=((0,0,90),)*2,mm=35,f=9.,focus=(0,8,92),hand=0) for x in(-70,70)]
F['render']('David_R2','David4',S['SHOTS']+W,which=[30,95,160,215,240,241],size=(1280,720),first=36,out='/tmp/s15/d1/',hook=lambda t:S['P']['at']('David_R2','David4',t))
