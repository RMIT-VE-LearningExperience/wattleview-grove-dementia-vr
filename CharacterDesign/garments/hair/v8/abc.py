import bpy,sys,numpy as np
a=sys.argv[sys.argv.index('--')+1:]; P=np.load(a[0]); n,m,_=P.shape; u=np.linspace(0,1,m); bpy.ops.wm.read_factory_settings(use_empty=True)
c=bpy.data.hair_curves.new('Hair'); c.add_curves([m]*n); c.points.foreach_set('position',P.ravel()); c.points.foreach_set('radius',np.tile(.0045*(1-.5*u),n).astype(np.float32)); o=bpy.data.objects.new('Hair',c); bpy.context.scene.collection.objects.link(o); o.select_set(True)
bpy.ops.wm.alembic_export(filepath=a[1],selected=True,start=1,end=1,export_hair=False,export_particles=False,as_background_job=False); print('Q',n,m)
