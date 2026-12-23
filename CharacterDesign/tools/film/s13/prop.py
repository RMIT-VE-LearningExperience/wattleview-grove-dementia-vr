import bpy,sys,numpy as np
for f in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.open_mainfile(filepath=f,load_ui=False); O=bpy.data.objects; W=lambda n:np.array([(O[n].matrix_world@v.co)[:] for v in O[n].data.vertices])*100
    b=O['Body']; B=W('Body'); H=W('FaceHead'); top=H[:,2].max(); bot=B[:,2].min(); h=top-bot; arm=b.find_armature() or [o for o in O if o.type=='ARMATURE'][0]
    J={x.name:(arm.matrix_world@x.head_local)[2]*100 for x in arm.data.bones}; m=B[(abs(B[:,0])<.6)&(B[:,2]>55)&(B[:,2]<115)]; t=[o.name for o in O if o.name.endswith('_Trousers')][0]; T=W(t); me=O[t].data
    c=np.unique([v for p in me.polygons if me.materials[p.material_index].name=='M_trousers' for v in p.vertices]); C=T[c]; mt=C[abs(C[:,0])<.35]; be=np.unique([v for p in me.polygons if me.materials[p.material_index].name=='M_belt' for v in p.vertices]); BE=T[be]
    pc=lambda z:'%.1f (%.1f%%)'%(z,100*(z-bot)/h)
    print('Q',f.split('/')[-2],'height %.1f'%h,'| body crotch',pc(m[:,2].min()),'| hip joint',pc(J['thigh_l']),'knee',pc(J['calf_l']),'ankle',pc(J['foot_l']),'| navel area spine_01',pc(J['spine_01']))
    lo=[z for z in np.arange(66,95,.5) if ((abs(C[:,0])<1.2)&(abs(C[:,2]-z)<.7)).sum()>0]
    print('Q   trouser cloth nearest the middle by height',[(z,round(float(abs(C[abs(C[:,2]-z)<.7][:,0]).min()),2)) for z in range(66,90,2)],'belt z %.1f..%.1f'%(BE[:,2].min(),BE[:,2].max()))
