# v10 garments (Maria Russo) - notes

Scripts: `_local/characters/scripts/garments/v10/`. Blender 4.5.16, `-b --factory-startup`.

## What changed vs v9
- Trousers: two leg tubes + crotch seam (gen10.py), straight leg, knee/hem girth target 42-43 cm,
  hem 2 cm over the floor with a foot-aware cut, flat waistband 3.5 cm (finish), matte material.
  Crotch cap of the hip tube at crotch-3 cm (a cap at -1.5 cm started inside the thighs and blew up the sim).
- Cardigan: envelope built without the blouse points (no batwing web), bust ease 0.11, closed front
  with overlap and 5 buttons, rib bands (hem, cuffs, front band), light Laplace after the sim only.
- Blouse: simulated against body + foundation proxy only, then tucked under the trousers and under the cardigan
  (push_under). Collar built from the neck ring (on_ring, 4 iterations to hit the 0.9 cm gap).
- Finish: cardigan pushed out >= 3.5 mm over the trousers (fixed dark trouser dashes over the rib hem) and
  >= 3 mm over the blouse below the collar; hide_behind for hidden trouser / blouse areas.
- r3: blouse quality arg (`--bl_quality`), finish `--blouse_blend`, trouser knee/shin Laplace after the sim
  (`--tr_smooth`), hem rib loop search raised to hem + 12 cm (the knit hem rides up).

## Round log (real clock, AUSEDT, 2026-11-23; start 22:24:31)
| Round | Clock | Body | What |
|---|---|---|---|
| 1 | 22:25-22:39 | MariaElder_body.fbx (old) | first drape + finish, sheet looked at |
| tr2/trA/trB | 22:38-22:43 | old | trouser variants; trousers2 and the -1.5 cm crotch cap blew up (cause: cap inside thighs) |
| 2 | 22:43-22:52 | old | full drape r2 (kind trousers, pin 2, 110 frames); finish failed (hem rib loop, cardigan hem rode up > 8 cm), fixed |
| 3 | 22:51-23:05 | **MariaElder_R3N_body.fbx** | drape r3 on R3N. Landmarks: crotch 64.2, hip 75.7, waist 93.2, bust 101.3, armpit 102.5 (old: 64.1/75.6/93.1/101.5/102.8). Neck column c z 120.8 rx 5.3 ry 5.6, same as old within 1 mm; neckline and collar ring re-derived from it. |
| 3b | 22:59-23:05 | R3N | blouse blew up on R3N at quality 10 and at 16 after frame 70-90: cloth trapped in the left shoulder / armpit crease of the fit body (x +15, z 112). Fix: quality 16, 60 frames (stable, 3 verts > 2 mm in). Pattern not changed. |
| 3t | 22:59-23:02 | R3N | trousers re-sim, pin stiffness 5, hem pin 1.0 |
| 4 | 23:05-23:08 | R3N | finish r3/r4: drape_r3 cardigan + r3t trousers + r3b60 blouse. Collar pushed out over the cardigan (collar specks fixed); bands follow the knit body push. Left: rib hem dashes, back hem curl, trouser crotch/knee/hem pooling, armpit specks. |
| 5c / 5t | 23:09-23:14 | R3N | 5c: cardigan + trousers, rib_shrink 0.04 (hem curl); 5t: trousers only, kind trousers2, quality 12. Finish r5: rib hem dashes and back curl gone, legs straighter, hip ease 4.7. |
| 6 | 23:14-23:16 | R3N | finish: blouse trim also drops blouse verts that poke through the cardigan away from its borders (`--trim_all`, `--v_keep_x 0.10`). Armpit / bust cream specks gone. |
| 7 | 23:16-23:18 | R3N | trousers r7t: thigh_ease 0.07->0.05, crotch-cap ease 0.055/0.06->0.04/0.035, hip hang 0.05->0.03. Thigh ease 13.0->9.8, seat / crotch less low. |
| 8-9 | 23:19-23:21 | R3N | collar: leaf smooth 3->8 (`--collar_smooth`), CF gap 4->9 deg (`--collar_cf_gap`), no cardigan snap at the points (`--collar_snap_az 30`). Her right point clean; her left point still has a small rolled corner. |
| 10 | 23:21-23:26 | R3N | cardigan bust envelope ease 0.11->0.135 (gen9.py), drape r10c. Bust ease only 7.4->7.8 and the hem rib broke again. Rejected, reverted. |
| 11 | 23:28-23:31 | R3N | trousers r11t: foot cut clear 0.01->0.022, rad 0.015->0.022 (gen10.py). Hem still on the foot tops, hem girth 34.8->32.0. Rejected, reverted. |
| final | 23:31 | R3N | finish with r5c cardigan + r7t trousers + r3b60 blouse (= r9 config), `finish_final.log`. |

