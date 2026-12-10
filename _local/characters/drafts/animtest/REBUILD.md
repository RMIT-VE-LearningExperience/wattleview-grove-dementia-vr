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

# FULL REBUILD FROM ZERO (21:20, 2026-11-23) - read this part first

`/Temp/Untitled_1` and every transient actor are lost when the editor restarts. This part rebuilds the v3i scene from zero.
Steps 1-10 lower in this file are the OLD v2 scene. The "CURRENT STATE (19:45)" part below is kept for the light, eye and garment details; this part overrides it where they differ.

## A. Saved on disk (do not rebuild, only load)
| What | Path |
|---|---|
| Character (place FIRST in a fresh editor, for the hair) | `/Game/MetaHumans/Src/MariaElder_R3F` |
| Source anim (retargeted, R3 skeleton) | `/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3` |
| **Current anim: v3i** (v3h + arms only) | `/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3i` (saved 21:13:12, 391 frames, 342 tracks, 13.0 s) |
| Earlier bakes (keep, do not use) | `_v3`, `_v3b`..`_v3h`; never `_v3e`, `_v3e_hands` (offset fault) |
| Proof sequence | `/Game/_Local/AnimTest/LS_V3Proof` (one possessable AnimDriver; the binding dies with the editor; `v3.use_seq(anim)` rebuilds it) |
| Garments 7b + plain MIs, bruise maps | see section "Saved assets" in the 19:45 part below |

## B. Transient set-up, in order (one MCP call per step; `sys.path` = `_local/characters/scripts`, `import animtest, studio, v3`)
1. **Restart state.** Fresh editor, blank map (File > New Level > Empty, unsaved = `/Temp/Untitled_N`). Do not save it over a committed map.
2. **Studio.** `studio.build()`, `studio.relight(scale=6.0, sky=1.0)`, `studio.prepare()`. Light values: 19:45 part, step 1.
3. **R3.** `studio.place('/Game/MetaHumans/Src/MariaElder_R3F', 'R3')`. Set actor location (0,0,6), yaw -90. Wake the hair (old step 2).
4. **AnimDriver.** Spawn a SkeletalMeshActor "AnimDriver" at (0,0,0) yaw -90. Mesh = the R3 Body skeletal mesh asset. Animation mode = custom (driven by the sequence). Hidden in game and editor. Then on R3 `Body` and `Face`: `set_leader_pose_component(driver_component, True)`.
5. **LS_V3Proof.** In ONE call: `v3.use_seq('/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3i')` and `animtest.set_frame(150)`. Script: `_local/characters/scripts/v3_scratch/h_solver/p_set2.py` with globals `G_SEQ`, `G_F`. Read bones or shoot only in the NEXT call.
6. **Item E MID values (Body only).** R3 Body slot 0 MID: `Basecolor Global Multiply` = **(0.955, 1.055, 1.15, 1)**, `Basecolor Global Saturation` = **0**. Face MID unchanged (Basecolor Global Multiply (1,1,1,1), saturation 0). Script: `h_solver/e_set.py` (globals `E_MUL`, `E_SAT`, `G_TAG`). Body `Basecolor VT` = `T_BodyBC_WristR_S` only for the bruise test.
7. **Eyes.** 19:45 part, step 4.
8. **Garments** (only when the star chat orders them): 19:45 part, steps 7-8.
9. **Capture.** `v3.ensure_capture()`. Proof views: `h_solver/shot.py` with `G_TAG` and `G_VIEWS` = (name, yaw offset, z, ortho width, cx, cy): front (0,80,300,0,0), side (90,80,300,0,0), back (180,80,300,0,0), q34 (45,80,300,0,0), hands (0,74,80,0,0), nape (90,135,44,0,0). Body + Face only (show-only list), orthographic. sheet4 = centre 600 px of front/side/back/q34 side by side, 2400 wide.

## C. Rebuild v3i keys from source (only if the asset is lost)
Solver copy: `_local/characters/scripts/v3_scratch/h_solver/` (+ `../g/pred_v3g.json`, `../g/src_all.json`, `../b/body_skin.npz`). Run in that folder:
1. `python -u gen_i.py "$(cat v3i_params.json)" write > gen_i.txt` (about 6 min) gives `keys_v3i.json` and the metrics.
2. Bake: edit `G` at the top of `bake_v3i.py` to the h_solver folder, then `exec` it by MCP. It is a deferred slate post-tick bake: it duplicates the source to `_v3i` and saves with `only_if_is_dirty=False`. Result in `bake.txt`.
3. Readback: `rb_i.py` (edit `G` the same way) gives `rb.json`; rotations must match the keys (21:13: max 0.001 deg over 1710 bone samples). Translations differ by the skeleton retarget (pelvis +9.67); this is normal.

v3i params: `{"abd":15,"abd_l":16.5,"abd_r":16,"aflex":-1,"elb":16,"carry":3,"knee":4,"hold":1}` plus the v3h base (seg 1/5/9/13, ankle sep 20, toe-out 8, foot z 6.98, twist 1). `hold` = per-frame correction that keeps the upper-arm side angle at its f150 value in all frames.

---

# CURRENT STATE (19:45, 2026-11-23) - details for the rebuild part above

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

---

# R3N (case D) - neck fix character (written Mon Nov 23 22:44 AUSEDT 2026)

Asset: `/Game/_Local/MariaElder_R3N` (saved). It is a duplicate of `MariaElder_R3F` with three body constraints changed. The skeleton is unchanged (all ref bones equal R3), so the v3j/v3k anims apply with no retarget.
Scripts: `_local/characters/scripts/v3_scratch/k/` (n2_set.py, n2_read.py, n2_step.py, bt_n3.py, n3m.py, shot_n3.py, sheet_n3.py). Data: `k/n2/` (base_bones.json, D_s_*, B_s_*), `k/n3/` (pose readbacks).

## Constraint values (case D)
All R3F base values stay (Height 154, Chest 92, Underbust 80, Waist 82, Hip 98, High Hip 95, Across Shoulder 26, Fat 0.45, Muscularity -1.5, and the rest as in `k/n2/base_bones.json`). Changed and active: **Neck Base 38**, **Neck Length 8**, **Neck 31**.
Case B (test only, `/Game/_Local/MariaElder_R3N_B`, saved): Neck Base 38, Neck Length 6.5, Neck inactive. Not better than D (see `N3_pose.txt`).

## Duplicate and set (each line its own MCP call)
1. `unreal.EditorAssetLibrary.duplicate_asset('/Game/MetaHumans/Src/MariaElder_R3F', '/Game/_Local/MariaElder_R3N')` (R3N_B was made from R3N).
2. `MetaHumanCharacterEditorSubsystem.try_add_object_to_edit(ch)`, `spawn_meta_human_actor(ch)`, label `R3N`, location (0,0,6), yaw -90.
3. Set: `n2_set.py` with `G_SET={'Neck Base':38,'Neck Length':8,'Neck':31}`. It reads the R3F base from `base_bones.json`, calls `get_body_constraints` / `set_body_constraints` / `commit_body_state`. Edit the asset path in the script for another duplicate.
4. Save: `save_asset('/Game/_Local/MariaElder_R3N', only_if_is_dirty=False)`.

## Read method (next call after the set)
- Rest: `n2_read.py` (G_OUT tag, G_ACTOR label): GeometryScript `copy_mesh_from_skeletal_mesh` on the Face and Body transient meshes, vertex positions to `.f64`, ref bones and constraints to `<tag>_bones.json`.
- Pose: `use_seq` + `set_frame(150)` in one call; in the next call `bt_n3.py` (G_ACTOR, G_OUT) writes the world socket transforms. `n3m.py` (cwd = the v3/j folder with nm.py data) skins the rest verts with the R3 weights and measures.

