import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index('--')+1],load_ui=False); o=bpy.data.objects['Body']
V=np.array([o.matrix_world@v.co for v in o.data.vertices]); np.save('/tmp/star3/body_bl.npy',V); print('Q body',len(V),V.min(0).round(3),V.max(0).round(3))
arm=o.find_armature(); print('Q bones',[(b,tuple(round(x,3) for x in (arm.matrix_world@arm.data.bones[b].head_local))) for b in('pelvis','spine_05','neck_01','head','upperarm_l','lowerarm_l','hand_l','thigh_l','foot_l') if b in arm.data.bones])
