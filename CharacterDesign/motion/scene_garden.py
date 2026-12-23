"""Gardener, 0:45 of the script: tends the tomato plants in the early light; Maria sees a man with light around him."""
import unreal,runpy; R='/path/to/CharacterDesign/motion/'; G=runpy.run_path(R+'garden.py'); F=G['F']; mesh=F['mesh']; C='/Engine/BasicShapes/Cube.Cube'
W=(-126.,34.,104.,232.)   # window opening in the wall at y 330: x0, x1, z0, z1 (no glass: the glass of the kit goes milky in the sun)
def window():
    x0,x1,z0,z1=W; w=F['flat']('M_WinWall',(.42,.40,.36),.8); f=F['flat']('M_WinFrame',(.055,.085,.06),.45); b=lambda a,c,d,e,y,t,m:mesh(C,((a+c)/2,y,(d+e)/2),s=((c-a)/100,t/100,(e-d)/100),mat=m,label='Win')
    for a in((-420,x0,0,300),(x1,420,0,300),(x0,x1,0,z0),(x0,x1,z1,300)): b(*a,330,16,w)
    for a in((x0,x0+5,z0,z1),(x1-5,x1,z0,z1),(x0,x1,z1-5,z1)): b(*a,331,19,f)
    b(x0-4,x1+4,z0-1,z0+3,336,30,f)
def scene():
    G['bed'](); G['sun'](84,-25,lux=46.,k=4200,sky=2.2,soft=1.2,fog=.010); window()
    F['rect']((-150,255,215),(0,0,125),34,140,140,k=5200,label='Bounce',spec=.3); h=F['rect']((-30,-175,265),(0,0,140),900,90,90,k=3700,label='Halo',barn=38,spec=.8,radius=900.); h.get_component_by_class(unreal.RectLightComponent).set_editor_property('volumetric_scattering_intensity',3.); F['rect']((-60,560,260),(-60,340,110),3.5,60,60,k=4000,label='Inside',radius=330.)
# slow camera; the man through the window as Maria sees him; his hands; the whole man, head to shoes, as he straightens and turns to the light; his face, then back to his work
SHOTS=[dict(t=(.2,3.2),p=((-104,556,151.5),(-98,540,150.6)),a=((-26,0,121),(-26,0,121)),mm=36,f=4.,focus=(0,0,140)),
 dict(t=(3.2,4.9),p=((-117,147.5,150),(-111,142.5,150)),a=((-12,34,131),(-13,34,132)),mm=48,f=2.8,focus=(-14,34,138)),
 dict(t=(4.9,7.5),p=((-318,292,100),(-306,281,100)),a=((22,8,89),(22,8,89)),mm=25,f=4.,focus=(0,10,140)),
 dict(t=(7.5,10.1),p=((-58,196,158),(-54,184,158.5)),a=((0,10,161),(0,10,161)),mm=74,f=3.2,focus=(0,16,162),settle=True)]
def go(**k): F['render']('Gardener_R1','Garden2',SHOTS,held=False,**k)
