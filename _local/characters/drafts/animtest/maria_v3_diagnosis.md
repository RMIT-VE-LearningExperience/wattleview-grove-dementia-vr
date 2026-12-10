# Maria v3 diagnosis (frame 150, RT_AS_RelaxedIdle_R3_v3f) — no fixes made

Frames (ortho, same camera, front = body yaw 22.2°, side = +90°):
C:/Users/homie/AppData/Local/Temp/claude/f769517d8cedc871/67f20437-3f3f-45cc-b4f8-e2f1ca74ff19/scratchpad/v3/meas/diag/
- sheet_upper.png, sheet_full.png (row 1 = Body+blouse+trousers, row 2 = all three garments; left front, right side)
- a_BT_*.png, b_CBT_*.png single frames, meta.json
Body-only sheet: .../scratchpad/v3/meas/ortho150/sheet.png

## Numbers (cm)
| Item | Ref pose | Frame 150 | Target |
|---|---|---|---|
| Stature | 155.0 | 153.6 | - |
| Head height | 22.9 | 21.8 (bake head x0.94) | 21-22 |
| Heads tall | 6.8 | 7.05 | star read 8.5: NOT in geometry |
| Skin width at shoulder top | ~35 | 39.8 | 34-35 |
| Deltoid width (skin) | 39-41 | 42.0 | ~40 |
| Width with cardigan (max, z 105-115) | 41.7 | 44.0-44.7 | - |
| Cardigan width / head height | - | 2.0-2.05 | star read 2.5: NOT confirmed; real 1.9-2.0 |
| Shoulder joint-centre breadth | 26.1 | 31.2 | - |
| Hand length | 16.2 | - | 17 |
| Upper arm girth (mid / 0.4) | 25.9 / 29-31 | - | 27-29 |
| Neck width front, z 131 / 128.5 / 126 | - | 9.0 / 19.6 / 27 | - |
| Neck width with blouse collar z 131 | - | 17.0 | - |
| Neck width with collar+cardigan z 131 | - | 25.1 | - |
| Trunk pitch fwd | -3.4° | 7.5° | ~0 |
| Head on neck pitch fwd | - | 19.1° | - |
| Knee flex L/R | 0 | 22.7° / 18.1° | relaxed ~5 |
| Wrists in front of hip line | - | 14-15 | 0-5 |

## Neck-shoulder shape
Three layers, in order of effect:
1. Body trapezius + pose: width goes 9 cm at the chin to 27 cm at 5 cm below the chin. Head pitched 19° forward drops the chin onto the trapezius, so there is no visible neck column. Bake neck scale x1.145 and the face-mesh neck flange add to it.
2. Blouse collar: stands off the neck (17 cm at z 131 against 9 cm skin) and flares out behind the neck in the side view.
3. Cardigan: neckline rides up to 25 cm wide at z 131 and makes a high boxy shoulder with a lump on the left shoulder and a dark fold down the right chest.

## Garment faults seen
- Blouse: only the collar and the front placket render. Sides, back and sleeves are inside the body skin. Placket hangs as a flat panel off the bust (side view, black gap). Lower edge is ragged.
- Cardigan: back hump; white blouse pokes through the cardigan at mid-back and at the hem (side view). Sleeve is skin tight and already inside the skin at the ref pose (forearm up to -1.8 cm, upper arm -0.5 cm).
- Trousers: waist sits very high (near the bust line in side view).
- Hair: none (bald). Needs a groom (MetaHuman build or sign-in).

## Probable cause per fault
| Fault | Cause |
|---|---|
| Shoulders too wide (+5 cm) | BAKE SCALE: upperarm translation x1.2 (13.34 -> 16.01), +2.67 cm per side |
| Neck-shoulder shape | POSE (head 19° fwd) + BAKE SCALE (neck x1.145) + BODY flange + GARMENT (collar, cardigan neckline) |
| Head small for body | BAKE SCALE head x0.94 (ref head was 22.9, 1 cm over) |
| Stoop, bent knees, hands in front | POSE (v3d posture, clavicles fwd 4 / down 5) |
| Blouse mostly missing, cardigan hump, poke-through, sleeve clip | GARMENT MESH (fit to a different body; sleeve clip exists at ref pose) |
| Fingers off | POSE (curl, hand->middle_03 13.0 vs 14.2) + BODY hand 0.8 cm short |
| 8.5 heads / 2.5 heads reading | CAMERA/perception: not in the geometry (7.05 heads, 2.0 widths). Probable cause: bald crown + forward head pitch in the clip lens (persp, az 22, dist 500, Studio_Capture fov 31.9) |
| Clips are stills | NOT checked in this step (out of the diagnosis order) |

git status: unchanged (only M Config/DefaultEngine.ini, ?? Content/Characters.umap).

---
# Addendum (star chat items 1-5)

