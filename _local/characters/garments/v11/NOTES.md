# v11 garments (Maria Russo) - notes

Scripts: `_local/characters/scripts/garments/v11/` (copies of v10 + `gen11.py`, `drape_v11.py`, `finish_v11.py`,
`finish_v11_part2.py`). Blender 4.5.16, `-b --factory-startup`. Body: `MariaElder_R3N_body.fbx`.
Cardigan and blouse drapes are the v10 ones (read only): `garments/v10/v10_drape_r5c.blend`, `v10_drape_r3b60.blend`.

## What changed vs v10
- Trousers: procedural, no cloth sim (`gen11.trousers_proc`, `drape_v11.py --tr_kind proc`). Per leg, polar rings
  (96 azimuths, 5 mm steps) round a fitted leg centre line: body slice hull + ease (waist 0.4, hip 0.7, crotch 1.0,
  thigh 1.2 cm), cloth falls from the widest point above (slope front 0.30, back 0.16, outer 0.12, inner follows the
  body). Straight cone from under the crotch to the knee (target 42 cm), then knee -> hem (40 cm), min 1 cm off the
  body. The two half tubes overlap 1.2 cm past the centre plane above the crotch (voxel union = one seat) and part
  with a smoothstep below it (smooth crotch curve). Hem = plane cut 6 cm over the floor, ring checked against the
  foot hull at that height (+8 mm). Soft front crease + 2 soft long folds (2 mm / 1.2 mm displacement).
  Finish: no trouser Laplace (`--tr_smooth 0`).
- Cardigan neckline: the neck border (|az| > 55 deg, blended 55-80) is pulled in to the neck column + 1.7 cm
  (`--car_neck_off`), interior falloff 5 cm, before the rest clean and the rib bands, so the knit covers the
  shoulders from the neck base. The V and the front band are not changed.
- Collar: rebuilt symmetric. Columns at fixed azimuths (3 deg) on her right side, mirrored to her left. Leaf 4 cm
  (back / sides), 5.2 cm at the points (`--collar_leaf`, `--collar_leaf_pt`); monotone out-and-down profile; edge
  smoothing along the boundary; leaf lifted 3 mm over blouse and cardigan.
- Blouse: faces above the armpit with |az| > 58 deg and more than 2.6 cm off the neck column are removed
  (`--bl_neck_keep`, `--bl_keep_az`): no blouse on the shoulders, a neat strip stays under the collar.
- Sheet: two more crops (back neck, collar front). Export to `garments/v11/export/MariaElder_<k>_v11.fbx`.

## Round log (real clock, AUSEDT, 2026-11-23; start 23:36:06)
| Round | Clock | What |
|---|---|---|
| tr1 | 23:42-23:43 | procedural trousers, first build: calf / knee back through the cloth, breeches thigh |
| tr2 | 23:44 | straight cone crotch -> knee: silhouette good; calf holes stay (fit-body slices too thin) |
| tr3 | 23:45 | slice slab 4 -> 10 mm below the crotch + clearance re-enforced after smoothing: no holes |
| r1 | 23:48 | first full finish: collar leaf lies flat on the shoulders (wide cream band) |
| r2-r3 | 23:50-23:51 | taller stand, leaf turns down; collar verts out to 12 cm at az 105-135 (`on_ring` snaps to the trapezius) |
| r4 | 23:52 | clamp on the stand radius: collar gap 0.88-1.35 cm (mean 0.95) |
| r5-r9 | 23:53-23:56 | leaf lift over the rib: normal lift = lumps, far radial ray = wings, local radial = pink shards |
| r10 | 23:57 | local radial lift (3 passes) + smoothed normal lift (4 passes): neat band |
| r11 | 23:57 | `leaf_out` 0.55: flat symmetric front points, narrow back band |
| trq | 23:58 | trousers test `--sl_o 0.6 --hip_e 0.005`: no change in hand intrusions; knee 45.2 -> rejected, trp kept |
| r12-r13 | 23:59-00:01 | intrusion position log: the 4 cardigan verts are in the hand at the cuff (x 37 cm, z 81 cm) |
| r14 | 00:02 | push cardigan verts out of the visible hand / wrist (1.5 mm): cardigan intrusions 4 -> 0 in all poses |
| r15 | 00:02 | `--wr_keep 0.05` (blouse kept only 5 cm past the wrist): sleeve specks and armpit sliver gone. FINAL |

