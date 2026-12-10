# Garments v13 (helper G13) - Maria Russo, elderly

Source: `garments/v11_final_r16.blend` (v12 files not changed).
Script: `_local/characters/scripts/garments/v13/post_v13.py`.
Session: start about 01:12, 2026-11-24. Face FBX came at 01:27:05 (`characters/export/MariaElder_R3N_face.fbx`).

## Re-run

```
cd "_local/characters/scripts/garments/v13"
"C:/Users/homie/Tools/Blender/blender-4.5.16-windows-x64/blender.exe" -b --factory-startup -P post_v13.py -- --export 1 --extra 1 --realtoo 1
```
- No `--tag`: the run writes the final names (v13_final.blend, numbers.json, renders/, export/).
- `--tag tN` writes renders_tN / numbers_tN.json. `--quick` skips the pose renders. A full run is about 45 s.
- All defaults in the script are the final values (t13k + col_clr_c 0.005).

## Changes

1. Neckline closure. The collar leaf goes past the cardigan edge at the sides and the back. The V tuck (tuck_r 0.012) puts the blouse yoke under the cardigan edge at the front V. Table every 10 deg in numbers.json `overlap`.
2. Collar back. The stand height comes from the skirt top (CTOP), so the stand top is >= 2.08 cm over the skirt top. The roll push and the lift make the rolled fold. Two layers stay.
3. Stand seal (new in v13). In the stand rows under skirt_top + 1.2 cm, the stand base follows the raw neck radius (RNS = RNK lightly smoothed, never under RNK) and the gap tapers from 0.1 cm to 0.8 cm over 0.6 cm. This closes the line of sight to the grey skirt between the stand and the neck.
4. Collar clearance at the cardigan: col_clr_c 0.0035 -> 0.005. This removes a cardigan poke through the back leaf in turnL20 (that poke was also in earlier rounds).
5. Lower blouse button moved -8.54 mm and re-seated on the placket, in front of the cardigan.
6. Blouse edge at her left of the V (+X): smoothing pass (v_tuck covered 534, open 162, moved 31).
7. Hem rib at her right front (-X): smoothing pass.
8. Extra high cameras x1-x6 (`--extra 1`) to look down into the neckline.

Kept identical to v12 (checked by FBX re-import): object names, material slots and order, UVMap, vertex groups (37/23/65), 341 bones, mesh scale 1.0, armature 0.01, axes and FBX settings. Triangles 22,428 / 18,776 / 53,252 (+0 %).

## Results (final run 02:08:43-02:09:27)

- Overlap: with a leaf, min 1.17 cm at az 320 (her right front); back 1.51 (az 150) and 1.52 (az 200); sides 2.2-3.9. Front V az 10/330/340 has no leaf; there the blouse is under the cardigan by >= 1.5 cm. All azimuths pass.
- Stand height: back 130-230 = 2.51-2.70 cm; bump 2.92 (100), 3.20 (110), 3.06 (250); front 2.04.
- Stand gap at the base: back 0.88-1.08 cm; sides 0.32 (90), 0.35 (270), 0.49 (260). Top gap 0.8 cm.
- Stand top over skirt top >= 2.08 cm (az 270). No stand pokes.
- Green marker: 0 px in the 12 standard views and the 6 pose views. High views: x1 51, x2 153, x3 87, x4 30, x5 20, x6 140 px (t12x before the seal: 2279-3028 px each).
- Poses (turnL20, turnR20, nod10): no pokes. Gap min 0.08 / 0.16 / 0.34 cm (before the seal 0.61 / 0.67).

## Round log (real clock)

