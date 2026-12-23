import runpy
S=runpy.run_path('/path/to/CharacterDesign/motion/scene_david.py'); F=S['F']; S['P']['place'](); F['room'](remake=True); F['lights'](fill=8.,eye=6.); S['go'](which=list(range(0,240,3)),size=(960,540),warm=3,first=40,out='/tmp/s15/mv/')