## Place in a scene
1. Place R3N as step 2 above at (0,0,6) yaw -90 (for hair: place it FIRST in a fresh editor; a second character gets no scalp groom).
2. Body and Face: `set_leader_pose_component(AnimDriver component, True)`.
3. Body MID: `Basecolor Global Multiply` (0.955,1.055,1.15,1), as R3 step 3.
4. Optional Face component: `set_override_post_process_anim_bp(load_class(None,'/MetaHumanCharacter/Face/ABP_Face_PostProcess.ABP_Face_PostProcess_C'), True)`. Small effect in the idle (N3 step 7).

## Body FBX
`_local/characters/export/MariaElder_R3N_body.fbx` (2,818,736 bytes): `AssetExportTask` on the R3N actor Body `skeletal_mesh_asset` (transient), `FbxExportOption` ascii False, level_of_detail False, export_morph_targets False, collision False. Same method as `MariaElder_body.fbx`. The garments must be refit to it (local Blender step).

## Steps that need the Epic sign-in or a cloud service
- None of the steps above. Duplicate, constraint set, commit, place, read, shot and FBX export are all local.
- Needs the Epic sign-in: the auto-rig (face rig, blinks; see HANDOFF_characters4.md). Not checked in N3: whether assembly or a texture download needs a cloud step (assembly was not permitted in N2/N3).

---

# N4 SCENE: R3 + R3N + seam fix, rebuild after a restart with no save (written Mon Nov 23 23:05 AUSEDT 2026)

This part overrides the parts above where they differ. All values were read from the live editor at 23:04 (`scripts/v3_scratch/n4/dump.py` -> `n4/live_dump.txt`). The rebuild was NOT run; this part is verified by reading only.
Rule for every step: one MCP `execute_python` call per step. Start each call with:
```python
import sys, unreal
S=r'C:\Users\homie\Documents\Unreal Projects\WattleviewGrove\_local\characters\scripts'
if S not in sys.path: sys.path.insert(0,S)
import animtest, studio, v3
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
```
Run a script file with `G_*` globals set first, then `exec(open(path).read())`.

## N4-1. Saved assets the scene needs (on disk, only load)
| What | Path |
|---|---|
| R3 character | `/Game/MetaHumans/Src/MariaElder_R3F` (read only) |
| R3N character, case D (Neck Base 38, Neck Length 8, Neck 31) | `/Game/_Local/MariaElder_R3N` (do not change its constraints) |
| R3N_B (test only) | `/Game/_Local/MariaElder_R3N_B` |
| Current pose | `/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3k` (saved 22:48:15, 390 frames) |
| Proof sequence | `/Game/_Local/AnimTest/LS_V3Proof` (on disk it points to v3k; its AnimDriver binding dies with the editor) |
| Body PP ABP | `/MetaHumanCharacter/Body/ABP_Body_PostProcess.ABP_Body_PostProcess_C` |
| Face PP ABP | `/MetaHumanCharacter/Face/ABP_Face_PostProcess.ABP_Face_PostProcess_C` |

## N4-2. Steps in order
1. **Map.** Fresh editor, `unreal.EditorLoadingAndSavingUtils.new_blank_map(False)` -> `/Temp/Untitled_1`. Never save it.
2. **Studio.** `studio.build(new_level=False)`, then `studio.relight(scale=6.0, sky=1.0)`, then `studio.prepare()`. Check the values against table N4-3.
3. **N3 lights** (no script on disk; use this code):
```python
for lab,loc,rot,inten in (('N3_FillR',(250,-300,170),(-5.85,129.81),50.0),('N3_Back',(-260,-180,260),(-23.12,34.70),70.0)):
    a=eas.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(*loc), unreal.Rotator(roll=0,pitch=rot[0],yaw=rot[1]))
    a.set_actor_label(lab); c=a.spot_light_component
    c.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
    c.set_intensity(inten); c.set_light_color(unreal.LinearColor(1,1,1,1))
    c.set_editor_property('use_temperature', False); c.set_cast_shadows(True)
    c.set_attenuation_radius(3000.0); c.set_editor_property('source_radius', 30.0)
    c.set_inner_cone_angle(20.0); c.set_outer_cone_angle(40.0)
```
4. **R3.** `studio.place('/Game/MetaHumans/Src/MariaElder_R3F','R3')`. Set location (0,0,6), rotation yaw -90. (Place it FIRST for the scalp hair. In the 23:04 state all grooms were None: bald.)
5. **R3N.** `MetaHumanCharacterEditorSubsystem.try_add_object_to_edit(ch)` + `spawn_meta_human_actor(ch)` for `/Game/_Local/MariaElder_R3N`, label `R3N`, location (0,0,6), yaw -90. Do not call `set_body_constraints` or `commit_body_state` on it. R3N_B the same (label `R3N_B`) only if a B shot is ordered.
6. **AnimDriver.** Spawn `SkeletalMeshActor` label `AnimDriver` at (0,0,0) yaw -90. Mesh = the R3 Body skinned asset (`R3.Body.get_skinned_asset()`, a transient `BodyMesh_N`). Then `set_animation_mode(ANIMATION_CUSTOM_MODE)` (the sequence drives it), `visibility_based_anim_tick_option` = ALWAYS_TICK_POSE_AND_REFRESH_BONES, `set_visibility(False, False)`. Live: component `SkeletalMeshComponent0`, mode ANIMATION_CUSTOM_MODE, not visible.
7. **Leader pose.** On R3, R3N (and R3N_B): `Body.set_leader_pose_component(drv, True)` and `Face.set_leader_pose_component(drv, True)`, where `drv = animtest.actor('AnimDriver').skeletal_mesh_component`.
8. **Body MID tint** (R3, R3N, R3N_B Body slot 0 MID): `Basecolor Global Multiply` (0.955, 1.055, 1.15, 1), `Basecolor Global Saturation` 0. Script `v3_scratch/h_solver/e_set.py` (E_MUL, E_SAT, G_TAG). Face MIDs unchanged.
9. **Face PP on R3N** (R3 and R3N_B Face have none):
```python
f=[c for c in animtest.actor('R3N').get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name()=='Face'][0]
f.set_override_post_process_anim_bp(unreal.load_class(None,'/MetaHumanCharacter/Face/ABP_Face_PostProcess.ABP_Face_PostProcess_C'), True)
```
10. **Pose v3k f150 (frame method).** In ONE call: `v3.use_seq('/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3k')` and `animtest.set_frame(150)` (or `h_solver/p_set2.py` with G_SEQ, G_F; edit its log path H if the old scratchpad is gone). `use_seq` rebuilds the binding and saves LS_V3Proof itself. Read bones or shoot only in the NEXT call. `set_frame` alone in a later call does not update the pose; to change the frame, run use_seq + set_frame again in one call.
11. **Seam fix on R3N** (only for the N4 "after" look). Call A: find the R3N Body transient mesh path (`R3N.Body.get_skinned_asset().get_path_name()`). Call B: run `v3_scratch/n4/fix.py` with
   `G_ACTOR='R3N'`, `G_PAIRS=r'...\scripts\v3_scratch\n4\d\pairs_R3N.json'`, `G_DST='/Game/_Local/N4/SKM_R3N_Body_SeamFixW'`, `G_BONESRC=None`, `G_BODYOBJ=<path from call A>`.
   Edit `O` in fix.py to a live folder first (the log path points into the old scratchpad). If the asset exists in memory, delete it or use a new G_DST. Call C:
