import runpy
S=runpy.run_path('/path/to/CharacterDesign/motion/scene_maria.py'); S['scene'](); S['F']['render']('David_R2','David6',S['SHOTS'],held=False,which=list(range(91,132)),size=(1920,1080),warm=6,first=60,out='/tmp/s17/mb/')
