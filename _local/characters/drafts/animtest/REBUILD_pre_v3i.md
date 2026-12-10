# Rebuild the animation-test scene (R3 / Maria, hospital room)

Source: transcript 67f20437 (tool calls, 2026-11-23, 02:53 to 05:34 UTC). The other two transcripts (94a749b6, 47d57bb7) hold no steps of this scene. 47d57bb7 holds the earlier character building (R2/R3 rounds).
All code is for `mcp__unreal-mcpython__util` `execute_python`. Run each step in its own call. Do not run a step inside a call that runs an FBX or texture import (it crashed the editor).

## Facts first

- The level is NOT a duplicate of a hospital map. The persistent level is a blank transient map `/Temp/Untitled_1` (made by `new_blank_map(False)`) with the grey studio built by `studio.build`.
- The hospital is a SECOND level: `/Game/Maps/HospitalRoom` (on disk, `Content/Maps/HospitalRoom.umap`) was duplicated to `/Game/_Local/AnimTest/HospitalRoom_AnimTest` and added as an always-loaded sublevel. That duplicate was never saved, so it is gone. Make it again (step 7). You can also add `/Game/Maps/HospitalRoom` directly, but the duplicate protects the real map from the moves in step 8.
- There is no "Chair", "wheelchair" or "bed" move in the script history. A `Chair` actor is part of HospitalRoom (it is read at L7767 only). Maria's own actor `Maria` in the hospital level is hidden (step 8). Nothing else was hidden or moved except the whole hospital level (step 8).
- The save of `LS_MariaAnimTest` (16:13) exists. Its `AnimDriver` possessable points to a dead actor. See step 10.

## Scripts on disk (all in `_local\characters\scripts`, not in git)

`studio.py`, `animtest.py`, `bruise_probe.py`, `variants.py`, `round1.py`, `hairloop.py`, `make_identity.py`, `vfit.py`, `seat.py` (seat test only).

## Assets: saved on disk (keep) versus lost

Saved, no need to recreate:
- `/Game/MetaHumans/Src/MariaElder_R3F` (MetaHumanCharacter, R3F face, skin tex 51 / body tex 8 / rough 1.1, grooms `Hair/WI_Hair_S_BobLayered` + `Eyebrows/WI_Eyebrows_M_Thin`, outfit slot empty) - saved 15:57
- `/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3` (retargeted idle, 390 frames at 30 fps) - saved 16:02
- `/Game/_Local/AnimTest/LS_MariaAnimTest` (sequence, 0 to 390, 30 fps) - saved 16:13
- `/Game/_Local/Probe/T_BodyBC_WristR_H` (final bruise map, VT, 2048) - saved 16:26. Also on disk: `T_BodyBC_WristR_A..G`, `SqR`, `DotsR`, `DotsR2`, `DiagR`, `GradR`.
- Source: `/Game/MetaHumans/Maria/Body/SKM_Maria_BodyMesh`, `/Game/MetaHumans/Maria/Animations/AS_Maria_RelaxedIdle`, `/Game/Characters/Outfit/mariasdress`, `/Game/MetaHumans/Maria/Clothing/Maria_Outfits`, `/Game/Maps/HospitalRoom`, `/Game/_Local/Studio/M_StudioGrey`
- Source PNG for the bruise: `_local\characters\drafts\test\T_BodyBC_WristR_H.png` (use only if the .uasset is lost)

Transient (must be recreated, nothing on disk):
- The level `/Temp/Untitled_1` and everything in it: studio panels, lights, `Studio_PostProcess`, `Studio_Capture`, the `R3` actor, `AnimDriver`, `DressPH`.
- `/Game/_Local/AnimTest/HospitalRoom_AnimTest` (the duplicate map).
- The dynamic material instance on `R3` Body (the bruise map is set on it at run time).
- The dress tint (dynamic materials on `DressPH`).
- The `AnimDriver` binding inside `LS_MariaAnimTest`.
- Not needed: `AS_RelaxedIdle_R3`, `RTG_MH_Local` (intermediates; `RT_AS_RelaxedIdle_R3` is the result), `LS_MariaAnimTest_Seat` (seated-pose experiment, lost, not part of the base scene).

