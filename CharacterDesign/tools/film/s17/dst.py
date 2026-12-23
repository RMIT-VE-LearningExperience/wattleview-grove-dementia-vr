import runpy
S=runpy.run_path('/path/to/CharacterDesign/motion/scene_david.py'); F=S['F']; S['P']['place'](); F['room'](remake=True); F['lights'](fill=8.,eye=6.); S['go'](which=[12,24,36,48,60,160,200,235],size=(1920,1080),warm=6,first=40,out='/tmp/s17/dst/')
