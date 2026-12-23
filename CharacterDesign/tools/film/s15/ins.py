import runpy
S=runpy.run_path('/path/to/CharacterDesign/motion/scene_david.py'); F=S['F']; S['P']['place'](); F['room'](remake=True); F['lights'](fill=8.,eye=6.)
V=[((-36,4,178),(-5,39,114)),((-40,8,176),(-3,39,114)),((-30,12,178),(-3,40,114)),((-36,10,172),(-4,39,115))]
sh=[dict(t=(t,t+.05),p=(p,p),a=(a,a),mm=32,f=6.3,focus=(-1,38,121),hand=.0) for t in(3.65,5.4) for p,a in V]
n=0; w=[]
for s in sh: w.append(n); n+=max(1,round((s['t'][1]-s['t'][0])*24))
F['render']('David_R2','David6',sh,which=w,size=(960,540),warm=3,first=40,out='/tmp/s15/ins/',hook=lambda t:S['P']['at']('David_R2','David6',t))