Frames: C:/Users/homie/AppData/Local/Temp/claude/f769517d8cedc871/67f20437-3f3f-45cc-b4f8-e2f1ca74ff19/scratchpad/v3/meas/card/
- sheet_C.png: row 1 cardigan alone in its own rest pose, row 2 cardigan alone posed (f150). Columns: front, side, back, other side.
- sheet_CB.png: row 1 cardigan + body, both in rest pose; row 2 all posed.
- sheet_CBnobody.png: cardigan + blouse posed, no body.
- hole_zoom.png: the side hole: all posed / cardigan alone / cardigan + blouse.

## 1. Side hole and the bag back
- Hole: it shows only when the body and the trousers are on. Inside it is the grey body top and the black trouser waist. Cardigan alone and cardigan + blouse: no hole. So it is NOT missing faces and NOT the blouse. It is the body flank (and the high trouser waist) through the cardigan side panel.
- Rest pose (cardigan + body): no flank poke-through. So the cause is SKIN WEIGHTS: the side panel under the arm follows the upper arm inward when the arm drops from the A-pose.
- Cardigan mesh: 9 open border loops, 454 open edges, 7 connected parts. A cardigan needs about 5-6 loops (neck/front, hem, 2 cuffs, maybe pockets). Some small extra loops exist, but they are not at the hole.
- Bag back: cardigan depth (side) is 28-30 cm at rest and 29.5-31 posed at the chest; body + blouse depth posed is 25-28. Most of the standoff is in the rest mesh (GARMENT MESH); the pose adds about 1-2 cm at the shoulder blades.

## 2. Shoulder lumps and the ragged left front edge
- Shoulder/upper-chest lumps: present in the REST pose too (sheet_C row 1). Cause: GARMENT MESH.
- Ragged left front edge with a dark fold: NOT in the rest pose; only posed. Cause: POSE + SKIN WEIGHTS.
- Rest pose also shows: the body arms come through the cardigan sleeves at the forearm/elbow (sleeves hang lower than the body A-pose arms), and a high stand collar at the back.

## 3. Trunk lean and arm hang (component space, mean over the clip)
| | Source RT_AS_RelaxedIdle_R3 | v3d | v3f | Mesh ref pose |
|---|---|---|---|---|
| Trunk (pelvis->neck_01) forward of vertical | 4.4° | 7.7° | 7.7° | -5.1° (back) |
| Trunk lateral | -1.3° | -1.3° | -1.3° | 0 |
| Spine_01->spine_05 forward | 6.9° | 8.7° | 8.7° | - |
| Neck_01->head forward | 22.7° | 18.7° | 19.7° | - |
| Upper arm L: flex / abduction / angle to trunk | 1.4 / 21.3 / 20.8° | -3.8 / 4.6 / 5.1° | same as v3d | - |
| Upper arm R | -14.9 / 16.1 / 19.9° | -5.3 / 3.9 / 5.6° | same as v3d | - |
| Elbow flex L / R | 26 / 29° | 33 / 33° | 33 / 33° | - |
| Palm L (x=her left, y=fwd) | (-0.97,-0.13): medial | (-0.98,-0.21) | (-0.94,-0.34): medial, a bit back | - |
| Palm R | (0.82,0.57): medial + 35° fwd | (0.87,0.50) | (0.92,0.40) | - |
Reading: the source already leans 4.4° forward with the head 23° forward. The v3 posture bake adds 3.3° trunk lean, pulls the arms in to the sides (abduction 21° -> 5°) and adds 4-7° elbow flex (33°). The 33° elbow flex plus the trunk lean puts the hands 14-15 cm in front of the hip line. Palms face the thighs (correct direction).

## 4. Does clip v3 move? NO.
- frames_v3 image diff: frame 0 vs 1/30/60/119 (same camera): mean 0.48 grey levels, max 37, about 46 of 2 M pixels over 20. Same for 120-269 and 270-359. This is render noise. Clip v3 is one static pose.
- Live bone probe on R3 Body:
  - `animtest.set_frame(270)` alone (the clip_v3 method): head, hands, spine_05, lowerarm: bit-identical to before. No pose change.
  - `v3.use_seq(v3f)` + `set_frame(270)` in one call, read in the next call: hand_l moved 1.1 cm from f150, head axis 4°. With `set_frame(0)`: hand_l 3.5 cm from f270, head axis 8.5°.
  - So the proven method is use_seq + set_frame in the same call, read or shoot in the next call.
- The anim itself moves little: over 13 s the head range is about 2 cm, hand_l up to 4.9 cm, max bone rotation 8°. A correct render of this idle will still look almost still. A clip that "is animated" needs a source with more motion (breathing, weight shift, head turns, gestures).

## Editor state left
- Sequence LS_V3Proof on v3f, frame 150.
- New transient actors TMP_K4_CardRest and TMP_K4_BodyRest at y -1500, hidden. Not saved. No assets saved except LS_V3Proof (use_seq saves it, /Game/_Local).