```python
fix=unreal.load_asset('/Game/_Local/N4/SKM_R3N_Body_SeamFixW')
fix.set_editor_property('post_process_anim_blueprint', unreal.load_class(None,'/MetaHumanCharacter/Body/ABP_Body_PostProcess.ABP_Body_PostProcess_C'))
b=[c for c in animtest.actor('R3N').get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name()=='Body'][0]
b.set_skeletal_mesh_asset(fix)          # ONE argument
b.set_leader_pose_component(animtest.actor('AnimDriver').skeletal_mesh_component, True)
```
   Then do step 8 (tint) again on the R3N Body and step 10 (pose) again. The pairs file is valid only for the R3N case D Body mesh (same vertex order). Never use G_BONESRC (variant WR made the crack worse).
12. **Camera.** `v3.ensure_capture()` -> `Studio_Capture` (SceneCapture2D). `animtest.shoot` sets FINAL_COLOR_LDR, capture_every_frame False, capture_on_movement False, render target 1920x1080 RTF_RGBA8 (`animtest.SIZE`).
13. **Shots.**
   - N4 seam: `v3_scratch/n4/shot.py`, `G_TAG='seam_after'` (or `seam_before`), `G_VIEWS=[('shoulder',(20,30,150),(-3,11,130),28),('chest',(45,-6,131),(8,0,124),30)]`. Show-only list: R3N Body/Face + Studio_Floor/BackWall/WallLeft/WallRight; R3 and R3N_B hidden; warm=10. Output names `N4_<tag>_<view>.png` (the delivered names were renamed: `N4_seam_before.png` = shoulder, `N4_seam_before_chest.png` = chest; same for after).
   - N3 sheets: `v3_scratch/k/shot_n3.py` (G_POSE, G_ACTS, G_VIEWS (name, yawoff, z, width, dist), optional G_OUTD), then `k/sheet_n3.py`.
   - Older proof views: part B step 9 above (`h_solver/shot.py`).
14. **Measure scripts.**
   - Rest meshes: `k/n2_read.py` (G_OUT, G_ACTOR) -> verts `.f64` + `<tag>_bones.json`.
   - Pose bones: after step 10, next call `k/bt_n3.py` (G_ACTOR, G_OUT) -> world socket transforms.
   - Neck metrics: `k/n3m.py` (cwd = the v3/j folder with nm.py data).
   - Seam gap: `n4/a1.py`..`a3.py` (pairs and weights), `n4/a4.py` (offline gap per case, incl. 'FIX'). They run in system Python with numpy (not in the editor). Edit their `J`, `K`, `D` folder paths first: they point into old scratchpads.

## N4-3. Light values (live, 23:04). All SpotLights: units CANDELAS, colour (255,255,255), use_temperature False (temp 6500), attenuation 3000, inner cone 20, specular 1.0.
| Actor | Location | Rotation (pitch, yaw) | Intensity | Shadow | Source radius | Outer cone | Visible |
|---|---|---|---|---|---|---|---|
| Studio_Key | (206.96, 318.69, 330) | (-31.18, -123.00) | 168 | yes | 45 (soft 60) | 60 | yes |
| Studio_Fill | (156.29, 368.20, 150) | (-3.58, -113.00) | 60 | no | 80 | 40 | yes |
| Studio_Rim | (-220, 120, 300) | (-30.90, -28.61) | 48 | no | 30 | 40 | yes |
| N3_FillR | (250, -300, 170) | (-5.85, 129.81) | 50 | yes | 30 | 40 | yes |
| N3_Back | (-260, -180, 260) | (-23.12, 34.70) | 70 | yes | 30 | 40 | yes |
| Tmp_BgLight | (300, -250, 350) | (-15.70, 125.05) | 60 | no | 0 (inner 0) | 50 | NO (off; do not rebuild) |
- Studio_Sky: SkyLight at (0,0,400), intensity 1.0, source SLS_SPECIFIED_CUBEMAP, cubemap `/Engine/EngineResources/GrayLightTextureCube`.
- Studio_PostProcess: PostProcessVolume at (0,0,0), enabled True, unbound True.
- Studio panels: Floor (0,0,0); BackWall (-300,0,500) pitch 90; WallLeft (0,-1500,500) roll 90; WallRight (0,1500,500) roll -90.

## N4-4. Actors and components (live, 23:04)
| Actor | Location / yaw | Body mesh | Face mesh | Leader | PP |
|---|---|---|---|---|---|
| R3 | (0,0,6) / -90 | transient `BodyMesh_1` | `FaceMesh_0` | AnimDriver | Body ABP only |
| R3N | (0,0,6) / -90 | `/Game/_Local/N4/SKM_R3N_Body_SeamFixW` (fix; original was `BodyMesh_3`) | `FaceMesh_2` | AnimDriver | Body ABP + Face PP override |
| R3N_B | (0,0,6) / -90 | `BodyMesh_5` | `FaceMesh_4` | AnimDriver | Body ABP only |
| AnimDriver | (0,0,0) / -90 | `BodyMesh_1` (R3 Body), custom mode, hidden | - | - | Body ABP |
| Studio_Capture | last shot: (45,-6,131), fov 30, perspective, 1920x1080 RGBA8 | | | | |
- LS_V3Proof in memory: binding AnimDriver, anim v3k, range 0-390, current time 150.
- Old actors still in the level, all hidden, NOT needed: G_Trousers, G_Cardigan (3f), G_Blouse (4b), TMP_BodyRef, TMP_G5_CardRef (5a), TMP_G5_Lead (3f at y 400), and the R3 `G_Trousers` component. Do not rebuild them.

## N4-5. What is lost at a close without save
- The level `/Temp/Untitled_1` and every actor in it: Studio_* panels, lights, Studio_Sky, Studio_PostProcess, Studio_Capture and its render target, N3_FillR, N3_Back, R3, R3N, R3N_B, AnimDriver, the hidden G_*/TMP_* actors.
- All transient MetaHuman meshes (`BodyMesh_N`, `FaceMesh_N`) and their MIDs: the Body tint (0.955,1.055,1.15)/0 on all three actors.
- The Face PP override on R3N and the leader pose links.
- The LS_V3Proof binding to AnimDriver (the asset on disk stays, with v3k).
- The fix assets `/Game/_Local/N4/SKM_R3N_Body_SeamFixW` and `SKM_R3N_Body_SeamFix` (never saved; in memory only). Rebuild with step 11.
- Unsaved anims `RT_N1ref`, `RT_N1case_Rb`, `RT_N1case_Ka` (N1 tests; keys in `k/keys_N1*.json`, bake with `k/bake_n1.py` if needed).
- The other helper's unsaved cardigan imports `Maria_Cardigan_skinned_5a` and `_7a` (not ours; that helper must re-import them).
- NOT lost (on disk): R3F, R3N, R3N_B, v3k and the older anims, LS_V3Proof, the 7b garments and MIs, the bruise maps, all scripts and pictures under `_local\`.

# N5. Skin tone match (Face/Body) (written Mon Nov 23 23:17:51 AUSEDT 2026)

Applies to R3N only (transient slot 0 MIDs; nothing saved). It REPLACES step N4-2 item 8 for R3N: the Body tint (0.955,1.055,1.15)/0 is removed on R3N. R3 and R3N_B keep the N4 tint.

## Cause (proof)
- The colour step = the hand-set Body tint (0.955,1.055,1.15). Tint to (1,1,1)/0 only: shoulder dE2000 3.43 -> 1.20, chest 2.44 -> 0.51. A Body-only MID value can only make a step at the mesh border, so the step is at the border, not at a texture mask edge.
- The detail step = different texture sets on each side of the border: Body = stock 2048 VT `T_Chr0021_Body_N_VT` / `T_Chr0021_Body_Ca_VT` / `T_Skin_V1_Body_BC_VT` (crepe and pores); Face = transient 1024 preview `T_Face_Editable_*` (+ `T_Chr0021_Chest_N`, `T_Skin_V1_Chest_BC` chest layers). No Face region or chest value lifts the Face chest detail (tests b2, b4-b6, b10). With all Body normals off the Body chest detail is still 1.04 (from base colour/cavity).

## Final values (R3N, slot 0 MIDs)
| MID | Parameter | Old | New |
|---|---|---|---|
| Body | Basecolor Global Multiply | (0.955,1.055,1.15,1) | (1,1,1,1) |
| Body | Basecolor Global Saturation | 0 | 0 |
| Body | Normal Global Strength | 1.0 | 0.6 |
| Body | Micro Skin Normal Strength | 0.7 | 1.5 |
| Face | Micro Skin Normal Strength | 0.7 | 1.35 |

## Code (one MCP call; set and shoot in the same call)
```python
N=r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/n5/'
G_ACTOR='R3N'
G_SETS=[('Body','v','Basecolor Global Multiply',(1,1,1,1)),('Body','s','Basecolor Global Saturation',0.0),
        ('Body','s','Normal Global Strength',0.6),('Body','s','Micro Skin Normal Strength',1.5),
        ('Face','s','Micro Skin Normal Strength',1.35)]
