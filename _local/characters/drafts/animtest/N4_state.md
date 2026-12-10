# N4 state (started Mon Nov 23 22:47 AUSEDT 2026)

## Part 1 - v3k pose saved (22:48)
- `/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3k` (AnimSequence, 390 frames, 13.0 s) was in memory only (no file before).
- `save_asset(path, only_if_is_dirty=False)` -> True.
- File `Content/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3k.uasset`, 1,297,850 bytes, mtime 2026-11-23 22:48:15 +1100.

## Dirty packages after the save (22:48)
| Package | Decision |
|---|---|
| `/Temp/Untitled_1` (map) | Not to be saved (transient map; no map save). |
| `/Game/_Local/AnimTest/LS_V3Proof` | Ours. Not to be saved now: `v3.use_seq(anim)` rebuilds its binding and saves it itself in the rebuild. The disk copy is enough. |
| `/Game/_Local/Garments/Maria_Cardigan_skinned_5a` | Not to be saved (other helper's cardigan import). |
| `/Game/_Local/Garments/Maria_Cardigan_skinned_7a` | Not to be saved (other helper's cardigan import). |
| `/Game/_Local/AnimTest/RT_N1ref` | Not to be saved (N1 test anim). |
| `/Game/_Local/AnimTest/RT_N1case_Rb` | Not to be saved (N1 test anim). |
| `/Game/_Local/AnimTest/RT_N1case_Ka` | Not to be saved (N1 test anim). |

## Part 2 - seam crack (written 23:05)

### Cause (proved)
The Face and Body border vertices have DIFFERENT skin weights. 92 border pairs (Face vert = Body vert at rest, gap 0). 86 of 92 pairs have a weight difference: bones upperarm_out, spine_04, clavicle, clavicle_scap, clavicle_out, upperarm_fwd and others. Per pair sum|dw|: mean 0.055, max 0.12. In pose the two copies of one point move to different places, so the crack opens.

### Checks a-d
- a. Weights: the cause (above). Data: `scripts/v3_scratch/n4/d/pairs_R3N.json`, `n4/a1.py`..`a4.py`.
- b. Bone transforms: Face and Body follow ONE leader (AnimDriver), so the pose of the shared bones is equal. The ref (bind) poses of R3N Body and Face differ by up to 0.5 cm (clavicle_out), but this is NOT the render cause: a test that copied the R3 bone refs into the body made the crack WORSE (`N4_diag_WR_after.png`, continuous line). The Face post-process ABP (on or off) does not change the crack (`N4_diag_WR_noFacePP_after.png`).
- c. Committed Maria (`Content/MetaHumans/Maria`, read only): no shared border. Body top z 130.5 < face bottom 134.6; the outfit hides the gap. There are no assembled R3F meshes in `Content/MetaHumans/Src`. Nothing was changed.
- d. Normals: not measured. The base-colour/normal pass export gave white images (export fault; not retried). The lit after pictures show no shading line at the border.

### Gap number, v3k f150 (offline skin of the rest verts, cm, max / mean over 92 pairs)
| Mesh | As is | Face weights on Body border |
|---|---|---|
| R3 | 0.0376 / 0.0149 | 0.0000 / 0.0000 |
| R3N | 0.0696 / 0.0378 | 0.0000 / 0.0000 (FIX mesh, same weights model) |
Note: the offline model uses the R3 bone refs for both meshes. With the R3N own refs it still gives 0.067 for weights-only, but the render with weights-only shows NO crack. So the offline ref model does not match the render; the render pictures are the proof.

### Fix (proof only, no committed asset changed)
- Local asset `/Game/_Local/N4/SKM_R3N_Body_SeamFixW` (variant W): a copy of the R3N transient Body mesh (`BodyMesh_3`), the 92 Body border verts get the weights of their Face pair (by bone name). No other vertex, bone or normal changed. ABP_Body_PostProcess set.
- Script: `_local/characters/scripts/v3_scratch/n4/fix.py` with G_ACTOR='R3N', G_PAIRS=`n4/d/pairs_R3N.json`, G_DST='/Game/_Local/N4/SKM_R3N_Body_SeamFixW', G_BONESRC=None, G_BODYOBJ=the BodyMesh_3 object path.
- Bad variant WR (`SKM_R3N_Body_SeamFix`, weights + R3 refs): do not use.
- The R3N actor Body now shows the W mesh (leader AnimDriver). Face PP is on.
- NOT saved: the W asset has slot `body_shader_shader` = the transient MID `MID_MI_Skin_Body_MHC_VT_Editable_1` and one empty extra slot. To keep it: first set a persistent skin MI on slot 0, remove the empty slot, then save.

### Pictures (1920x1080, same neutral light: Studio_* + N3_FillR + N3_Back, R3N only, Face PP on, v3k f150)
- `N4_seam_before.png` (right shoulder top) and `N4_seam_before_chest.png`: original Body. A dotted crack shows on the shoulder and across the chest edge.
- `N4_seam_after.png` and `N4_seam_after_chest.png`: W mesh. No crack on the shoulder or the chest.
- Still visible after the fix: a skin tone/texture step between Face and Body. This is a material/texture difference, not a crack.
- Views: shoulder loc (20,30,150) aim (-3,11,130) fov 28; chest loc (45,-6,131) aim (8,0,124) fov 30.
- The chest marks are the same crack: the border runs across the upper chest (rest z 112-121) and closes with the same fix.

## Part 3 - REBUILD.md (23:06)
Part "N4 SCENE" added at the end of `REBUILD.md`: steps N4-2 (order, frame method, seam fix), N4-3 (light values), N4-4 (live actors), N4-5 (what is lost at a close without save). Verified by reading the live editor (`scripts/v3_scratch/n4/live_dump.txt`), not by a rebuild. The N4 scripts were copied from the scratchpad to `scripts/v3_scratch/n4/`.

## End state (23:06)
- Editor open, crash count 1 of 3, no new crash. No map save, no Save All.
- R3N Body shows the W fix mesh (in memory). LS_V3Proof in memory on v3k f150.
- `git status --short`: ` M Config/DefaultEngine.ini`, `?? Content/Characters.umap` (as expected).

### Best next step for production
Copy the Face weights onto the Body border verts by bone name in the body mesh that ships (in the DCC export or after assembly). The same fix.py method works on any local Body copy. Re-check after a new body constraint commit, because a commit makes a new transient Body mesh.