## Final numbers (r15)
- Visible skin intrusions: rest 0/0/0, narrow 0/0/0; armsdown Trousers 100, rforearm90 Trousers 52 (blouse, cardigan 0).
- Collar gap 0.88-1.35 cm (mean 0.95). Bust ease 7.4 cm. Hip ease 3.1 cm. Knee girth 44.0 cm, hem girth 39.4 cm,
  hem 6.0 cm over the floor. Upper arm ease 5.5 cm.
- Tris 54,295 (Trousers 22.4k, Blouse ~5.2k, Cardigan 26.7k). FBX: Trousers 1.50 MB, Blouse 0.87 MB, Cardigan 1.68 MB.

## Re-run (Git Bash, from `_local/characters/scripts/garments/v11`)
```
B="C:/Users/homie/Tools/Blender/blender-4.5.16-windows-x64/blender.exe"
BODY="<repo>/_local/characters/export/MariaElder_R3N_body.fbx"; V10="<repo>/_local/characters/garments/v10"
# trousers (once, ~13 s): drape_v11.py --tr_kind proc -> garments/v11/v11_drape_trp.blend
"$B" -b --factory-startup -P finish_v11.py -- --body "$BODY" --drape_blend "$V10/v10_drape_r5c.blend" \
  --blouse_blend "$V10/v10_drape_r3b60.blend" --trousers_blend v11_drape_trp.blend --wr_keep 0.05 --export 1
```
(~25 s; writes v11_finish.blend, numbers.json, contact_sheet.png, export/*.fbx)

## Open faults
- Hands go into the trousers in armsdown (100 verts) and rforearm90 (52). The hand / forearm verts are up to 2.8 cm
  inside the body itself at those poses: a pose / skin fault, the trousers cannot fix it.
- Knee girth 44.0 cm (target ~42): the cone is pushed out by the body clearance at the knee.
- Cuff: a small jagged pink shard of the sleeve shows under the rib cuff (cuff crop). Cuff ease not measured.
- Bust dents (two small dimples under the bust) stay.
- Small lumps on the collar leaf at the back-shoulder corners.

## Round r16 (repair, 00:04-00:10, AUSEDT 2026-11-24)
r15 kept unchanged: `export_r15/` (copy of the r15 FBX), `renders_r15/`, `numbers_r15.json`, `contact_sheet_r15.png`.
`export/` and `renders/` still hold r15. r16 outputs: `export_r16/`, `renders_r16/`, `numbers_r16.json`,
`contact_sheet_r16.png`, `v11_final_r16.blend`; comparison `renders_r16/compare_r15_r16.png` (r15 row over r16 row).
New args (all default off = r15 behaviour): `--tag` (output suffix), `--border_smooth N` (1D smooth of the knit neck/V
border, V point fixed), `--band_row_smooth N` + `--edge_wale f` (smooth the Rib_front rows along the loop, wale
amplitude on the rolled edge x f), `--hand_push_radial` (default 1: the cuff verts pushed out of the hand move only
across the arm axis; the r14/r15 push along the hand normal made the cuff shard), `--cuff_cut` (tested, 0 faces: the
knit cuff border was clean), `--hand_push 0` (test only).
| Round | Clock | What |
|---|---|---|
| r16a | 00:05 | border smooth 8 on neck + cuff borders: back neck better, cuff worse (sleeve through the rib) -> cuff dropped |
| r16b | 00:06 | cuff cut: 0 faces; the knit border is not the shard |
| r16t | 00:07 | hand push off: shard gone -> the r14 push (along the hand normal) made it |
| r16c | 00:07 | radial hand push: shard gone, cardigan intrusions 0 |
| r16d/r16 | 00:08-00:09 | Rib_front row smooth 6, edge wale 0.3: smoother V band edge. FINAL |
Re-run: as r15 plus `--tag r16 --border_smooth 8 --band_row_smooth 6 --edge_wale 0.3 --export 1`.
r16 numbers: intrusions 0 except armsdown Trousers 100 / rforearm90 52 (as r15); tris 54,231; bust ease 7.4; collar gap
0.88-1.35. Open: faint light line along the front band edge (left view), small serrations at the cuff rim bottom,
small dent at the back-shoulder corner of the collar, the two waist dents (bust_tq) stay.
