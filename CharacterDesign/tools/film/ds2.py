import runpy
S=runpy.run_path('/path/to/CharacterDesign/motion/scene_david.py'); S['scene'](False); S['go'](which=[0,80,100,130,175,240],size=(1920,1080),warm=6,first=50,out='/tmp/s17/dst/')
