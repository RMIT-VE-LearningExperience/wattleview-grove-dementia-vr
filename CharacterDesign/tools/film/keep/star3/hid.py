import runpy,unreal,studio
R='/path/to/CharacterDesign/'; c=runpy.run_path(R+'motion/clip.py')
def go(vis,tag):
    b,f=c['M']['comps']('David_R1'); b.set_visibility(vis,False)
    c['frames']('David_R1','David',[dict(t=(7.6,11.6),a=(-20,-20),d=(70,70),z=(138,138),x=-22,up=0,fov=30,f=11.),dict(t=(7.6,11.6),a=(20,20),d=(70,70),z=(138,138),x=-22,up=0,fov=30,f=11.)],[45,141],size=(800,800),out='/tmp/star3/hid_%s/'%tag)
