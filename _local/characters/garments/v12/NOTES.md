# v12 garments (Maria Russo) - notes

Source: `garments/v11/v11_final_r16.blend` (r16 set). Script: `_local/characters/scripts/garments/v12/post_v12.py`
(post-process on the rest-pose mesh; the armature modifier stays, moved verts keep their weights).
Blender 4.5.16, `-b --factory-startup`. Run: 2026-11-24, 00:28-00:52 AUSEDT.

## Re-run (Git Bash, from `_local/characters/scripts/garments/v12`)
```
B="C:/Users/homie/Tools/Blender/blender-4.5.16-windows-x64/blender.exe"
"$B" -b --factory-startup -P post_v12.py -- --export 1        # ~10 s: renders/, numbers.json, v12_final.blend, export/*.fbx
# test round: --tag tN --quick view1,view2 (no pose renders, writes renders_tN/, numbers_tN.json)
# contact sheet: "$B" -b --factory-startup -P sheet.py -- <abs>/contact_sheet.png 5 420 <abs img> <label> ...
```
All defaults in the script are the final values (light_k 0.3, ua_add 0.0085, fa_add 0.0012, wr_add -0.005,
waist_smooth 25 on z 0.84-1.03, col_lift 0.0055, col_iters 3, bl_v_smooth 4).

## What changed vs r16
1. Bust: per-row 2D convex hull of the bust region + 0.4 cm ease, hang below the apex with slope 0.25 (1 cm in per
   4 cm down), blur, fades to top / hem / sides, radial move. Buttons move rigidly with the band. One soft mound.
2. Neckline: knit neck border pulled up and in to the neck base (max 0.78 cm). Blouse kept under the cardigan.
3. Collar: new shirt collar. Stand 2.0-2.5 cm, roll, fall walked down each column with a fixed step on a floor
   (rays from the neck axis to cardigan +3.5 mm and blouse +3 mm, 5 samples per vert), 3 smoothing passes between
   columns, then a vertical lift (min 5.5 mm over the knit seen from above, for the flat shoulder tops).
   Solidify 1.5 mm. Points 2 cm apart at the CF. Placket 2.5 cm (6 cols), buttons 1.1 cm, 7 cm apart, 2 in the V,
   own slot `M_btn_b`.
4. Cardigan: solidify 3 mm inward (offset -1, rim, even offset OFF - even offset made spikes). Buttons split off
   before, joined after.
5. Sleeves: radial add upper 8.5 mm, fore 1.2 mm, wrist -5 mm, scaled by the arm bone weight (torso verts are not
   moved). 2-3 folds at the inner elbow (3.5 mm) and stacked folds above the cuff (1.6 mm).
6. Rib bands: 6 smooth passes (rib-only verts) before the solidify. Waist zone of the knit smoothed (25 passes, xy).
7. Trousers: crotch / upper-thigh zone smoothed (1286 verts) + clamp (13 verts).
- Blouse vs the solid cardigan: radial + front (+y) ray checks, smooth the V zone, check again (725 / 490 verts).
- Renders: Standard view transform, 5 lights x 0.3, Body visible, EEVEE 1200 px.

## Numbers (numbers.json)
- Tris: Trousers 22,428; Blouse 18,776; Cardigan 53,252; total 94,456.
- Slots: Trousers [M_trousers, M_waistband]; Blouse [M_blouse, M_collar, M_btn_b]; Cardigan [M_cardigan, M_rib, M_btn_c].
- Vertex groups: Trousers 37, Blouse 23, Cardigan 65.
- Bust girth: body 96.7, cardigan 111.5, ease 14.8 cm (z 1.06).
- Arm ease (girth, cm): upper 8.1, fore 6.1, wrist 3.9 (target ~2: the 4.5 mm body clamp stops it).
- Collar gap to the neck: min 0.68, p10 0.98 cm. Stand 2.0-2.5 cm. Collar 1.5 mm, cardigan 3 mm.
- Buttons: blouse 2 (in the V), cardigan 5.
- FBX: unit 1.0, all node scales 1.0 (same export settings as r16: x100, unit scale 0.01, -Z fwd, Y up, no leaf bones).

## Differences from r16 that the Unreal import must know
- Blouse has a third material slot `M_btn_b` (blouse buttons).
- Collar and cardigan are solid (closed shells): about 1.7x the r16 tris (94k vs 54k).
- FoundationProxy objects are not in the set.
- Ngons are present (Blender warns: no tangent export) - let Unreal compute tangents (same as r16).

## Open faults (render)
- Small dark marks just above the hem rib on her right side (waist_up, full_front).
- Hem rib: small notches along its top edge (waist_up).
- Blouse edge at the V is a little crumpled behind the band (bust_tq_right, A_collar).
- Wrist ease 3.9 cm, not 2 cm. Elbow folds are subtle at full-body distance (full_front).
- A few small cream specks at the collar back corner in pose B (B_nape).

## Round log
| Tag | Clock | What |
|---|---|---|
| t1-t2 | ~00:30-00:36 | first build; even-offset solidify spikes -> off; light_k; body visible |
| t3-t6 | ~00:36-00:44 | collar vs knit: reorder, polar floor (cape), push walk (crumple), fixed-step floor walk (clean, pink wedge left) |
| t7 | 00:45 | multi-sample floor + blouse fix vs the solid cardigan: wedge stays |
| t8 | 00:47 | vertical collar lift: wedge gone |
| t9 | 00:48 | blouse front (+y) check: V specks gone |
| t10-t12 | 00:49-00:50 | sleeve ease, wrist pull, arm-weight mask (torso smudge gone), girth radius 7.5 cm |
| t13-t14 | 00:50-00:51 | waist smoothing |
| final | 00:51 | export + renders + contact sheet |
