import runpy
S=runpy.run_path('/path/to/CharacterDesign/motion/scene_maria.py'); S['room'](); S['lights'](); S['go'](which=list(range(0,269,3)),size=(960,540),warm=3,first=40,out='/tmp/s17/mv/')
