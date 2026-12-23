import runpy
S=runpy.run_path('/path/to/CharacterDesign/motion/scene_maria.py'); S['room'](); S['lights'](); S['go'](size=(1920,1080),warm=6,first=40,out='/tmp/s17/maria/')