Rule for the hair: only the FIRST MetaHuman placed in a fresh editor session gets correct scalp hair. So restart the editor if needed, and place R3 first.

## Step 1. Level: blank map + studio (restart the editor first for good hair)

```python
import sys, importlib, traceback, unreal
p=r'C:\Users\homie\Documents\Unreal Projects\WattleviewGrove\_local\characters\scripts'
if p not in sys.path: sys.path.append(p)
import studio
w=unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
print('map', w.get_path_name() if w else None)   # /Temp/Untitled_1.Untitled
studio.build(new_level=False)       # floor, back wall, side walls, lights, Studio_PostProcess
studio.relight(scale=6.0, sky=1.0)
studio.prepare()                    # r.HairStrands.Simulation 0, t.IdleWhenNotForeground 0
print('studio ok')
```
(`studio.build` makes `Studio_Floor`, `Studio_BackWall`, `Studio_WallLeft`, `Studio_WallRight`, `Studio_Key/Fill/Rim/Sky` lights via `relight`, and `Studio_PostProcess`. `Studio_Capture` (SceneCapture2D) is made on demand by `studio.capture`/`shoot` at line 456 of studio.py; `animtest.shoot` then reuses it.)

## Step 2. Place R3 (first character of the session)

```python
P='/Game/MetaHumans/Src/MariaElder_R3F'
studio.place(P,'R3')      # spawn_meta_human_actor, label 'R3', at origin, yaw -90 (faces +X); components Body, Face, grooms
print('placed')
```
The skin (tex 51, body tex 8, roughness 1.1) and the grooms are stored in the saved R3F asset. They were set with the next two calls and then saved. Run them ONLY if the asset lost them:
```python
import round1, variants, make_identity, hairloop
variants.skin(P, tex=51, body_tex=8, rough=1.1)
ch=unreal.load_asset(P)
round1.editable(ch)
ch.internal_collection.default_instance.set_single_slot_selection('Outfits', unreal.MetaHumanPaletteItemKey())
make_identity.apply_grooms(ch, {'Hair':'Hair/WI_Hair_S_BobLayered','Eyebrows':'Eyebrows/WI_Eyebrows_M_Thin'}, hairloop.FINAL_WHITE)
hairloop.colour(ch,'Eyebrows',hairloop.BROW)
print(unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False))
```
(An earlier line also ran `round1.fit_target(P,'R3','MariaElder_R3F_target')`. It is only needed to refit the face. Skip it.)

Then wake the hair (each in its own call, wait about 10 s between):
```python
studio.wake_hair(); studio.wake_hair()
studio.capture('R3','t',hairloop.TMP,only=('front_bust',))
```
```python
studio.wake_hair()
```

## Step 3. AnimDriver (pose source) with leader pose links

