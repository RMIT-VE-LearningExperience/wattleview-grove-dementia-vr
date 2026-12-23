import bpy,numpy as np
G='/path/to/CharacterDesign/garments/cardigan/'; R={}
for f in('m40_base','s40','s82','m40_base'):
    bpy.ops.wm.open_mainfile(filepath=G+f+'.blend',load_ui=False)
    for n in('Body','FaceHead','FitBody'):
        o=bpy.data.objects.get(n)
        if o: R[f,n]=np.array([v.co[:] for v in o.data.vertices])
for n in('Body','FaceHead','FitBody'):
    for a,b in(('s40','m40_base'),('s40','s82')):
        x,y=R.get((a,n)),R.get((b,n)); print('Q',n,a,b, None if x is None or y is None else (x.shape,y.shape, abs(x-y).max() if x.shape==y.shape else ''))
np.save('/tmp/s40dress/s40body.npy',R['s40','Body'])
