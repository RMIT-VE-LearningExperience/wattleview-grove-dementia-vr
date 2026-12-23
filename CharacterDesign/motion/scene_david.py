"""David, 0:00 of the script: reads the handover note, says nothing, looks up to Maria."""
import runpy; F=runpy.run_path('/path/to/CharacterDesign/motion/film.py'); P=runpy.run_path(F['R']+'motion/prop.py')
K='/Game/Fab/Modular_3D_hospital_environment/'
def scene(remake=True):
    P['place'](); F['room'](remake=remake); F['lights'](fill=8.,eye=6.); F['mesh'](K+'Door/bed1',(178,-120,33),yaw=180,s=(.66,.66,.66),label='Bed'); F['outside']()
# shot 1 = the whole person, head to shoes, in the room
SHOTS=[dict(t=(.2,3.6),p=((-222,440,114),(-211,418,112.8)),a=((16,0,95),(16,0,94)),mm=29.5,f=3.5,focus=(0,6,120)),
 dict(t=(3.6,5.5),p=((-4,17,182),(-4,19,179)),a=((-1.5,41,114.5),(-2,41,114.5)),mm=30,f=6.3,focus=(-1,38,121),hand=.35),
 dict(t=(5.5,10.6),p=((-70.5,231,166.2),(-63.5,210,166.9)),a=((11,0,169),(9,0,170.5)),mm=72,f=2.2,focus=(0,12,168),settle=True)]
def go(**k): F['render']('David_R2','David6',SHOTS,hook=lambda t:P['at']('David_R2','David6',t),**k)