Final working version. The driver uses the retargeted animation on the R3 Body mesh asset. The R3 Body and Face then follow it.
```python
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
P=[a for a in eas.get_all_level_actors() if a.get_actor_label()=='R3'][0]
for a in eas.get_all_level_actors():
    if a.get_actor_label()=='AnimDriver': a.destroy_actor()
b={x.get_name():x for x in P.get_components_by_class(unreal.SkeletalMeshComponent)}
B=b['Body']
B.set_leader_pose_component(None); b['Face'].set_leader_pose_component(None)
B.set_animation_mode(unreal.AnimationMode.ANIMATION_BLUEPRINT)
d=eas.spawn_actor_from_class(unreal.SkeletalMeshActor, P.get_actor_location(), P.get_actor_rotation())
d.set_actor_label('AnimDriver')
c=d.skeletal_mesh_component
c.set_skeletal_mesh_asset(B.get_skinned_asset())          # the R3 body mesh asset (not SKM_Maria_BodyMesh)
c.set_editor_property('visibility_based_anim_tick_option', unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
c.set_update_animation_in_editor(True)
c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
c.set_animation(unreal.load_asset('/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3'))
c.play(True); c.set_position(2.0,False)
c.set_hidden_in_scene_capture(True) if hasattr(c,'set_hidden_in_scene_capture') else None
c.set_visibility(False, False)
B.set_leader_pose_component(c, True); b['Face'].set_leader_pose_component(c, True)
print('ok')
```
(The first attempt used mesh `/Game/MetaHumans/Maria/Body/SKM_Maria_BodyMesh` with `AS_Maria_RelaxedIdle`. It did not match the R3 skeleton. The retarget fixed it: `RT_AS_RelaxedIdle_R3` made by `IKRetargetBatchOperation.duplicate_and_retarget` with IK rig `/MetaHumanCharacter/Animation/Retargeting/RTG_MH_IKRig` copied to `/Game/_Local/AnimTest/RTG_MH_Local`. The result is saved, so skip it.)

## Step 4. Cloth placeholder ("DressPH") on the same leader

Chaos cloth outfit did not work. The final placeholder is a skeletal mesh that follows `AnimDriver`. Run after step 3.
```python
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts=sub.get_all_level_actors()
r3=[a for a in acts if a.get_actor_label()=='R3'][0]
drvA=[a for a in acts if a.get_actor_label()=='AnimDriver'][0]
drv=drvA.skeletal_mesh_component
for cc in r3.get_components_by_class(unreal.ChaosClothComponent): cc.set_visibility(False)   # only if the R3 has a cloth component
d=sub.spawn_actor_from_class(unreal.SkeletalMeshActor, drvA.get_actor_location(), drvA.get_actor_rotation())
d.set_actor_label('DressPH')
c=d.skeletal_mesh_component
c.set_skinned_asset_and_update(unreal.load_asset('/Game/MetaHumans/Maria/Clothing/Maria_Outfits'))   # final mesh (first test: /Game/Characters/Outfit/mariasdress)
c.set_editor_property('visibility_based_anim_tick_option', unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
c.set_leader_pose_component(drv, True)
rose=unreal.LinearColor(0.42,0.18,0.22,1); dark=unreal.LinearColor(0.035,0.03,0.03,1)
for i in range(c.get_num_materials()):
    base=c.get_material(i)
    mid=c.create_dynamic_material_instance(i, base)
    col = rose if 'Shirt' in base.get_name() else dark
    for p_ in ('C_color','diffuse_color_1','diffuse_color_2','B_diffuse_color_1'):
        mid.set_vector_parameter_value(p_, col)
# last tint step: darker shirt
for i in range(c.get_num_materials()):
    m=c.get_material(i)
    if 'Shirt' in m.get_editor_property('parent').get_name():
        for p_ in ('C_color','diffuse_color_1','diffuse_color_2','B_diffuse_color_1'):
            m.set_vector_parameter_value(p_, unreal.LinearColor(0.26,0.13,0.15,1))
```
Note: the transcript shows the R3 was assembled with the default garment once (`WI_DefaultGarment` via `col.try_add_item_from_wardrobe_item('Outfits', item)` + `assemble_for_preview`) and then dropped. The saved R3F has the outfit slot empty, which is the wanted state.

## Step 5. Sequencer: LS_MariaAnimTest

