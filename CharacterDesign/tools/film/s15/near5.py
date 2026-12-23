import runpy
S=runpy.run_path('/path/to/CharacterDesign/motion/scene_david.py'); F,P=S['F'],S['P']; hk=lambda t:P['at']('David_R2','David5',t); J=[]
for i,(t,p,a) in enumerate([(4.,(-15,190,150),(2,10,140)),(4.,(150,150,125),(12,25,118)),(4.,(-60,130,100),(8,25,118)),(3.,(-120,150,80),(-24,0,88)),(4.,(40,20,175),(6,38,120)),(8.6,(-100,200,150),(2,10,140))]):
    B='/Game/Stage1/Motion/AS_David5_Body'; J.append(dict(body=(B,t),face=(B.replace('Body','Face'),t),cam=(p,a,F['lens'](50 if i!=4 else 30)),pp=F['pp'](dict(f=8.),a),hook=lambda j,t=t:hk(t),cut=True,out='/tmp/s15/near5/%d.png'%i))
F['M']['run']('David_R2',J,size=(960,720),warm=4,film=True,first=8)