exec(open(N+'set_mid.py').read())
```
Optional shot in the same call: `G_OUTD=<folder>; G_SHOT=('tag',[('shoulder',(20,30,150),(-3,11,130),28),('chest',(45,-6,131),(8,0,124),30)])` before the exec. Measure: `python n5/measure.py <png> shoulder|chest`.

## Result (detail = std of luminance high-pass, ratio = Body/Face)
| View | dE2000 before | after | detail ratio before | after |
|---|---|---|---|---|
| shoulder | 3.43 | 1.20 | 0.96 | 0.92 |
| chest | 2.44 | 0.49 | 1.53 | 1.32 |
Pictures: N5_tone_before_{shoulder,chest}.png, N5_tone_after_{shoulder,chest,nape,bust,side}.png.

## Not solved
- Chest detail ratio 1.32 (target within 15 %). A faint texture change still shows across the upper chest at the border. MID values cannot close it without making the Body plastic.
- Next step: an assembled character (or a Face texture set at full resolution) so that the Face chest uses the same Chr0021 detail; or a blend mask at the border. Unknown (not tested): whether an assembled character has this step. The preview Face uses transient 1024 "Editable" textures; an assembly bakes new ones, so the result can differ.

## N5-P3. Scripts free of scratchpad paths
- Data copied (copy only, nothing deleted) to `_local/characters/scripts/v3_scratch/data/` (162 MB): `k/` (keys, npy, json, and the helpers that other scripts exec through the folder path: n1, n2m, n3m, n2_read, n2_set, k1, k3), `k/n2/` (case .f64 + bones json), `k/n3/` (bt json, profiles npy), `n4/` (gap npy), `n4/d/` (vertex .f64, json, pairs npy), `v3h/` (keys_v3h/i/j, rb.json, d_assets.json, v3i_params.json, x1.json, shot.py), `v3j/` (npy, json, b2/b6/meas/nm/sil/lbs .py), `v3g/` (fk.py, x1.json).
- Path changes (44 files): in `n4/*.py`, `k/*.py`, `h_solver/*.py` and the copied helpers, `.../scratchpad/k/` -> `data/k/`, `.../scratchpad/n4/` -> `data/n4/`, `.../scratchpad/v3/h/` -> `data/v3h/`, `.../scratchpad/v3/j/` -> `data/v3j/`, `.../scratchpad/v3/g/` -> `data/v3g/`. `animtest.py`, `studio.py`, `v3.py` had no scratchpad path.
- Not path-based (no change): `k/k1.py` execs `b6.py`, `k/n1.py` execs `nm.py`, `k/n2m.py` execs `meas.py`, `k/gen_k.py` needs b2/meas/nm/sil, and `v3g/fk.py` reads `x1.json`, all from the current folder. Run them with cwd = `data/v3j/` (fk: `data/v3g/`).
- Could not find: nothing. All input files that the scripts name exist in `data/`. PNG frames and logs were not copied (output only).

# H1 (2026-11-23) - R3N proof scene with hair, seam fix, N5 skin, pose v3k f150

Result: hair YES (scalp + eyebrows + eyelashes + peachfuzz), no asset save needed. Map `/Temp/Untitled_1` (transient, never saved).
Scripts dir `S = _local/characters/scripts`; every call starts with `sys.path.insert(0,S); import animtest, studio, v3`. One step per execute_python call.

## Steps that worked (in order)
1. Check: `EditorLoadingAndSavingUtils.get_dirty_map_packages()` == 0, then `new_blank_map(False)` -> `/Temp/Untitled_1`.
2. Studio: `studio.build(new_level=False); studio.relight(scale=6.0, sky=1.0); studio.prepare()`. Then spawn `N3_FillR` (250,-300,170) p-5.85 y129.81 and `N3_Back` (-260,-180,260) p-23.12 y34.70 SpotLights.
3. relight does NOT give the N4-3 values. Set all 5 spots by hand (candelas, inner 20, atten 3000, no temperature, white):
   | label | loc | pitch / yaw | cd | shadow | src | soft | cone |
   |---|---|---|---|---|---|---|---|
   | Studio_Key | (206.96,318.69,330) | -31.18 / -123 | 168 | yes | 45 | 60 | 60 |
   | Studio_Fill | (156.29,368.20,150) | -3.58 / -113 | 60 | no | 80 | - | 40 |
   | Studio_Rim | (-220,120,300) | -30.90 / -28.61 | 48 | no | 30 | - | 40 |
   | N3_FillR | (250,-300,170) | -5.85 / 129.81 | 50 | yes | 30 | - | 40 |
   | N3_Back | (-260,-180,260) | -23.12 / 34.70 | 70 | yes | 30 | - | 40 |
4. Place R3N (no R3 in the map):
   ```
   ss=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
   ch=unreal.load_asset('/Game/_Local/MariaElder_R3N')
   if not ss.is_object_added_for_editing(ch): ss.try_add_object_to_edit(ch)
   a=ss.spawn_meta_human_actor(ch); a.set_actor_label('R3N')
   a.set_actor_location_and_rotation(unreal.Vector(0,0,6), unreal.Rotator(roll=0,pitch=0,yaw=-90), False, False)
   ```
   After the spawn ALL GroomComponents have groom_asset None.
5. KEY STEP for hair (own call): `ss.assemble_for_preview(ch)`. This fills the grooms from the saved slot selections: Hair_S_BobLayered (+binding), Eyebrows_M_Thin, Eyelashes_S_Sparse, Peachfuzz_M_Thin. Beard/Mustache stay None. No save of R3N.
6. Wake (one call each): `studio.capture('R3N','H1_wake0',<dir>,only=('front_bust',))` -> `studio.wake_hair()` -> capture again -> `wake_hair()` -> capture. After wake 1 the scalp hair renders.
7. AnimDriver:
   ```
   B,F = R3N 'Body','Face' SkeletalMeshComponents
   d=eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0,0,0), unreal.Rotator(roll=0,pitch=0,yaw=-90)); d.set_actor_label('AnimDriver')
   c=d.skeletal_mesh_component; c.set_skeletal_mesh_asset(B.get_skinned_asset())
   c.set_editor_property('visibility_based_anim_tick_option', unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
   c.set_update_animation_in_editor(True); c.set_animation_mode(unreal.AnimationMode.ANIMATION_CUSTOM_MODE); c.set_visibility(False, False)
   B.set_leader_pose_component(c, True); F.set_leader_pose_component(c, True)
   F.set_override_post_process_anim_bp(unreal.load_class(None,'/MetaHumanCharacter/Face/ABP_Face_PostProcess.ABP_Face_PostProcess_C'), True)
   ```
8. Seam fix (saved asset, no rebuild): `/Game/_Local/N4/SKM_R3N_Body_SeamFixW` (32334 verts = BodyMesh_1 LOD0, 1 LOD, metahuman_base_skel, Body PP ABP set; its own material slots are None).
   ```
   mats=list(B.get_materials()); B.set_skeletal_mesh_asset(fix)
   for i,m in enumerate(mats): B.set_material(i,m)
   B.set_leader_pose_component(drv, True)
   ```
   Grooms stay after the swap.
9. N5 skin: `G_ACTOR='R3N'; G_SHOT=None; G_SETS=[('Body','v','Basecolor Global Multiply',(1,1,1,1)),('Body','s','Basecolor Global Saturation',0.0),('Body','s','Normal Global Strength',0.6),('Body','s','Micro Skin Normal Strength',1.5),('Face','s','Micro Skin Normal Strength',1.35)]; exec(open(v3_scratch/n5/set_mid.py).read())`
10. Eyes: Face slots 3 and 4 (MID_MI_Eye_Left/Right_MHC_Editable_0): `Iris Color Multiply` (0.78,0.52,0.32,1), `Iris Primary Color Value` 0.48, `Iris Secondary Color Value` 0.40 (were (1,1,1), 0.37, 0.30). `Iris Global Saturation` reads 1.3 and was not changed (the doc value 0.55 may be a different parameter).
11. Pose (one call): `ls,n=v3.use_seq('/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3k'); animtest.set_frame(150)` -> LS_V3Proof, 390 frames. Face head socket (3.32,0.53,142.87).
12. Shots (next call): `v3_scratch/h1/shot.py`. It calls `studio.prepare()`, puts R3N Body + Face + all grooms with an asset + the 4 panels in the show-only list, aims at Face 'head' socket + aim_dz. `G_VIEWS=[(file, az, dist, aim_dz, cam_dz, height_cm)]`:
    - H1_bust_front (0,130,-10,0,62), H1_bust_q34 (45,...), H1_bust_side (90,...)
    - H1_nape_back (155,130,-6,10,70), H1_head_close (10,50,2,0,34), H1_full_front (0,500,-57,0,185)
    The n4/n5 shot.py show-only lists do NOT include the grooms: hair is missing with them.

## Live actor table (end of H1)
| label | what |
|---|---|
| R3N | MetaHuman actor from /Game/_Local/MariaElder_R3N, (0,0,6) yaw -90. Body = SKM_R3N_Body_SeamFixW + MID skin slot 0; Face = transient FaceMesh_0; 4 grooms filled |
| AnimDriver | SkeletalMeshActor (0,0,0) yaw -90, BodyMesh_1, custom mode, hidden, leader of Body + Face |
| Studio_Floor / BackWall / WallLeft / WallRight | studio panels |
| Studio_Key / Fill / Rim, N3_FillR, N3_Back | spot lights, N4-3 table above |
| Studio_Sky, Studio_PostProcess | sky light, post process |
| Studio_Capture | SceneCapture2D 1920x1080 |
LS_V3Proof is bound to AnimDriver at time 150.

## What a close loses
Everything above except the saved assets: the map is /Temp, the groom fill from assemble_for_preview, the seam-fix swap, the transient MIDs (N5 skin and eye values), the leader links and the light values. Saved and kept: MariaElder_R3N (unchanged), SKM_R3N_Body_SeamFixW, LS_V3Proof, RT_AS_RelaxedIdle_R3_v3k, the scripts. Rebuild = steps 1-12 (about 20 calls).

# H2 (2026-11-23): eyes, brows, jaw patch, motion probe, face facts

All H2 changes are transient MID values on the R3N actor (no asset saved). Apply them after the H1 steps 1-12. Scripts: `_local/characters/scripts/v3_scratch/h2/`.

## Eyes (variant A, applied)
R3N `Face` slots 3 and 4 (`MID_MI_Eye_Left/Right_MHC_Editable_0`). Script `set_eye.py` with globals `G_SLOTS`, `G_EYE`:
```python
G_SLOTS=(3,4)
G_EYE={'Iris Primary Color Hue':0.84,'Iris Secondary Color Hue':0.86,'Iris Primary Color Value':0.55,'Iris Secondary Color Value':0.45,
       'Iris Global Saturation':0.85,'Iris Color Multiply':(1,1,1,1),'Pupil Dilation':1.0,'Limbal Ring Size':0.70,
       'Cloudy Eye Intensity':0.0,'Corneal Limbus Color':(0.076,0.082,0.109,1),'Corneal Limbus Size':0.055,'Fake Reflection Intensity':0.15}
exec(open(r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/h2/set_eye.py').read())
```
(Names verified by read-back. Old values: hue .927/.95, value .48/.40, multiply (.78,.52,.32), sat 1.3, pupil .95, cloudy 2.0 (slot 3) / .5 (slot 4), limbal ring .763.)
Facts: `Pupil Dilation` is inverted (1.0 = small pupil, 0.1-0.3 = iris all black). `Limbal Ring Size` 0.9 covers the iris. Hue map: .07 blue-grey, .5 olive, .75 amber, .80 golden brown, .84 medium brown, .927 red-brown. No eye light: Studio_Key gives the catchlight.

## Brows (brow_2, applied)
R3N groom component `Eyebrows`, materials 0 and 1 (transient MIDs). Script `set_brow.py` with global `G_BROW`:
```python
G_BROW={'hairMelanin':0.50,'hairRedness':0.0,'WhiteAmount':0.25,'LightAmount':0.20,'Desat':0.95}
exec(open(r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/h2/set_brow.py').read())
```
Old values: hairMelanin .25, hairRedness .25, WhiteAmount .70, LightAmount .60, Desat .10. Not the hairloop palette method (that edits the character asset).

## Lights
Unchanged (N4-3 table). Jaw patch = skin albedo on the side that only N3_FillR lights. Proposal, not applied: N3_FillR 50 -> 75 cd, or about 15 deg more frontal.

## Pose
v3k frame 150, `v3.use_seq('/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3k')` + `animtest.set_frame(150)` in one call. Check next call: Face head socket (3.320, 0.527, 142.871).

# H3 (2026-11-24, 23:58-00:14) - clip render pipeline + blink test

## Clip driver (proven)
Script `_local/characters/scripts/clip_render.py`. One execute_python call starts it; it runs on a Slate post-tick callback, writes `clips/<run>/progress.json` + `frames_meta.json`, unregisters itself at the end and on any error (stop early: `builtins.CLIP_STOP=True`).
```
G_RUN='full'; G_FRAMES=list(range(312)); G_TICKS=2; G_WARM=16
exec(open(r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/clip_render.py').read())
```
- Sequence `/Game/_Local/Clip/LS_Clip24` (24 fps, AnimDriver + v3k, 0-312): clip frame i = anim time i/24 s.
- KEY FIX: inside the callback `set_current_time(f)` alone does NOT move the pose. Call `refresh_current_level_sequence()` right after it; the pose is correct 2 ticks later (ticks 2 vs 6: mean diff 0.03/255 = noise).
- 1.0-1.08 s per frame -> 312 frames about 5.5-6 min. Mux: `ffmpeg -framerate 24 -i f_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 16 out.mp4`.
- At the end it restores Studio_Capture (show-only list off, DOF overrides as found) and reopens LS_V3Proof f150.

## DOF
SceneCapture2D + PP overrides depth_of_field_fstop / focal_distance = tiled garbage frames (pink/green/black buffer views) in UE 5.7, with and without persist state and show-only list. `CAM['dof']=False`. No DOF in the clip. Not tried: CineCamera + high-res screenshot (not proven stable), MRQ (not allowed).

## Camera table (CAM in clip_render.py, smoothstep over 312 frames, HFOV 19 constant = dolly, no zoom)
start az -35 dist 400 aim_dz -12.5 cam_dz -4 | end az -8 dist 215 aim_dz -7 cam_dz -3 (az 0 = frontal, negative = her right; z relative to the eye midpoint).
Faults: start is chest/under-bust (not waist-up: needs dist ~520 or HFOV ~24); own shadow on back wall at frame left f0-65; f299 hair top near the top edge (aim_dz -7 -> -9).

## Fill test
N3_FillR 75 cd (H3_fill75.png vs H3_fill50_ref.png): mean luma 91.6 -> 95.6, flatter, cheek/jaw patch less visible. Set back to 50.

## Blink: FAILED (scene left NO-BLINK)
Body anim with CTRL_expressions_eyeBlinkL/R curves (RT_v3k_BlinkTest) on AnimDriver + `propagate_curves_to_followers=True` (+ Face `set_update_animation_in_editor(True)`): driver curve 1.0, Face post-process (RigLogic) curve 0.0, eyelids do not move. Cause: Face follows by leader pose; the leader's curves do not reach the Face post-process ABP in the editor world. Record: `scripts/v3_scratch/h3/blink_try.py`.
Next to try: a Face-skeleton anim on the Face via a Copy Pose From Mesh face ABP (body pose kept), or the Face Control Rig track in Sequencer.
Proposed blink times (13 s clip, irregular): 2.6 s, 5.9 s, 8.3 s (with the head turn at 8.0 s), 12.2 s; each close 0.10 / hold 0.05 / open 0.20 s.

# H4

Maria R3N + v11 r16 clothes, proof shots. Scripts: `_local/characters/scripts/v3_scratch/h4/`.
1. Import: `imp.py` (deferred one-shot Slate post-tick callback, ONE FBX per call; check with `rb.py` in the next call). Target `/Game/_Local/Garments/v11/SKM_Maria_<Kind>_v11r16`, skeleton = the R3N body skeleton. Save each with `save_asset(path, only_if_is_dirty=False)`.
2. Attach: `attach.py` = one SkeletalMeshActor per garment (H4_Trousers / H4_Blouse / H4_Cardigan) at the Body world transform, `set_leader_pose_component(<Body leader>, True)`. Do NOT spawn transient (the actors vanish from the level list).
3. Materials: `mat.py` makes `/Game/_Local/Garments/v11/Mat/M_H4_Cloth2` (Default Lit, two-sided; base = Color * lerp(1, HeightTex.R, ColorVar) + Fresnel(3) * Fuzz * Sheen; normal = lerp(flat, NormalTex, NormalStrength); UV * Tile). `mis.py` makes the MIs and sets slots. Final values = BASE in mis.py plus:
   `G_MI={'MI_H4_Cardigan':{'Color':(0.40,0.245,0.245,1),'NormalStrength':0.3,'Tile':45.0,'ColorVar':0.15},'MI_H4_CardiganRib':{'Color':(0.38,0.23,0.23,1),'NormalStrength':0.4,'Tile':50.0},'MI_H4_Button':{'Color':(0.25,0.14,0.15,1)}}`
   Textures: MetaHuman Clothing Micros (knit_front N/H, weave_plain, weave_denim). Slots: Trousers [T,T], Blouse [B,B], Cardigan [Cardigan, CardiganRib, Button].
4. Shots: `shot.py` with G_VIEWS `(file, az, dist, aim_dz, cam_dz, height[, body_socket])`; show-only list = Body, Face, grooms, garments, studio panels.
Traps: transient spawn; `MP_CUSTOM_DATA0` is not in the Python API (the failed `M_H4_Cloth` stays dirty in memory - never save it); the `G_*` globals persist between exec calls (always set `G_HIDE_BODY=False` explicitly); the old Plain MIs do not fit the v11 UVs; `Package.is_dirty` does not exist (use `EditorLoadingAndSavingUtils.get_dirty_content_packages()`).

# H5
- Grey band at neck = Face component (FaceMesh_0) skirt shows between collar and cardigan neckline.
- Cloth: /Game/_Local/Garments/v11/Mat/M_H5_ClothTri + MI_H5_Cardigan, MI_H5_CardiganRib, MI_H5_Button, MI_H5_Blouse, MI_H5_Trousers (scripts v3_scratch/h5/mat_tri.py, mis_h5.py). Slots: Trousers [T,T], Blouse [B,B], Cardigan [Cardigan, CardiganRib, Button].
- Lighting channels: Studio_Key and N3_FillR on channel 1 only; R3N Body, Face, grooms and H4_* garments on 0+1; panels on 0.
- N3_FillR 65 cd. Studio_Rim 48 cd.
- H5_Backdrop SpotLight (-120,90,175) aim (-300,150,135), 15 cd, cone 32/8, atten 600, no shadows, channel 0.

# H5 phase 2
- Cardigan MIs (saved, mis_h5.py G_SAVE=True): MI_H5_Cardigan Color (.46,.27,.28) Fuzz (.28,.19,.20) Tile 50 NormalStrength 1.5 ColorVar .45; MI_H5_CardiganRib Color (.39,.225,.235) Fuzz (.25,.17,.18) Tile 45 NormalStrength 1.6 ColorVar .5; MI_H5_Button Color (.42,.24,.25). Blouse (.77,.64,.43), Trousers unchanged.
- H5_Backdrop re-aimed: SpotLight at (-60,90,200) aim (-300,170,150), 25 cd, cone outer 50 / inner 0, atten 700, no shadows, channel 0. Studio_Rim 48 cd.
- Clip driver copy: scripts/v3_scratch/h5/clip_render_h5.py (garments in show-only list, G_OUTD param, 'side' lateral offset). Original clip_render.py unchanged.
- CAM: start az -35 dist 258 aim_dz -7.7 cam_dz -4.0 side 2.0; end az -8 dist 192 aim_dz -3.8 cam_dz -3.0 side 0.0; hfov 19, dof False, smoothstep, 312 frames.
- Spread: clips/h5_spread (frames 0,39,78,117,156,195,234,273,311), H5_spread_contact.png, H5_spread_f000/f156/f311.png.

# H5 phase 3
- Grey band: Face slot 0 'head_shader_shader' (MID_MI_Skin_Head_UI_LOD0_Editable_0, a transient MID; source MI_Skin_Head_UI_LOD0). Debug test (H5_dbg_face0.png) turned the band black with the skin, so the skirt is part of the head skin slot. No override done; fix belongs to the mesh (Blender v12). Other Face slots checked: 2 saliva and 8 cartilage use M_Hide. Body slot 0 = body_shader_shader (MID_MI_Skin_Body_MHC_VT_Editable_0).
- MIs saved: MI_H5_Cardigan Color (.34,.155,.16) Fuzz (.18,.10,.11) Tile 30 NormalStrength 2.5 ColorVar .45; MI_H5_CardiganRib Color (.29,.13,.135) Fuzz (.15,.085,.09) Tile 28 NormalStrength 2.6 ColorVar .5; MI_H5_Button Color (.31,.14,.145); MI_H5_Blouse Color (.64,.52,.31) NormalStrength 0.75 (was 0.5), Tile 120.
- CAM (clip_render_h5.py): start az -38 dist 212 aim_dz -4.5 cam_dz -4.0 side 2.0; end az -8 dist 180 aim_dz -3.0 cam_dz -3.0 side 0; hfov 19, dof off, smoothstep, 312.
- Contrast test: A = Studio_Fill 60, N3_FillR 65 (kept). B = 32 / 36. Files H5_contrast_A/B.png.
- Test frames: clips/h5_spread2 (0,108,216,311) and drafts/animtest/H5_s2_f000/f108/f216/f311.png.

# H5 phase 4
- Contrast standard C: Studio_Fill 44, N3_FillR 48, Studio_Rim 48 (H5_contrast_C.png, end camera, f311). Neck crease min luma 28 (A was 40): dark, not black. Eyes keep light.
- Full render: clip_render_h5.py, G_RUN='v1_frames', G_CAM = phase 3 table passed explicitly, 312 frames, TICKS 3, WARM 16, 1920x1080. 450 s wall, 1.43 s/frame. Out: clips/v1_frames/f_0000..f_0311.png (312, none 0 bytes).
- Mux (ffmpeg from WinGet yt-dlp.FFmpeg package, on PATH): clips/Maria_clip_v1.mp4 (crf 16, 25.1 MB) and clips/Maria_clip_v1_grade.mp4 (eq/vignette/noise, 149 MB). Both h264 yuv420p 1920x1080 24 fps 13.0 s 312 frames. ffmpeg prints a harmless "chunk too big" warning on every UE PNG; PIL and ffmpeg decode all frames.
- Contact sheet: drafts/animtest/H5_v1_contact.png (every 28th frame, 4x3). Still: H5_v1_grade_f156.png (6.5 s).
- Note: the driver restore opens LS_V3Proof f150; set v3k f150 again with v3.use_seq + animtest.set_frame(150) after.

# H6 (2026-11-24, start 01:00:51) - v12 garments on Maria
- Scripts (copies, H4/H5 untouched): _local/characters/scripts/v3_scratch/h6/ imp.py, rb.py, mat_h6.py, swap.py, clip_h6.py, shot.py.
- Import: deferred, one FBX per call: G_KIND='Trousers'|'Blouse'|'Cardigan'; exec(h6/imp.py) (one-shot slate post-tick callback). Source garments/v12/export/*.fbx, dest /Game/_Local/Garments/v12/SKM_Maria_<Kind>_v12, skeleton metahuman_base_skel. Read-back: exec(h6/rb.py) (GeometryScript tri count).
- Normals: import default FBXNIM_COMPUTE_NORMALS + MikkTSpace tangents (same as v11r16; ngons in the FBX, so Unreal computes tangents).
- Counts: Trousers 22428 tris / 2 slots; Blouse 18776 / 3 slots (M_blouse, M_collar, M_btn_b); Cardigan 53252 / 3 slots. All match numbers.json.
- Materials: exec(h6/mat_h6.py) makes /Game/_Local/Garments/v12/Mat/MI_H6_BlouseButton (parent M_H5_ClothTri, MI_H5_Blouse params, Color x G_DARK 0.88 = (0.563,0.458,0.273)).
- Swap: G_VER='v12' (or 'v11' to go back to v11r16 + MI_H5_*); exec(h6/swap.py). Sets mesh, Body transform, slot MIs, leader AnimDriver, lighting channels 0+1 on H4_Trousers/H4_Blouse/H4_Cardigan.
- Saved (save_asset only_if_is_dirty=False, one per call): SKM_Maria_Trousers_v12, SKM_Maria_Blouse_v12, SKM_Maria_Cardigan_v12, Mat/MI_H6_BlouseButton.
- Proof: clip_h6.py G_RUN='h6_proof' G_FRAMES=[0,156,311] (phase 3 G_CAM) and G_RUN='h6_wide' G_FRAMES=[0,311] (dist 300 start and end). Then v3.use_seq(v3k)+animtest.set_frame(150), then shot.py views (see H6_state.md).
- Faults for the Blender repair (v12 -> v13):
  1. Back neckline: the collar does not stand at the back. It is a flat cream patch (about 10 cm wide, 2-3 cm high) on the cardigan back, below the neck. The grey Face skirt shows all round the back neckline above it, about 1-1.5 cm high (H6_nape_back, f150; also every clip frame at the shoulder tops). Fix: carry the collar stand round the back of the neck to the neck base, and raise the cardigan back neckline to meet it, so the Face skirt below the neck seam is covered from all sides.
  2. Shoulder tops: grey band about 1 cm high and 3-6 cm long between the collar leaf and the cardigan, both sides (H6_collar_close, H6_bust_front, H6_start_f000, H6_end_f311).
  3. Lower blouse button (in the V, about 7 cm under the top one) is half sunk: only a half-moon shows (H6_collar_close, H6_bust_front).
  4. Hem rib, her right front: dark marks just above the rib and small notches on its top edge (H6_waist_front, H6_bust_q34_left); already in v12/NOTES.md.
  5. Blouse edge at her left of the V is crumpled behind the cardigan band (H6_bust_q34_left); already in NOTES.md.
- Material note (not mesh): triplanar knit shows vertical seam lines on the back where the projection axis changes (H6_nape_back).

# H7 (2026-11-24, start 01:13:46) - clip v2 (v12 clothes), eye-light test, Face FBX
- Scripts: _local/characters/scripts/v3_scratch/h7/ eyelight.py (H7_EyeLight make/set/info), pics.py (contact sheet, face luma measure, eye crops; system python). Clip driver = h6/clip_h6.py unchanged.
- Clip v2: clip_h6.py, G_RUN='v2_frames', G_FRAMES=range(312), G_TICKS 3, G_WARM 16, G_CAM = final table (start -38/212/-4.5/-4.0/side 2; end -8/180/-3.0/-3.0/side 0; hfov 19; smoothstep; dof off). 449.5 s, 1.43 s/frame. Out clips/v2_frames/f_0000..f_0311.png.
- Mux: clips/Maria_clip_v2.mp4 (crf 16, 25.2 MB), clips/Maria_clip_v2_grade.mp4 (eq/vignette/noise alls=3, crf 20 preset slow, 14.2 MB). Both h264 yuv420p 1920x1080 24 fps 312 frames 13.0 s. Contact: drafts/animtest/H7_v2_contact.png.
- Eye light: SpotLight actor H7_EyeLight at (184.33, -75.16, 158.33), pitch -3.17 yaw 156.04 (midpoint of START and END clip cameras + 14 cm up, aimed at the eye midpoint). Candelas, cone inner 4 / outer 9, source radius 1, no shadows, lighting channel 1 only (no light on the panels), colour (1,0.97,0.93), atten 400, diffuse_scale 0.05, specular_scale 1.
  A 0 cd; B 11 cd (face luma +3.0% f0, +2.3% f311); C 22 cd (+5.9%, +4.5%). 40 cd with diffuse 0.2 = +19% (too strong). Files drafts/animtest/H7_eye_<A|B|C>_f000/f311.png, H7_eye_crops_f000/f311.png. Left at 0 cd.
  To turn on B: G_EL_MODE='set'; G_EL_INT=11.0; G_EL_DIFF=0.05; exec(h7/eyelight.py).
- Note: the R3N Face component mesh is transient (/Engine/Transient ... MetaHumanCharacterEditorSubsystem_0.FaceMesh_0), not a saved asset.
- Face FBX: h7/exp_face.py (one deferred post-tick call; log h7/exp_face.txt). Source = transient FaceMesh_0 of the R3N Face component. Out _local/characters/export/MariaElder_R3N_face.fbx, 4.25 MB binary, result True, no errors, dirty list unchanged (only M_H4_Cloth). LOD0 only, no morph targets.
- End state: v3k f150 (head 3.320, 0.527, 142.871), lights Key 168 / Fill 44 / FillR 48 / Rim 48 / N3_Back 70 / H5_Backdrop 25, H7_EyeLight 0 cd, G_HIDE_BODY False, CLIP_HANDLE None, v12 on H4_*, map unsaved, dirty only M_H4_Cloth.

# H8

Work (2026-11-24, helper H8). Scripts in `_local/characters/scripts/v3_scratch/h8/`. Pictures `drafts/animtest/H8_*`. Log `drafts/animtest/H8_state.md`.

- Eye light: variant B is ON (11 cd, diffuse 0.05).
  `G_EL_MODE='set'; G_EL_INT=11.0; G_EL_DIFF=0.05; exec(open(h7/eyelight.py).read())`
- Olive patch (step A): the olive tone on the left cheek and jaw is in the skin TEXTURE, not in the light. The hue gap (27 deg against 19 deg on the lit cheek) stays with a warm fill (1,.92,.84) and with +40% fill. The warm fill makes the face 3% less green but does not remove the patch. The base colour buffer gives no answer (MetaHuman skin is white in SCS_BASE_COLOR). Lights stay as they were. Picture `H8_olive_compare.png`. Tool `h8/bc_shot.py` (one shot with another capture source).
- Blouse weave (step B): new instances (parent M_H5_ClothTri), saved:
  - `/Game/_Local/Garments/v12/Mat/MI_H8_Blouse_A`: Tile 80, NormalStrength 1.2, Roughness .86, ColorVar .15, Spec .30 (fine weave, cotton poplin look).
  - `/Game/_Local/Garments/v12/Mat/MI_H8_Blouse_B`: Tile 55, NormalStrength 1.8, Roughness .88, ColorVar .22, Spec .30 (coarse, canvas look).
  - Set: `G_BL='0'|'A'|'B'; exec(open(h8/blouse.py).read())` (slots 0 and 1 of H4_Blouse; slot 2 button untouched). The scene is on '0'.
  - Picture `H8_weave_compare.png`. A and B show a thin dark line on the collar leaf edges.
- Blink (step C): OUT.
  - Method tried: Face component to single node (`G_FACE_MODE='anim'` + `h8/face_mode.py`) with `/Game/_Local/AnimTest/AS_H8_FaceBlinkTest` (Face_Archetype_Skeleton, curves CTRL_expressions_eyeBlinkL/R = 1).
  - Result: the editor does not evaluate the single-node instance. Sockets read the component origin, curves read 0, the position does not advance with play(True). The render keeps the last pose with open eyes (`H8_blink_C1_closed.png`).
  - Restore: `G_FACE_MODE='leader'; exec(open(h8/face_mode.py).read())` (proven, checked with `H8_blink_C1_restored_leader.png` against `H8_blink_C1_ref_leader.png`).
  - Not done: AS_H8_FaceClip, clip_h8.py, the seam and strip proofs. A blink in this editor set-up needs another path (for example blink curves inside the AnimDriver sequence that drives the leader pose, if the Face post-process RigLogic reads the leader curves, or a sequencer face track). Not tested.
  - Try 2 (later, same night): blink curves inside a copy of the driver sequence (`/Game/_Local/AnimTest/AS_H8_BlinkLeaderTest`, v3k + CTRL_expressions_eyeBlinkL/R = 1). The AnimDriver reads the curve as 1.0, but the Face post-process RigLogic reads 0.0. Leader curves do not reach the Face. Lids do not move (`H8_blink_C1_closed_try2.png`). The leader route is also OUT.
  - So there is no way now to render the full clip with blinks in this set-up. A future try needs the Face to evaluate its own animation (for example a sequencer face track on the Face component, or an Anim Blueprint on the Face that reads the leader pose and adds the curves before RigLogic).

# H9 (2026-11-24, 01:40-01:53)

## Clip v2b (blouse A + eye light B)
- Set-up: `G_BL='A'` + `h8/blouse.py` (MI_H8_Blouse_A x2 + MI_H6_BlouseButton). Eye light B = H7_EyeLight 11 cd, diffuse 0.05 (already set).
- Render: `h6/clip_h6.py`, G_RUN='v2b_frames', G_OUTD=clips/v2b_frames, G_FRAMES=range(312), TICKS 3, WARM 16, final CAM table, dof False. 456 s, 312 frames, no error.
- Mux: `h9/mux_v2b.sh` -> clips/Maria_clip_v2b.mp4 (25,167,200 B, crf16) and Maria_clip_v2b_grade.mp4 (13,952,326 B). Both h264 yuv420p 1920x1080 24 fps 312 frames 13.0 s.
- Checks: `h9/pics9.py contact` -> H9_v2b_contact.png; `shimmer` (B1=940,800,1340,1040 B2=740,840,1140,1080) -> H9_weave_shimmer.png. Weave stable, no moire.

## Blink try 3
- 2a single node + update_animation_in_editor True: NOT evaluated in the editor (`h9/face_test.py` G_FT='single'/'read', H9_blink_2a.png).
- 2b Sequencer Face binding: WORKS. `h9/face_test.py` G_FT='seq' builds /Game/_Local/Clip/LS_H9_FaceTest (AnimDriver v3k track + `ls.add_possessable(Face)` with a skeletal anim track; leader cleared). Face goes to AnimSequencerInstance, RigLogic reads the curves, both lids close cleanly (H9_blink_2b.png).
- 2c open-face match: FAIL. With /Game/_Local/AnimTest/AS_H9_FaceOpen0 (blink 0) the open face differs from leader mode: deeper under-eye bags and tear-trough lines (H9_blink_2c_compare.png). Head and lid bones match. Probable cause (not tested): in anim mode the Face non-leader bones / expression curves come from the test anim, not from the leader copy plus reference pose.
- 2d skipped (2c failed).
- Next try: bake the leader-mode Face pose (all Face bones at the v3k frames) into the Face anim, then add the blink curves; check the open face against leader mode first (frame 15 diff), then the seam frames 0/140/311.
- Gotcha: closing/switching away from LS_H9_FaceTest restores the Face to its pre-sequence state (here the 2a single-node state). After any Face-track sequence, run `G_FACE_MODE='leader'` + `h8/face_mode.py` again and check the mode.

## H9 part 2: clip v2c with blinks (star decision: whole clip in Face anim mode)
- The Face Sequencer track plays the BODY-skeleton sequence directly (metahuman_base_skel anim on the Face component). Face head = AnimDriver head +6 z exactly; blink curves reach RigLogic. No bone bake needed.
- Anim: /Game/_Local/AnimTest/AS_H9_FaceClip = duplicate of RT_AS_RelaxedIdle_R3_v3k + CTRL_expressions_eyeBlinkL/R (AnimationLibrary.add_curve + add_float_curve_keys), blinks at 2.6/5.9/8.3/12.2 s, close 0.10 / hold 0.05 / open 0.20 s, smoothstep keys every 0.025 s.
- Sequence: /Game/_Local/Clip/LS_Clip24_Blink = duplicate of LS_Clip24 + Face possessable (parent R3N) with AS_H9_FaceClip, 0-312, 24 fps. Script h9/blink_seq.py (G_BS='build'|'frame'|'read', G_BS_ANIM, G_BS_FRAME).
- Render a clip with blinks:
  1. `G_FACE_MODE='anim'; exec(h9/face_mode.py)` (clears the Face leader, opens LS_Clip24_Blink).
  2. `G_RUN=...; G_OUTD=...; G_FRAMES=list(range(312)); G_TICKS=3; G_WARM=16; G_MAKE_SEQ=False; G_RESTORE=True; exec(h6/clip_h6.py)` (unchanged driver; G_MAKE_SEQ False is essential, True opens LS_Clip24 without the Face track).
  3. When done: `v3.use_seq(v3k)` + `animtest.set_frame(150)`, then `G_FACE_MODE='leader'; exec(h9/face_mode.py)` and check mode ANIMATION_BLUEPRINT.
  Mux: h9/mux_v2c.sh. Contact: `python h9/pics9.py contact v2c`.
- Proofs: H9_blink_seam_compare.png (f0/140/216/311 vs v2b: no neck seam, eye points identical), H9_blink_strip.png + clips/H9_blink_test.mp4 (f56-76).
- Result: clips/Maria_clip_v2c.mp4 and Maria_clip_v2c_grade.mp4, H9_v2c_contact.png. Anim-mode open face has slightly deeper under-eye bags than leader mode (accepted by the star chat).
- ffmpeg prints "[png] chunk too big" for some frames; all frames decode (PIL check, 312 frames in the mp4). Harmless.