Do this after step 3. The saved asset has a dead binding, so remove the asset content first (or delete the asset) and rebuild it. This is the original code (it only creates when the asset is missing):
```python
at=unreal.AssetToolsHelpers.get_asset_tools()
eal=unreal.EditorAssetLibrary
path='/Game/_Local/AnimTest/LS_MariaAnimTest'
# if the asset exists and its AnimDriver binding is dead: eal.delete_asset(path) first
if eal.does_asset_exist(path): seq=unreal.load_asset(path)
else: seq=at.create_asset('LS_MariaAnimTest','/Game/_Local/AnimTest',unreal.LevelSequence,unreal.LevelSequenceFactoryNew())
seq.set_display_rate(unreal.FrameRate(30,1))
seq.set_playback_start(0); seq.set_playback_end(390)
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
d=[a for a in eas.get_all_level_actors() if a.get_actor_label()=='AnimDriver'][0]
b=seq.add_possessable(d)
tr=b.add_track(unreal.MovieSceneSkeletalAnimationTrack)
sec=tr.add_section()
sec.set_range(0,390)
par=sec.get_editor_property('params')
par.set_editor_property('animation', unreal.load_asset('/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3'))
sec.set_editor_property('params', par)
unreal.LevelSequenceEditorBlueprintLibrary.open_level_sequence(seq)
unreal.LevelSequenceEditorBlueprintLibrary.set_current_time(60)
print(unreal.EditorAssetLibrary.save_asset(path, only_if_is_dirty=False))
```
The sequence has only the `AnimDriver` binding (one skeletal animation track). R3 and DressPH follow by leader pose, not by a binding.

## Step 6. Bruise on the R3 right wrist (transient material change)

The texture is saved. Only apply it:
```python
import sys
sys.path.append(r'C:\Users\homie\Documents\Unreal Projects\WattleviewGrove\_local\characters\scripts')
import bruise_probe, animtest, unreal
tex = unreal.load_asset('/Game/_Local/Probe/T_BodyBC_WristR_H')
bruise_probe.apply('R3', tex)          # sets 'Basecolor VT' on the Body MID (get_materials()[0])
animtest.HAND_ANG = 85
animtest.set_frame(60)
```
If `T_BodyBC_WristR_H` is lost: `bruise_probe.import_map(r'...\drafts\test\T_BodyBC_WristR_H.png','T_BodyBC_WristR_H')` in its own call (it uses a Slate post-tick callback), then check `bruise_probe.STATUS`.
The skin tint of R3 is in the asset (step 2). There was no extra tint step.

## Step 7. Hospital sublevel

```python
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal=unreal.EditorAssetLibrary
dst='/Game/_Local/AnimTest/HospitalRoom_AnimTest'
if not eal.does_asset_exist(dst): print('dup', eal.duplicate_asset('/Game/Maps/HospitalRoom', dst))
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
ls=unreal.EditorLevelUtils.add_level_to_world(world, dst, unreal.LevelStreamingAlwaysLoaded)
print('added', ls)
```
Save the duplicate this time if you want to keep it: `unreal.EditorAssetLibrary.save_asset(dst, only_if_is_dirty=False)`.

## Step 8. Move the hospital room around Maria, hide the hospital Maria

Pivot M=(430,80,0). Rotate every top-level hospital actor by -55 degrees about M. This puts the room around the origin where Maria stands.
```python
import math
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
M=unreal.Vector(430,80,0); th=math.radians(-55); c,s=math.cos(th),math.sin(th)
hosp=[]
for a in sub.get_all_level_actors():
    if 'Hospital' in a.get_level().get_outer().get_name(): hosp.append(a)
moved=0
for a in hosp:
    if a.get_attach_parent_actor() is not None: continue
    if a.get_actor_label()=='Maria':
        a.set_is_temporarily_hidden_in_editor(True); a.set_actor_hidden_in_game(True)
    p=a.get_actor_location(); r=a.get_actor_rotation()
    dx,dy=p.x-M.x,p.y-M.y
    a.set_actor_location_and_rotation(unreal.Vector(dx*c-dy*s, dx*s+dy*c, p.z), unreal.Rotator(roll=r.roll,pitch=r.pitch,yaw=r.yaw-55), False, False)
    moved+=1
print('moved', moved)
```

## Step 9. Hide the studio, then capture

