import runpy
S=runpy.run_path('/path/to/CharacterDesign/motion/scene_david.py'); F,P=S['F'],S['P']; hk=lambda t:P['at']('David_R2','David6',t); J=[]
V=[((-190,250,140),(-10,0,110),40),((-60,320,120),(-10,0,105),40),((-300,30,120),(0,0,105),45)]
for i,(t,v) in enumerate([(4.,0),(4.,1),(4.,2),(8.6,0),(8.6,1),(8.6,2)]):
    p,a,mm=V[v]; B='/Game/Stage1/Motion/AS_David6_Body'; J.append(dict(body=(B,t),face=(B.replace('Body','Face'),t),cam=(p,a,F['lens'](mm)),pp=F['pp'](dict(f=5.6),(0,20,130)),hook=lambda j,t=t:hk(t),cut=True,out='/tmp/s15/look6/%d.png'%i))
F['M']['run']('David_R2',J,size=(960,720),warm=5,film=True,first=20)
