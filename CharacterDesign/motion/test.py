"""test.py (Unreal): clothes test in motion. T(label,tag)"""
import runpy,json,unreal
R='/path/to/CharacterDesign/'; M=runpy.run_path(R+'motion/motion.py')
def T(label,tag,which=('walk','rom','idle'),H=38):
    J=[]; o=R+'Captures/motion/%s_'%tag
    def add(n,a,t,ang): J.append(dict(body=(a,t),cam=(ang,290,84,H),out=o+n+'.png'))
    if 'walk' in which:
        for t in(0,.25,.5,.75): 
            for an,q in((0,'f'),(90,'s'),(180,'b')): add('walk_%s_%03d'%(q,t*100),M['WALK'],t,an)
    if 'rom' in which:
        for t in(2,5,8,11,14,17,20,23,26):
            for an,q in((0,'f'),(180,'b')): add('rom_%02d_%s'%(t,q),M['ROM'],t,an)
    if 'idle' in which:
        for t in(1.6,12,30): add('idle_%02d'%t,M['IDLE_B'],t,35)
    M['run'](label,J,size=(600,1000))
