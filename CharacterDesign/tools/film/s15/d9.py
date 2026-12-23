import runpy
S=runpy.run_path('/path/to/CharacterDesign/motion/scene_david.py'); F=S['F']; S['P']['place'](); F['room'](remake=True); F['lights'](fill=8.,eye=6.); S['go'](which=[8,66,165,225],size=(1280,720),first=40,out='/tmp/s15/d9/')