| Round | Clock | Note |
|---|---|---|
| face FBX | 01:27:05 | came |
| t1 | 01:31 | first run on face |
| t2 | 01:35:50 | |
| t3 | 01:39:11 | |
| t4 | 01:42 | |
| t5 | 01:43 | |
| t6 | 01:44:31 | |
| t7 | 01:45:38 | |
| t8 | 01:46:49 | |
| t9 | 01:48:27 | |
| t10 | 01:51:44 | |
| first final | 01:52:52 | |
| t11 | 01:53:30 | |
| t12x | 01:54:34 | extra high cameras: 2279-3028 green px each |
| t12a/b | 01:56:47 | |
| t13a/b | 01:59 | seal on RNE: small effect |
| t13c/d | 02:00:37 | seal on RNS base |
| t13e/f | 02:01:45 | higher seal: pokes |
| t13g/h | 02:02:40 | pokes |
| t13i/j | 02:03:49 | |
| t13k/l | 02:04:39 | t13k chosen: no pokes |
| final (t13k) | 02:05:14 | |
| t14a/b | 02:08:04 | col_clr_c 0.005 test |
| final | 02:08:43-02:09:27 | t13k + col_clr_c 0.005, exported |

## Open faults

- Stand bump of 3.2 cm at az 110 (target 2.5-3).
- Leaf dimple at about az 125.
- Green hairlines at the stand-neck contact in the high cameras x1-x5 (20-153 px).
- x6 (over the head, down into the front V) shows a green line deep in the V. Not a real view.
- Pose gap min is small (0.08-0.34 cm). No pokes, but less margin than before the seal.
- Base gap at the sides 0.32-0.49 cm, under the 0.5 cm target (seal by design).
- Hem rib at her right front: a small soft step stays (view 10, about x 313, y 665).
- View 08: a skin shade step above the top blouse button in the front opening. Not the skirt (marker 08 has 0 green).

## Files

- export/MariaElder_{Trousers,Blouse,Cardigan}_v13.fbx
- v13_final.blend, numbers.json, log_final.txt
- contact_sheet.png (marker, 18 views), contact_sheet_real.png (18 views), contact_sheet_pose.png (6 views)
- renders/{marker,real,pose}; test rounds in renders_tN, numbers_tN.json

---

## v13b (cardigan only, 2026-11-24)

Fault fixed: in UE f311 the cardigan came through the LEFT collar leaf near the shoulder (2 blots, 1.5-3 cm inside the leaf edge).
Blouse, trousers and all v13 files are unchanged. Source: v13_final.blend.

Re-run (from `_local/characters/scripts/garments/v13`, ~15 s):

    blender -b --factory-startup -P post_v13b.py -- --export 1

Options: `--tag tN` (test run, all outputs get the suffix), `--quick 01_front_bust,13_leaf_left_close` (some views; skips turnL20_shrug8 unless `--allposes 1`), `--paint mark` (ID colours in the pose renders), `--render 0`.

What it does:
1. Coverage width W per cardigan vert = distance inside the posed blouse-collar outline, along the Body normal.
2. Removes a face only if every vert has W >= cut_in 1.2 cm in rest, W >= cut_pose 0.9 cm in turnL20/turnR20/shrug8/turnL20_shrug8, and |azimuth| >= rm_az_min 70 deg (no removal at the front V: a camera looks under the leaf tips there). Nothing is closed. Weights, UVs, slots and custom normals of the remaining faces are kept (no re-smooth).
3. Pushes the hidden band inward to gap push_gap 0.7 cm target (taper: tap_off 0.002, push_taper 0.004 by W; push_az0 65 / push_az_w 20 by azimuth, so the front V is NOT pushed). Limited by body clearance body_clr 0.4 cm and an inward blouse ray. Inner shell copies the outer shell offset.

Numbers (numbers_v13b.json): 243 faces removed, tris 53,252 -> 52,767, verts 26,636 -> 26,498. Border width min 1.2 cm rest, 1.0 cm in all 4 poses, 0 verts under 0.8 cm. Push: 652 verts, max 7.0 mm, 114 limited. Pushed zone (432 verts): rest gap min 0.056 cm, p5 0.354 cm, 19 under 0.3 cm. Band body clearance min 4.91 mm.

Outputs: v13b_final.blend, numbers_v13b.json, log_v13b.txt, renders/v13b/ (24 views + marker_hole_top/left, blouse hidden), export/MariaElder_Cardigan_v13b.fbx (slots M_cardigan/M_rib/M_btn_c, vg 65, UVMap, scale 1.0).

