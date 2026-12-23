import runpy
S=runpy.run_path('/path/to/CharacterDesign/motion/scene_david.py'); F=S['F']; S['P']['place'](); F['room'](remake=True); F['lights'](); S['go'](which=[30,95,160,215],size=(1280,720),first=40,out='/tmp/s15/d5/')