Final sheet, numbers.json and v10_final.blend are on the R3N body. Result: NOT PASSED (self-judged), so no FBX export.

Final state (numbers.json): tris trousers 23009 / blouse 6022 / cardigan 26863, total ~55.9k. Ease bust 7.4 (low),
waist 12.0, hip 4.2, thigh 9.8 (high), upper arm 5.5. Knee 41.0, hem girth 34.8, hem 2.0 cm over the floor.
Collar gap min 0.73 / mean 1.07 / max 2.13 cm.

Open faults (visible): trouser hem lies on the foot tops and flares at the foot; horizontal knee crumple;
seat / crotch a little low; collar her-left point has a small rolled corner; hands go into the trousers in
armsdown / rforearm90 (needs a pose-aware trouser fix); small light streak at the forearm in rest front;
small body sliver in the armpit crop.

## Re-run the final (R3N)
```
B=<blender.exe>; BODY=_local/characters/export/MariaElder_R3N_body.fbx
cd _local/characters/scripts/garments/v10
"$B" -b --factory-startup -P drape_v10.py -- --body "$BODY" --tag _r5c --only trousers,cardigan --tr_kind trousers --pin_stiff 5 --hem_pin 1.0 --frames 110 --rib_shrink 0.04
"$B" -b --factory-startup -P drape_v10.py -- --body "$BODY" --tag _r7t --only trousers --tr_kind trousers2 --pin_stiff 5 --hem_pin 1.0 --tr_quality 12
"$B" -b --factory-startup -P drape_v10.py -- --body "$BODY" --tag _r3b60 --only blouse --frames 60 --bl_quality 16
"$B" -b --factory-startup -P finish_v10.py -- --body "$BODY" --drape_blend v10_drape_r5c.blend \
    --trousers_blend v10_drape_r7t.blend --blouse_blend v10_drape_r3b60.blend [--export]
```
Finish defaults now hold the round 6-9 choices (`--trim_all 1 --v_keep_x 0.10 --collar_smooth 8 --collar_cf_gap 9
--collar_snap_az 30`). The r7 trouser ease is the gen10.py default.

## Re-run on a new body
```
B=<blender.exe>; BODY=<new body fbx>
cd _local/characters/scripts/garments/v10
"$B" -b --factory-startup -P drape_v10.py -- --body "$BODY" --tag _new --tr_kind trousers --pin_stiff 2 --frames 110
"$B" -b --factory-startup -P drape_v10.py -- --body "$BODY" --tag _newt --only trousers --tr_kind trousers --pin_stiff 5 --hem_pin 1.0
"$B" -b --factory-startup -P drape_v10.py -- --body "$BODY" --tag _newb --only blouse --frames 60 --bl_quality 16
"$B" -b --factory-startup -P finish_v10.py -- --body "$BODY" --drape_blend v10_drape_new.blend \
    --trousers_blend v10_drape_newt.blend --blouse_blend v10_drape_newb.blend [--export]
```
Check first: the landmark line and the neck ring line in the drape log; `probe_blowup.py -- <blend> Blouse`
(inside > 2 mm must be near 0); then the contact sheet at full size.