```python
import importlib, animtest
importlib.reload(animtest)
animtest.hide_studio()   # hides Studio_Floor/BackWall/WallLeft/WallRight/Key/Fill/Rim/Sky and disables Studio_PostProcess
animtest.test(60)        # medium + close at frame 60 (Studio_Capture SceneCapture2D, 1920x1080 RT)
```
Final v2 render (3 shots at 30 fps, 360 frames, chunks of 60):
```python
import animtest
animtest.HAND_ANG = 85
EDL=[(0,119,'medium'),(120,239,'close'),(240,359,'hand')]
animtest.EDL2=EDL
animtest.chunk(EDL,'v2',0,59,warm=3)     # repeat for 60-119, ... 300-359 (warm=6 for the hand shot)
```
Hand-shot values used for the last frames: `HAND_ANG=85` (HAND_DZ and HAND_FOV were also tried at -6/45 and 0/48; the file defaults are 4.0/40.0 and the chunk render ran with the defaults after a reload).

## Step 10. Module imports used (every call that needs them)

```python
import sys
sys.path.append(r'C:\Users\homie\Documents\Unreal Projects\WattleviewGrove\_local\characters\scripts')
import studio, animtest, bruise_probe     # plus round1, variants, make_identity, hairloop, vfit for the character steps
```
`animtest.py` needs actors labelled `AnimDriver`, `R3` (and `DressPH`), plus `Studio_Capture`. It uses sockets `head` and `hand_r` of `AnimDriver`.

## Dependencies on transient items (summary)

- Steps 3, 4, 5, 6 need the `R3` actor from step 2.
- Step 5 needs a live `AnimDriver` (step 3). Its old binding in `LS_MariaAnimTest` is dead.
- Step 6 re-applies a runtime material change. It is lost on every reload.
- Steps 8 and 9 need the hospital sublevel (step 7), which was never saved.
- Step 9 `Studio_Capture` is made automatically on first capture. It does not exist after a crash.
- Unsaved edits to the R3F character after 15:57 (if any) are lost. The last R3F change in the transcript is the groom save at step 2 (L5647), then eye checks only (L5880 to L5929, with a save at L5929).

---

# CURRENT STATE (19:45, 2026-11-23) - read this part first

Steps 1-10 above are the OLD v2 scene. For the v3 scene use this part. Values below were read from the live editor at 19:40 (`scripts/v3_scratch/dump.py`).
Scratch scripts were copied to `_local/characters/scripts/v3_scratch/` (the scratchpad can be wiped). Each writes a .txt next to its OUT path; edit OUT if the scratchpad is gone.

## Saved assets the v3 scene needs (on disk)
- Character `/Game/MetaHumans/Src/MariaElder_R3F` (place first in a fresh editor, for the hair).
- Anims: `/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3d` (posture bake) and `..._v3f` (current: level head, hands). Do NOT use `_v3e`, `_v3e_hands` (offset fault).
- Sequence `/Game/_Local/AnimTest/LS_V3Proof` (one possessable: AnimDriver; rebuilt by `v3.use_seq(anim)`; binding dies with the editor, rebuild it).
- Garments (root scale fixed): `/Game/_Local/Garments/Maria_Cardigan_skinned_7b`, `Maria_Blouse_skinned_7b`, `Maria_Trousers_skinned_7b`.
- Plain MIs: `/Game/_Local/Garments/Mat/MI_Cardigan_Plain`, `MI_Blouse4b_Plain`, `MI_Trousers_Plain` (slot 0). Slot 1 buttons: `MI_Cardigan_Button`, `MI_Blouse_Button`.
- Bruise maps: `/Game/_Local/Probe/T_BodyBC_WristR_S` (current on Body), `_H`.