Visual check (full size): rest, turnL20, turnR20: all PASS. turnL20_shrug8_03_q34_right: FAIL - two small cardigan (M_cardigan) slits come through the LEFT collar leaf near the collar-stand fold (ID-colour proof: renders/v13b_probe). A blouse-body sliver also comes through the collar at the same place, so the collar itself collapses in this pose. push_az0 40 (renders/v13b_t13) makes the slits smaller but does not remove them. Not fixed in v13b.

Test history: t0 = no removal (v13 equal); t1-t5 removal and push trials; t6 rm_az_min 50 -> jagged teeth in front V (rejected, use 70); t7 clean; t8/t9 pushed front band showed a faceted strip under the leaf tips in turnR20_13 -> azimuth taper on the push; t10/t11 small red dot at leaf edge in turnL20_shrug8_13 -> push_gap 0.007; t12 clean = final settings; probe = ID colours; t13 = push_az0 40 test.

## v13c (2026-11-24, G13) - band pokes under the leaf edge

Source: post_v13c.py (copy of post_v13b.py). Blouse not changed. Weights, UVs, slots, custom normals, vertex groups, scale and parent kept.

Method:
- Cut 1 = v13b rule. Cut 2 (new): remove a face when one vert has min(rest gap, pose gap) < 0.45 cm, all verts are >= 0.6 cm inside the leaf edge in rest AND in all poses, and |az| >= 50 (her left) / 60 (her right). Right side is 60 so no cut edge shows behind the far leaf in turnR20.
- Push: her left side starts at az 30 (ramp 15 deg), her right side at az 50 (ramp 20). push_gap 0.8 cm, body clearance >= 0.3 cm, inward blouse ray limit.
- New stress pose turnL20_clavL3f: head turn 20 + clavicle_l up 3 deg, forward 3 deg.

Numbers (rest, covered band, before -> after): min 0.0 -> 0.0, p5 0.081 -> 0.302 cm, verts < 0.3 cm 318 -> 45.
Hidden band (W >= 0.5 cm, 697 verts): min 0.0, p5 0.297, <0.3: 36, <0.35: 44. v13b hidden band: 19 verts < 0.3 in the pushed zone, 110 deep verts < 0.3.
Her LEFT front-shoulder: 0 verts < 0.35 cm. Left low verts only at the back (az 110-130, 8 verts, min 0.081 cm).
Her RIGHT: 36 verts < 0.35 at az -45..-57 (front shoulder) and -112..-126 (back).
Body clearance min 4.44 mm. Border width min 0.6 cm in rest and in all poses.
Pose band p5 / <0.3: turnL20 0.261/53, turnR20 0.218/56, shrug8 0.216/66, turnL20_shrug8 0.211/67, turnL20_clavL3f 0.233/60.
Tris 53,252 -> 52,337 (cut1 243 faces, cut2 217 faces).

Export: export/MariaElder_Cardigan_v13c.fbx (2,426,332 B), 52,337 tris, M_cardigan/M_rib/M_btn_c, vg 65, UVMap, scale 1.0, parent root.
Renders: renders/v13c/ (5 poses x 6 views + markers).

Re-run: cd _local/characters/scripts/garments/v13 ; blender -b --factory-startup -P post_v13c.py -- --export 1

Tests (renders/v13c_tN, numbers_v13c_tN.json):
- t1: symmetric, push_az0 50, rm2_az 50. OK, but left front-shoulder verts at az 45-58 not pushed.
- t2: push_gap 1.0, gap_need 0.6. turnR20 border 0.4 cm, no gain. Rejected.
- t3: diagnosis run (no render).
- t4: symmetric push_az0 30, rm2_az 40. Best numbers (hidden p5 0.569) but jagged cut edges show in the open V behind the far leaf (turnR20_13). Rejected.
- t5: left-only push_az0 30, rm2_az 40/50. Notch still shows in turnR20_13.
- t6/t7: rm2_az_r 60/70 -> notch gone. 60 chosen.
- t8: also push her right from az 30. Hidden p5 0.564, but faceted broken surface behind far leaf in turnR20_13 and border 0.4 cm. Rejected.
Open: her right front-shoulder (az -45..-57) still has gaps < 0.35 cm. A right-side push breaks the surface in turnR20 (t8).
