import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath='Saved/star13/rf/david.blend',load_ui=False); V=np.array([v.co for v in bpy.data.objects['David_Shoes'].data.vertices])*100; V=V[V[:,0]>0]
for y in range(-14,9,1):
    q=V[abs(V[:,1]-y)<.6]
    if len(q): u=q[q[:,2]>3.5]; print(y,'top %.1f'%q[:,2].max(),'at x %.1f'%q[q[:,2].argmax(),0],'width above 5: %s'%([round(float(x),1) for x in(lambda k:(k.min(),k.max()))(q[q[:,2]>5][:,0])] if (q[:,2]>5).any() else '-'),'above 8: %s'%([round(float(x),1) for x in(lambda k:(k.min(),k.max()))(q[q[:,2]>8][:,0])] if (q[:,2]>8).any() else '-'))