## Transient set-up, in order (each step its own MCP call)
1. Blank map + studio: step 1 above (`studio.build`, `relight(scale=6.0, sky=1.0)`, `prepare`). Live light values: Studio_Key SpotLight (206.96,318.69,330) rot p-31.2 y-123 int 168 shadow on, src radius 45; Studio_Fill (156.29,368.2,150) p-3.6 y-113 int 60 no shadow, src 80; Studio_Rim (-220,120,300) p-30.9 y-28.6 int 48 no shadow, src 30; Studio_Sky (0,0,400). Atten 3000 for all. Extra: `Tmp_BgLight` SpotLight (300,-250,350) p-15.7 y125 int 60, cast_shadows False, currently NOT visible.
2. Place R3: `studio.place(P,'R3')`, then set the actor location to (0,0,6) (z +6 so the feet stand on the floor), yaw -90. Wake the hair (step 2 above).
3. Body MID (R3 Body slot 0, `MID_MI_Skin_Body_MHC_VT_Editable`): `Basecolor Global Multiply` **(0.955, 1.055, 1.15, 1)**, `Basecolor Global Saturation` 0 (set 2026-11-23 21:00, task E: removes the orange-pink step at the neck-base seam; measured across the seam in the side view, body/face rgb ratio went from 1.016/0.984/0.956 to 1.000/0.998/0.999. Earlier values: (1,1,1)/0 = orange step; (0.93,0.92,0.80)/-0.2 = pink seam). Script: scratchpad `v3/h/e_set.py` (globals E_MUL, E_SAT, G_TAG). The Face MID is not changed. A thin dark dotted line at the seam is a small geometry gap between Face and Body, not a colour fault. `Basecolor VT` = `T_BodyBC_WristR_S` (bruise test; leave the original if no bruise). Roughness UI Multiply 1.1 (from the asset).
4. Eyes (Face slots 3 and 4, `MID_MI_Eye_Left/Right_MHC_Editable`): `Iris Color Multiply` (0.78,0.52,0.32,1), `Iris Primary Color Value` 0.48, `Iris Secondary Color Value` 0.40 (others from the asset: hue 0.9274/0.9498, blend coverage 0.39, global sat 0.55, sclera multiply 0.93,0.90,0.85).
5. AnimDriver: step 3 above, but location (0,0,0) yaw -90, mesh = R3 Body skinned asset, animation mode custom (driven by LS_V3Proof), invisible. R3 Body and Face: `set_leader_pose_component(driver, True)`.
6. Sequence: `v3.use_seq('/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3f')` then `animtest.set_frame(f)` IN THE SAME CALL; read or shoot in the NEXT call (set_frame alone in a later call does not update the pose).
7. Garments: spawn `TMP_G7_C` (cardigan 7b), `TMP_G7_B` (blouse 7b), `TMP_G7_T` (trousers 7b) at the R3 Body world transform, leader = the Body's leader (AnimDriver component): `v3_scratch/g7_spawn2.py` (add the cardigan to its list). Then `v3_scratch/g8_apply.py` sets the Plain MIs on slot 0.
8. Hide: G_Cardigan, G_Blouse, G_Trousers actors (old 3f/4b meshes) and the R3 `G_Trousers` component; do not create the TMP_G5/G6 test actors.
9. Camera `Studio_Capture` (SceneCapture2D, 1920x1080 RT) via `v3.ensure_capture()`. Proof frames: `v3_scratch/pf_set.py` (PF_SEQ, PF_ANIM, PF_FRAME) then `pf_shot.py` (PF_TAG): front az 22 dist 500 z 88 fov_for(195,500); side az 112; medium pelvis-5..head+18 at 300; hand az -38 dist 140 on hand_r fov_for(45,140).

## Live state at 19:40 (for comparison)
- Actors: Studio_*, R3 (0,0,6) y-90, AnimDriver (0,0,0) y-90, Studio_Capture, G_Trousers/G_Cardigan/G_Blouse (hidden components), Tmp_BgLight (off), TMP_BodyRef (hidden), TMP_G5_CardRef, TMP_G5_Lead (hidden).
- TMP_G7_C/B/T, TMP_G5_RefRead, TMP_G6_*, TMP_G7_P/Q were NOT in the level at 19:40. They were there at 19:25 (proof frames show the cardigan). I did not delete them; another session possibly did. Recreate with step 7.
- Nothing in this list is saved. The level is `/Temp/Untitled_1`.
