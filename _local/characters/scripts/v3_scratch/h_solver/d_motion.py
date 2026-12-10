import unreal, math
OUT=r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/v3h/d_motion.txt'
A=['/MetaHumanCharacter/Optional/Animation/TemplateAnimations/Technical_Loops/Idle/mhc_mh001_fmn_b_idle',
'/MetaHumanCharacter/Optional/Animation/UEFNAnimPreset/Locomotion/AS_MH_Neutral_Stand_Idle_Loop',
'/MetaHumanCharacter/Optional/Animation/TemplateAnimations/Expression_Loops/SadA/mhc_mh002_fmn_b_facialloop_sad_f_s001',
'/MetaHumanCharacter/Optional/Animation/TemplateAnimations/Expression_Loops/HappyA/mhc_mh002_fmn_b_facialloop_happy_f_s001',
'/Game/MetaHumans/Maria/Animations/AS_Maria_RelaxedIdle',
'/Game/Characters/Texting_And_Walking_Anim',
'/MetaHumanCharacter/Optional/Animation/TemplateAnimations/Technical_Loops/BodyROM/mhc_body_rom_body']
B=['pelvis','spine_03','head','hand_l','hand_r','foot_l']
L=[]
for p in A:
    try:
        a=unreal.load_asset(p)
        n=a.get_editor_property('sequence_length') if hasattr(a,'sequence_length') else unreal.AnimationLibrary.get_sequence_length(a)
        tn=unreal.AnimationLibrary.get_animation_track_names(a)
        rng={}
        for b in B:
            pts=[]
            for i in range(25):
                t=n*i/24.0
                try:
                    tr=unreal.AnimationLibrary.get_bone_pose_for_time(a,b,t,False)
                    pts.append((tr.translation, tr.rotation.rotator()))
                except Exception as e:
                    pts=None;break
            if pts:
                rp=max(abs(r.pitch-pts[0][1].pitch)+abs(r.yaw-pts[0][1].yaw)+abs(r.roll-pts[0][1].roll) for _,r in pts)
                dt=max((t-pts[0][0]).length() for t,_ in pts)
                rng[b]=(round(dt,1),round(rp,1))
        L.append('%s len=%.1f tracks=%d motion(local dT cm, dRot deg)=%s'%(p.split('/')[-1],n,len(tn),rng))
    except Exception as e:
        L.append('%s ERR %s'%(p,e))
open(OUT,'w').write('\n'.join(L))
