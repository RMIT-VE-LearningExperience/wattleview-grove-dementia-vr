import unreal, traceback
OUT=r'C:/Users/homie/AppData/Local/Temp/claude/f769517d8cedc871/67f20437-3f3f-45cc-b4f8-e2f1ca74ff19/scratchpad/v3/g8_apply.txt'
L=[]
try:
    D='/Game/_Local/Garments/Mat/'
    w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    T={x.get_actor_label():x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SkeletalMeshActor)}
    for lab,mi in (('TMP_G7_C','MI_Cardigan_Plain'),('TMP_G7_B','MI_Blouse4b_Plain'),('TMP_G7_T','MI_Trousers_Plain')):
        c=T[lab].skeletal_mesh_component
        c.set_material(0, unreal.load_asset(D+mi))
        c.set_visibility(False,False); c.set_visibility(True,False)
        L.append('%s mats=%s' % (lab,[x and x.get_name() for x in c.get_materials()]))
except Exception:
    L.append(traceback.format_exc())
open(OUT,'w').write('\n'.join(L)+'\n')
