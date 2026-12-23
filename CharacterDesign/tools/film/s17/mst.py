import runpy
S=runpy.run_path('/path/to/CharacterDesign/motion/scene_maria.py'); S['room'](); S['lights'](); S['go'](which=[2,30,60,130,185,212,232,262],size=(1920,1080),warm=5,first=40,out='/tmp/s17/mst/')
