import runpy
S=runpy.run_path('/path/to/CharacterDesign/motion/scene_david.py'); F=S['F']; S['P']['place'](); F['room'](remake=False); F['lights'](fill=8.,eye=6.)
K='/Game/Fab/Modular_3D_hospital_environment/'; F['mesh'](K+'Door/bed1',(178,-120,33),yaw=180,s=(.66,.66,.66),label='Bed')
F['mesh'](K+'Wheelchair/wheel_chair1',(-95,-262,29.5),yaw=205,s=(.68,.68,.68),label='WheelCh')
c=[((-215,430,112),(18,0,87),35),((-130,455,112),(26,0,87),35)]
SH=[dict(t=(1.,1.05),p=(p,p),a=(a,a),mm=m,f=4.,focus=(0,6,120),hand=0) for p,a,m in c]
F['render']('David_R2','David6',SH,hook=lambda t:S['P']['at']('David_R2','David6',t),size=(1920,1080),warm=6,first=60,out='/tmp/s17/w/d')
