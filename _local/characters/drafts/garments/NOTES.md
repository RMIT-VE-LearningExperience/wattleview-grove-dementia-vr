# Maria garments from scratch (Blender, headless) — notes

Date: 2026-11-23. Status: trousers and cardigan done. Blouse NOT made (time box).

## 1. Tool and method

- Blender 4.5.16 LTS (portable zip from download.blender.org).
  Path: `C:\Users\homie\Tools\Blender\blender-4.5.16-windows-x64\blender.exe`.
- No add-ons, no downloaded textures, no downloaded assets. All textures are procedural, then baked.
- Method ("shell from body"), in `scripts\garments\gcommon.py`:
  1. Copy the body. Push it out along the normals by the ease of each zone.
  2. Voxel remesh, then smooth. Cut the garment faces (hem, cuffs, front opening, neckline).
  3. Relax and snap the cut edges to clean lines.
  4. Short Blender cloth sim against the body (pins at the shoulders / waist, shrink or grow per zone).
  5. Smooth after the sim. Extrude the bands (rib hem, cuffs, front band, waistband, hem turn-up).
  6. UV: seams where the zones change, plus a wrap seam (underarm, inseam). Conformal unwrap, grain aligned.
     Texel density 1400 px/m on 2048 maps. A second UV map `KnitUV` is in metres (for procedural use).
  7. Bake BaseColor, Roughness and tangent Normal (Cycles, GPU). Normal map is cleaned of outlier pixels.
  8. Solidify rim (edge thickness only), export FBX + .blend.

## 2. How to run

All scripts are in `_local\characters\scripts\garments\`. Run from that folder.

| Step | Command | Time |
|---|---|---|
| Stand-in body | `blender -b -P make_body_standin.py` | ~10 s |
| Trousers | `blender -b -P make_trousers.py -- [--body PATH]` | 37 s |
| Cardigan | `blender -b -P make_cardigan.py -- [--body PATH]` | 29 s |
| Check renders | `blender -b -P render_check.py -- --tag Maria_outfit --samples 64` | ~2 min |
| Check sheet | `python compose_sheet.py Maria_outfit` (system Python + PIL) | 2 s |
| All of it | `run_all.bat` or `run_all.bat "C:\path\MH_Body.fbx"` | ~4 min |

`--body` accepts .blend, .fbx or .obj. Landmarks come from the MetaHuman armature bones,
or from `<body>.landmarks.json` next to the file.

## 3. Outputs

`_local\characters\garments\Maria\`:

| Garment | Tris | Textures | Rim |
|---|---|---|---|
| Maria_Trousers (.fbx/.blend) | 23,666 | T_Maria_Trousers_{BaseColor,Roughness,Normal}.png, 2048 | 2 mm |
| Maria_Cardigan (.fbx/.blend) | 27,980 (incl. 6 buttons) | T_Maria_Cardigan_{BaseColor,Roughness,Normal}.png, 2048 | 4 mm |

The cardigan is ~3k tris over the 25k target. Voxel 0.0125 in `make_cardigan.py` brings it under 25k.
Stand-in body: `garments\Body\Body_Standin_154.{blend,obj,landmarks.json}` (height 1.536 m).
Check sheet: `drafts\garments\Maria_outfit_check.jpg`. Single views: `drafts\garments\Maria_outfit_*.png`.

## 4. Quality — honest read

Good:
- Rib cuffs and rib hem read as real knit rib at 0.5 m. Cuffs taper to the wrist with a turned edge.
- Forearm has soft bunching folds above the cuff (from the cloth sim).
- Front band with rib, six domed buttons, open front with a V towards the neck.
- Trousers: elastic waistband with gathers, clean turned-up hem, straight leg.
- Correct silhouettes: hip-length cardigan, straight dark trousers. Colours close to Neda's sheet.

Weak:
- Cardigan body and sleeves are still a little "shell-like": the drape follows the body too closely.
  It reads as a good game garment, not as a film garment. The torso has few folds.
- Shoulder line is a little square and puffed (the stand-in shoulder caps).
- The stockinette stitch (4 mm) is at the limit of 2048 / 1400 px/m. At 0.5 m the sleeve reads as
  soft felt, not clear knit. Fix in UE: add a tiling knit detail normal on `KnitUV` (UV1) in the material.
- Small pinch dots on the seam line where the hem band joins the body.
- Colour is a little lighter and pinker than Neda's mauve-rose under the neutral check lights.
- Fit is made on the stand-in body. On the real MetaHuman body it must run again (one command).

Not tested:
- Import into UE, Chaos Cloth / Outfit resize, LODs, PICO performance.
- Animation and skinning (the garments are static, A-pose).
- The blouse (not made). Plan for `make_blouse.py`: cream (0.93, 0.88, 0.80), faint small floral,
  pointed collar (stand + fall rows), placket with 5 buttons, ease 0.012, collision 6 mm under the cardigan.
- Neda's sheet shows a cast / bandage on Maria's right forearm. It is not modelled.

## 5. UE 5.7 import steps (not done — do in the editor)

1. Import each FBX as a **Static Mesh** (import textures: off; make the material by hand).
   Material: BaseColor (sRGB), Roughness (linear, Masks), Normal (Normal map compression). UV0 = UVMap.
2. Content Browser → right-click → **Cloth Asset** with the **USD Cloth Dataflow** template. In the Dataflow:
   - StaticMeshImport → the garment mesh (render mesh only, no sim mesh for PICO).
   - TransferSkinWeights from the MetaHuman body `bodyShapeG_CombinedSkelMesh`, method Closest Point on Surface.
   - Remesh for LOD1–LOD3 (50 %, 30 %, 10 %). ClothAssetTerminal.
3. Make an **Outfit Asset** from the Cloth Asset.
4. Open the MetaHuman Character → Hair & Clothing → Outfit Clothing → **Wear**. This makes a `WI_` item
   with Pipeline = MetaHuman Outfit Pipeline.
5. If the item does not show: Project Settings → MetaHuman → Wardrobe paths → add the folder
   (slot Outfits, class ChaosOutfitAsset).
6. Known limits: tearing at armpits and thighs — fix with Paint Weight Map and SetSkinningSelection Relax.
   Resizing works in the editor only. Use render-only cloth on PICO.
   Alternative: the SkeletalMesh slot (no resizing).
Docs: dev.epicgames.com/documentation/metahuman/ — building-a-metahuman-parametric-outfit-with-an-fbx-export,
building-a-metahuman-parametric-outfit-with-a-render-mesh, getting-started-for-creating-parametric-clothing-in-metahuman,
building-an-outfit-asset-in-unreal-engine, testing-and-configuring-your-parametric-outfit-asset,
hair-and-clothing-tools.

## 6. Request: real MetaHuman body export

Please export from the Unreal Editor (the worker that owns the editor):
- Maria's MetaHuman **combined body skeletal mesh**, LOD0, bind pose (A-pose), with its skeleton.
- Format FBX. Save to `_local\characters\export\Maria_Body_LOD0.fbx`.
Then run `run_all.bat "_local\characters\export\Maria_Body_LOD0.fbx"`. `load_body` reads the MetaHuman
bone names (clavicle, upperarm, lowerarm, hand, thigh, calf, foot, neck) to get the landmarks.

## Round 2 (2026-11-23) — real MetaHuman body, blouse, defect fixes

Sheet: `Maria_outfit_check_v2.jpg` (Neda sheet over front / 3/4 / side / back renders, plus close views:
left cuff, collar, forearm + cuff, blouse collar, right cuff + hand at 0.5 m soft light, blouse collar in
the cardigan V at 0.5 m soft light). True colour: Standard view transform, exposure set on an 18 % grey card.

### Body
`_local/characters/export/MariaElder_body.fbx` (MetaHuman LOD0, A-pose, cm). It is now the default in
`run_all.bat` when the file exists. Three things were needed in `gcommon.load_body`:
- Floor shift: the root is 5.5 cm above the soles; body and landmarks move so the soles are on z = 0.
- `close_body`: the mesh is split at its UV seams (3824 open edges) and open at the neck. The offset +
  voxel-remesh shell broke into 19-25 pieces. Weld (0.2 mm) + hole fill -> 0 open edges.
- `add_neck_proxy`: the body mesh has no neck at the front (front stops at z 1.176, neck_01 is at 1.274;
  the head mesh owns the neck). A lofted neck proxy is added for the fit only. It shows as the grey
  neck in the renders. Hip search limited to |x| < 0.20 (the forearms were in the band).
Landmarks found from the bones (no head mesh needed): bust 1.065, waist 0.923, hip 0.749, crotch 0.729.

### Tri counts (MH body)
| Garment | Tris | Maps |
|---|---|---|
| Trousers | 23,602 | 2048, 1400 px/m |
| Cardigan | 21,296 (was 25k+) | 4096, 2400 px/m, baked at 8192 and box-filtered |
| Blouse | 4,260 (front panel + collar + placket + buttons only) | 2048, 1400 px/m |

### What changed
- Moire on the sleeves: the cause was not texel aliasing. A conformal unwrap of a tapered sleeve drifts
  in scale ~10x along its length, so the 4.6 mm stitch became 4 cm chevrons on the forearm. Sleeves now
  get an explicit cylinder map (arc length from the mean sleeve radius per 1 cm station x axial length).
  The cardigan bake is also 2x supersampled (`bake_maps(..., ss=2)`).
- Blouse (`make_blouse.py`): cream cotton, faint pink 5-petal floral, pointed collar (stand + fall,
  the fall grows to 8 cm points and turns sideways), placket with 4 buttons and the top button open,
  facing on the V edges. Fitted 6 mm inside the cardigan, 3 mm over the trousers.
- Blouse poke-through: the blouse is only seen in the cardigan front opening, so only a front panel
  (|x| < 13 cm, front half) is kept, plus the collar. Faces with the cardigan right behind them are cut.
  The blouse is therefore a "dickey" under the cardigan: it cannot be worn without the cardigan.
- New close views `rcuff` and `vneck` in `render_check.py` (soft front + side light, same exposure).

### Critical read against the bar in BRIEF.md (0.5-1 m, "accurate and really refined")
Passes:
- Colours: trousers dark brown-black, cardigan dusty rose (albedo ~171,111,132 vs target 176,122,134,
  a little more saturated), blouse cream (231,219,198).
- Trouser length to the top of the foot, straight leg, elastic waist gathers.
- Rib cuffs and rib hem read as real rib at 0.5 m. Sleeve stockinette now reads as knit, no chevrons.
- The blouse collar has two clear points; the floral is faint but visible at 0.5 m.
- Fit on the real body: one piece per garment, no body poke-through seen in the renders.

Fails (seen in the renders, not fixed in the time box):
- Collar: the stand crumples into small zig-zag folds where the collar ends meet the V. Torn look at 0.5 m.
- Upper sleeves and side: a few blotchy patches where the cylinder map meets the armhole seam, and a
  few small specks / dark spots on the cardigan side panel. Light swirl in the knit near the bust.
- Drape: the cardigan and trousers still follow the body (shell from body). No real elbow folds, no
  waist folds, no knee or hem break. The shoulder is a body offset, not a sewn set-in sleeve.
- No real seams (shoulder, side, sleeve, inseam): the stitch only changes direction at UV seams.
- Buttons are domed discs with no holes or shank. The placket is a raised strip, not a separate piece.
- Neda's cast / bandage on the right forearm is not modelled.

Not possible with the "shell from body" method:
- Real drape and folds (elbow, waist, knee, hem break), real seams, a real collar with stand, band and
  undercollar, a separate placket, a set-in sleeve with a soft sloping shoulder. The shell is the body
  surface pushed out; cloth sim on it only sags it a little.
- The free method that can: flat pattern pieces (front, back, sleeve, collar, collar stand, placket,
  cuff) as 2D outlines, placed around the body and sewn with Blender cloth sewing springs
  (Cloth > Shape > Sewing), simulated on the MH body as collider, then a quad remesh + bake. This is what
  Marvelous Designer does; Blender can do it for free with more set-up work. The collar and placket can
  also be hand-built meshes (pattern shape lofted along the neckline) and pinned.
- Recommendation: rebuild the blouse collar/placket and the cardigan as sewn pattern pieces before the
  close-up scenes. Keep the current trousers (they pass best). Keep the knit fine detail as a tiling
  normal on `KnitUV` in UE.

### How to run
`scripts/garments/run_all.bat` (uses the MH body if it exists; about 6 min for the garments + 6 min
for the renders; the cardigan 2x bake needs ~13 GB RAM).

Final render check (after the front-panel cut, 2026-11-23 15:47):
- Fixed: the white blouse spikes from the hands, the sleeve tops and the back are gone (back view clean).
- Not fixed: two small white blouse patches still show through the cardigan front hem (both sides),
  and the blouse edge is ragged next to the placket below the 3rd button. The collar ends still crumple.

## Round 3 (2026-11-23) — sewn-pattern cardigan: STAGE GATE FAILED, stopped

Order: rebuild cardigan + blouse as sewn flat pattern pieces in the Blender cloth sim, cardigan first as a proof,
stage gate on front/side/back/rcuff renders. The gate failed. Per the order, nothing was polished on the failed base.
**The round 2 garments stay the shipped set** (`Maria_{Cardigan,Blouse,Trousers}.blend/.fbx`, sheet
`Maria_outfit_check_v2.jpg`). Backups: `garments\Maria\*_r2.*`, `r2_textures\`.
No `Maria_outfit_check_v3.jpg`, no sewn blouse, no trouser hem fix, no bandage were made this round.

### What was built (scripts\garments)
- `sewn.py` — pattern library: `Piece` (outline sampled per segment, equal counts on seam partners, hex-grid interior,
  CDT, flat-space quad join), `Contour` (polar body envelope per 1 cm row, + 18 mm gap, arms excluded), arm axis
  smoothing and frame, `Garment` (sewing springs as loose edges, flat shape key = rest shape, push-out, sim, seam gap,
  weld, KnitUV from flat coords, `seamv` attribute).
- `make_cardigan_sewn.py` — sim stage: back, 2 fronts, 2 sleeves with a cap (cap height ~12 cm). Ease ~11 cm at
  the bust (garment girth 1.108 m), hem drafted at z 0.775. Outputs `garments\Maria\_work\Cardigan_sim.blend/.json`.
- `make_cardigan_sewn_finish.py` — rib hem, V/neck band, button band with 4 done + 1 open, tapered rib cuffs,
  seam grooves, UVs, knit material. **Written, not run** (the base failed first).
- `render_check.py` — new `--order`, `--cpu`, `--scale`, views `elbow` and `hem`.
- `run_all.bat` — optional `R3=1` block for the sim stage; default build unchanged.

### Result (sim 2 of 2: 120 frames, ~100 s on CPU, 5.6k verts) — `r3sim2_sheet.jpg`, `r3sim1_sheet.jpg`
The sim converges numerically (seam gap mean 2.2 mm, max 44 mm). The garment does not pass:
1. **It rides up.** Hem drafted at 0.775 m; after the sim the lowest vert is at 0.883 m (back) and 0.933 m (front).
   The cardigan reads as a crop top — worse than round 2.
2. **Shoulder and sleeve-cap ruffles.** Top verts reach z 1.286 m; heavy gathers over both shoulders and across the
   upper back. This is the "balloon shoulder" defect in a new form, not a fix of it.
3. **Neckline wide and off the shoulders**; the V does not sit on the neck.
4. **Crinkled cloth everywhere** (back and fronts) — reads as crushed tissue, not knit.
5. Strain p99: back 4.0x, fronts 2.3x, sleeves 1.35x — edges stay stretched near the armholes and shoulders.

### Diagnosis (most likely causes, in order)
- **Start placement.** 953 verts had to be pushed out of the body before frame 1. Those edges start stretched, the
  sim releases them, and the slack collects as ruffles at the shoulder/armhole. The armhole and shoulder of the
  contour placement sit inside the deltoid on this body.
- **Pinned sleeve cuff ring + cap/armhole mismatch.** The cuff rings are pinned at the wrist; the sleeve then pulls
  the body up along the arm, which lifts the hem. Nothing holds the hem down except gravity (mass 0.25, ramped in
  from frame 25).
- **Low bending stiffness (2) with compression 4** gives the crinkle look; real knit at this weight needs much more
  bending resistance or a coarser sim mesh.

### What to try next (in this order)
1. Unpin the cuffs; pin nothing, or pin only a few verts at the back neck. Let gravity hold the garment.
2. Place the start shape outside the body with clearance (scale the contour +25 mm at the shoulder/armhole),
   so push-out moves ~0 verts; check strain p99 < 1.15 at frame 1 before any sim.
3. Run a sewing phase with gravity off and shrinking sewing springs for 30 frames, then gravity on.
4. Bending 10–20, compression 15, coarser mesh (~3k verts) for the sim, then subdivide + shrinkwrap for the final.
5. If 1–4 do not converge in one more session, stop the Blender sewing route: drape the round 2 cardigan
   (which already has the right silhouette) as a single-piece cloth sim on the body with its current shape as rest
   shape. That fixes the folds without re-drafting the pattern.

### Critical read
Round 3 made no shippable improvement. The sewn route is the right idea for real seams and folds, but headless
Blender with springs-only sewing and no interactive tuning did not reach a fit inside the time box. The shipped set
is still round 2 with its known defects (balloon shoulders, floating collar, ragged blouse V, gathered trouser hem,
blouse dickey). Those defects stay open.

## Round 3b (2026-11-23) — round 2 garments skinned to the MetaHuman body skeleton (animation test)

Script: `scripts\garments\skin_garments.py` (about 30 s, CPU). Check: `scripts\garments\check_skinned_roundtrip.py`.
Sheet: `drafts\garments\Maria_outfit_skinned_check.jpg` (3 idle-like poses x front / 3-4 / side).

Output in `_local\characters\export\garments\`:

| File | Tris | Material slots | Textures (same folder) |
|---|---|---|---|
| `Maria_Trousers_skinned.fbx` | 23,602 | M_Maria_Trousers | T_Maria_Trousers_{BaseColor,Normal,Roughness}.png |
| `Maria_Cardigan_skinned.fbx` | 21,296 | M_Maria_Cardigan, M_Cardigan_Button | T_Maria_Cardigan_{BaseColor,Normal,Roughness}.png |
| `Maria_Blouse_skinned.fbx` | 4,260 | M_Maria_Blouse, M_Blouse_Button | T_Maria_Blouse_{BaseColor,Normal,Roughness}.png |

- Skeleton: the armature from `export\MariaElder_body.fbx`, 341 bones, names and hierarchy unchanged. The armature
  object is named `root` (it becomes the UE `root` bone). The 0.01 empty `BodyMesh_3` above it was removed and its
  scale applied: armature + mesh in metres, object scale 1, FBX export scale 1.0, apply unit scale on, no leaf bones,
  no animation. Round trip in a clean Blender scene beside `MariaElder_body.fbx`: garment bboxes match the round 2
  garments to 0.0 mm (blouse 5 mm = the step A pull-in, expected).
- Weights: nearest body triangle, barycentric interpolation of the body weights, clean < 0.01, limit 8, normalise.
  0 unweighted verts. No cardigan sleeve vert (|x| > 0.30) is torso-dominant.
- Step A: 106 blouse verts at the cardigan rib hem pulled 7 mm inside the cardigan (the white patches at the hem).
  The torn blouse edge beside the placket was NOT fixed (needs a blouse rebuild without the hidden cut). The balloon
  shoulders were NOT changed.
- Shirt buttons are separate materials; the Button materials are plain colour (no texture).

### Unreal import (editor worker)
1. Import each `*_skinned.fbx` as **Skeletal Mesh**. Skeleton = the existing MetaHuman body skeleton asset of
   Maria's body (the one `MariaElder_body` uses). Do **not** create a new skeleton. Import Animations off,
   Create Physics Asset off, Import Uniform Scale 1.0, Convert Scene on, Force Front X Axis off.
   If UE reports a bone/ref-pose mismatch, accept "use the existing skeleton" — the bone names are the body's own.
2. Import the 9 PNGs. Normal maps: compression Normalmap, sRGB off. Roughness: Masks, sRGB off. BaseColor: sRGB on.
3. Material per slot: BaseColor -> Base Color, Normal -> Normal, Roughness -> Roughness, Metallic 0. Button slots:
   plain colour (cardigan buttons dark mauve, blouse buttons off-white, roughness ~0.35).
4. In the character BP: add 3 SkeletalMeshComponents as children of the Body component, set each mesh, and set
   **Leader Pose Component = Body** (Set Leader Pose Component in the construction script).
5. Hide the body under the clothes (material mask or the body's hide/cull option), regions covered >= 90 %:
   pelvis, spine_01..04, clavicles, upper arms, forearm outer side, thighs, knees, calves down to just above the
   ankle. Keep visible: hands, wrists, feet, ankles, neck and head. The back of the right wrist stays bare (bruise):
   the round 2 right cuff already ends short of it.

## Round 3c (2026-11-23) - fixes on the skinned outfit

Sheet: `drafts/garments/Maria_outfit_skinned_check_3c.jpg` (poses 1_armsfwd and 3_spine_head, front + 3/4).
Exports overwritten with the SAME names in `export/garments/`; round 3b kept as `*_skinned_3b.fbx` and
`T_Maria_Cardigan_BaseColor_3b.png`. Re-import in Unreal = reimport the three FBX + the cardigan base colour.

1. Crotch / fly poke-through: fixed. `skin_garments.py` pushes every trouser vert that is within 3 cm of the
   body and less than 5 mm outside it to 5 mm outside (2,251 verts). No body shows in either pose.
2. Cardigan sleeves: forearm part stretched along lowerarm->hand. Left cuff ends at the wrist bone, right cuff
   12 mm shorter (half covers the back of the wrist, bruise). Cuff 0.198 m -> 0.218 (L) / 0.206 (R) from the elbow.
3. Trouser length: below-knee part stretched (factor 1.182) so the hem sits at foot-bone head - 2 cm
   (z -0.006; the round 2 hem was 0.051). Straight leg, no gather. `za + 0.012` was tried first and still read
   as mid-shin.
4. Cardigan colour: `T_Maria_Cardigan_BaseColor.png` from round 2 with HSV saturation x0.78, value x0.90,
   no hue shift. Mean (164,120,130) -> (147,117,124): dusty mauve-pink.

Not fixed (out of scope this pass):
- Blouse holes beside the lower cardigan buttons (dark gaps, read as tears at 1.5 m). These are in the
  round 2 blouse too. A 3c try (narrower poke ray + front-view ray in `make_blouse.py`) made it WORSE
  (kept 1,558 faces vs 2,714); reverted to round 2. The try is in `garments/Maria/_3c_blouse_try/`.
  Cheap fix for Unreal today: hide them by buttoning the cardigan one button lower, or a blouse rebuild
  without the hidden-face cut.
- Balloon shoulders, bandage, sewn cardigan retry.

Tris unchanged: Trousers 23,602, Cardigan 21,296, Blouse 4,260. 0 unweighted verts. Same 341-bone skeleton.

## Round 3d (2026-11-23) - blouse liner

Sheet: `drafts/garments/Maria_outfit_skinned_check_3d.jpg`. Only `export/garments/Maria_Blouse_skinned.fbx`
changed (same name, same slots); the 3c blouse is kept as `Maria_Blouse_skinned_3c.fbx`. Trousers and
cardigan FBX were re-exported unchanged.

- Finding: the dark in the blouse holes was the TROUSER waist (it reaches z ~0.98 under the blouse),
  not the body. A liner 3 mm off the body sat under the trousers and showed nothing.
- Liner (`build_liner()` in `skin_garments.py`, `--noliner` turns it off): body faces whose dominant bone is
  spine / pelvis / clavicle, from 2 cm above the cardigan hem up to the neckline (above the V only where
  the blouse covers it). Offset 3 mm out, or 2 mm outside the trousers where they are within 3 cm.
  Capped 1.5 mm inside the cardigan; capped inside the blouse only where no trousers are under it.
  3,118 verts / 5,698 faces, 39 verts with a smaller offset. Body weights copied 1:1 (clean 0.01,
  max 8, normalised). Material slot M_Maria_Blouse, all UVs on one flat cream spot (0.070, 0.148).
- First try had the liner bottom at the blouse hem: it showed as a cream band below the cardigan hem.
  Raised to cardigan hem + 2 cm, hidden by the rib.
- Result: the holes show cream cloth. Their jagged edges still read faintly (plain cream liner vs the
  printed blouse), and 2 small dark slivers stay right beside the button band (cardigan band shadow).
- Blouse now 5,477 verts; 0 unweighted.

## Round 3e (2026-11-23) - cardigan shoulders and neck

Script: `scripts/garments/r3e_shoulders.py` (opens `_work/Maria_skinned.blend`, saves `_work/Maria_skinned_3e.blend`).
Output: `export/garments/Maria_Cardigan_skinned_3e.fbx` only (21,296 tris, same armature, slots and textures).
Blouse not changed: keep `Maria_Blouse_skinned.fbx` (3d, with the liner). Trousers not touched.
Sheet: `Maria_outfit_skinned_check_3e.jpg` (top row A-pose, bottom row rounded pose; front, 3/4, side, close).

Method: cardigan verts above upper-arm head z - 0.16 and out to the upper sleeve are pulled along the
body-nearest direction to max(7 mm, blouse gap + 5 mm), shift capped at 60 mm, then smoothed in space (r 25 mm).
The front opening / button band (|x| < 0.10, front, below shoulder z + 0.03) is excluded - try 1 pulled it
and tore the band (82 mm shift).

Breadth per side over the bare body: shoulder z 1.15: +4.9 cm -> +1.6 cm. Upper arm z 1.10: +5.0 cm -> +1.9 cm.
Rounded pose: spine_03..05 5 deg each, clavicles 5 deg down + 6 deg forward, upper arms 20 deg in.

Open faults (not fixed in the time):
- Lower sleeves stay full (blouson) and read wide with the arms close to the body.
- Back neck: a dark band shows inside the blouse collar; the collar stands off the neck as a ring.
  The cardigan back neckline was pulled but the collar float was not fixed.
- Faint knit ripples near the neck where the pull is largest.
- Upper arm still +1.9 cm per side (target 1.5 cm).

## Round 3f (2026-11-23) - edge, silhouette, collar

Script: `scripts/garments/r3f_fit.py` (starts again from `_work/Maria_skinned.blend`, keeps the 3e shoulder
logic, saves `_work/Maria_skinned_3f.blend`). Output: `export/garments/Maria_Cardigan_skinned_3f.fbx`
(21,296 tris) and `Maria_Blouse_skinned_3f.fbx` (7,507 tris). Same armature, slots and textures. Trousers not touched.
Sheet: `Maria_outfit_skinned_check_3f.jpg` (panels 760x1140; rounded pose front/3-4/side/back, A front small;
neck front, neck back, chest edge, cuff). Renders show a grey neck stand-in tube (render only, not exported).

Done:
- Cardigan pull now has a floor: after the smoothing every moved vert is clamped to
  max(7 mm, blouse/liner + 5 mm, trousers + 5 mm) over the body. This removed the 3e blouse pieces at the neckline.
- Sleeves: forearm ease 2.2 cm, cuff 1.0 cm within 4-12 cm of the wrist. Gap between sleeve and body shows with arms down.
- Body sides: 2 cm ease at the sides only (front panel, pockets and back left alone). Chest breadth +6.1 -> +2.7 cm per side.
- Shoulder +1.6 cm, upper arm +1.9 cm per side (from 3e).
- Collar: neck stand-in axis neck_01 -> head (leans forward), R 54 mm. Collar stand was 57 mm at the sides
  (inside the 5 mm limit) and 69 mm at the back; the back was pulled in 10 mm (blouse and cardigan together).
- Blouse verts that came out through the cardigan button band: 29 -> 2 (27 pushed 3 mm inside).
- The 3d liner behind the side seams (2,451 faces) showed through the cardigan back in the rounded pose
  (white patches). The blouse has no back panel, so these faces were deleted.
- Front liner lifted to the blouse level (561 verts) so the cut edge has less step.

Fail list (own review):
1. Chest/belly front edge: the blouse cut boundary still reads ragged (white jagged pieces and lighter liner
   patches) in the rounded pose where the opening widens. The real fix needs the blouse rebuilt with a wider
   kept margin (make_blouse.py cut_hidden rings 4 -> about 12, or no cut at the front panel). That re-bakes
   T_Maria_Blouse_*.png and rewrites Maria_Blouse.blend/.fbx, so it was not done under the no-change rule.
   A planar print UV for the liner was tried; fit error rms 0.06-0.11, not usable.
2. Dark slits at the pocket openings and at the side seams near the back hem (pre-existing geometry).
3. Neck back: a dark ring shows inside the collar from the front (inner collar / cardigan back). The collar back
   is mostly hidden behind the cardigan back neck. Two-sided material must be set in Unreal (Content\ not touched).
4. Faint knit ripples remain on the shoulder at the largest pull (two smoothing passes, r 25 + 20 mm).

## Round 3g (2026-11-23) - full-front blouse

Scripts: `scripts/garments/make_blouse_3g.py` (copy of make_blouse.py) and `scripts/garments/r3g_skin.py`
(opens `_work/Maria_skinned_3f.blend`, swaps the blouse, saves `_work/Maria_skinned_3g.blend`).
Sheet: `Maria_outfit_skinned_check_3g.jpg` (3f panels + `belly_tq`, a 3/4 close of the belly edge).
Nothing from round 2 / 3f was overwritten. Cardigan NOT changed (use the 3f cardigan).

What changed:
- Blouse rebuilt without a front cut: everything in front of the body centre plane (side seam to side seam,
  collar to hem) is kept; back and sleeves are cut with a 12-ring margin. 8,356 verts, 15,696 tris
  (round 2 blouse 4,260 tris, 3f 7,507).
- Inner collar stand: the band-1 (collar) faces are duplicated, flipped and set 0.6 mm inward (590 faces),
  material M_Maria_Blouse. No two-sided material needed.
- New bake: `T_Maria_Blouse3g_{BaseColor,Normal,Roughness}.png` (the UV layout changed with the new cut).
- Skin stage: step A only where the cardigan covers; blouse set >= 5 mm under the cardigan (ray from the body,
  floor 1.5 mm over the body and 2.5 mm over the trouser waist), the move smoothed r 3 cm so the edge to the
  open front is a slope; back-neck faces with no cardigan over them deleted (~170); collar pulled to the neck
  stand-in (R 54 + 5 mm) with no pull in the front opening; 30 rest-pose poke verts pushed 3 mm inside.
  0 unweighted verts, 49 groups, same armature.

Fail list (own review of the sheet):
1. Belly hole NOT closed. The dark ragged hole between buttons 3 and 5 (chest_edge, belly_tq) is still there in
   the rounded pose. It is not the hidden-face cut (the front is now whole) and not the trouser waist
   (lifting the blouse 2.5 mm over the trousers changed nothing), and a 6 mm body floor did not close it
   either. Diagnostic (`_diag3g_belly_nobody.png`, `_diag3g_belly_blouse_only.png`, body and trousers hidden):
   the blouse surface itself is the cause. It has a horizontal ledge/fold across the belly (where the inward
   offset changes between covered and trouser-floor verts), and its hem below is torn into jagged spikes.
   The dark "hole" is the shadow in that fold plus the open hem. Next step: rebuild the lower front of the
   blouse shell (smooth the offset across the cardigan-hem line, close the hem), not more floor values.
2. Back neck: small cream pieces of the blouse yoke show through / above the cardigan back neckline in the
   rounded pose (neck_back). The 3f back neck had none (3f blouse had no back). Rounded pose: about 250
   blouse verts below the collar end up outside the cardigan.
3. Neckline right (neck_front, viewer's right): the torn piece is smaller but a short dark notch stays where
   the blouse front edge meets the collar.
4. Pocket openings and side seams near the back hem: dark slits remain (cardigan geometry). Not done; over the
   5-minute limit.
5. Blouse tris doubled (15.7 k). Fine for one hero character; decimate if the PICO budget needs it.

Verdict: 3g does NOT pass. For Unreal today keep the 3f blouse; 3g is an input for the next pass.

### Unreal import list (if 3g is used)
Meshes (`export/garments/`), all Skeletal Mesh on Maria's existing body skeleton:
- `Maria_Blouse_skinned_3g.fbx` (slots M_Maria_Blouse, M_Blouse_Button)
- `Maria_Cardigan_skinned_3f.fbx`
- `Maria_Trousers_skinned.fbx`
Textures (`export/garments/`):
- `T_Maria_Blouse3g_BaseColor.png`, `T_Maria_Blouse3g_Normal.png`, `T_Maria_Blouse3g_Roughness.png`
  (the 3g blouse needs these; the old T_Maria_Blouse_* do NOT fit its UVs)
- `T_Maria_Cardigan_BaseColor.png` (3c colour), `T_Maria_Cardigan_Normal.png`, `T_Maria_Cardigan_Roughness.png`
- `T_Maria_Trousers_BaseColor.png`, `T_Maria_Trousers_Normal.png`, `T_Maria_Trousers_Roughness.png`
With the 3f blouse instead: `Maria_Blouse_skinned_3f.fbx` + `T_Maria_Blouse_*.png`.

## Round 3h (2026-11-23) - lower front rebuild: does NOT pass

Diagnosis first: a raw render of the 3g source shell alone (`_diag3h_raw_front.png`, `_diag3h_raw_inside.png`,
no skinning, no fit steps) shows the crumple at the lower belly, the torn hem spikes and the crumpled collar
on the viewer's right (the "notch") are already in the shell that `make_blouse_3g.py` builds
(G.build_shell voxel 0.011 + hang + relax_boundary). The fit steps make them worse, they do not make them.

Tries (script `scripts/garments/r3h_skin.py`):
1. Smooth offset field over the lower front of the 3g shell (floor 6 mm over body and trousers, ceiling 5 mm
   under the cardigan). Fail: crumpled source faces stay crumpled; blouse came out through the cardigan sides.
2. Every lower-front vert placed again on a smooth torso envelope (outer body/trouser hit + 8 mm, drape rule,
   blur). Fail: horizontal steps and holes; moving crumpled topology onto a smooth surface folds the faces.
3. New shell: `make_blouse_3h.py` (copy of 3g: torso ease 16-26 mm with a soft ramp, smooth 0.5 x 8,
   relax_boundary 30 iters) -> `Maria_Blouse3h.*`, then the 3g fit + hem clamp + smoothed trouser lift.
   Better belly in the raw shell, but in the rounded pose a smaller tear stays at the belly near button 4,
   and the collar is more crumpled than in 3g (the extra smooth acts on the collar too).
4. = 3 with the trouser-waist lift smoothed (r 4 cm). No visible change: the tear is above the trousers, so
   the trouser lift is not its cause. Probable cause: the step at the cardigan front edge between verts
   pushed under the cardigan and verts that are not (the DISP offset). Not proven.

Pass/fail 3h (state of the files on disk = try 4):
- [FAIL] Belly: smaller tear at button 4 height, rounded pose (chest_edge, belly_tq).
- [FAIL] Hem: the clamp removed the long spikes below the hem line, but the edge is not one clean turned edge.
- [FAIL] Placket/buttons 4-6: unchanged from the shell build, not re-made as one straight line.
- [FAIL] Back neck: back yoke verts that came out in the rounded pose (463) were moved onto the body; one small
  piece still shows at the cardigan back neck (neck_back). Deleting the faces (try 1) made a hole that showed
  inside the open front neckline, so it was undone.
- [FAIL] Notch / collar viewer's right: in the source shell; worse in the 3h shell.
- [NOT DONE] Cardigan pocket and hem slits.
- [OK] Weights complete: 49 groups on metahuman_base_skel, 0 unweighted verts. 15,856 tris.

Real fix (next round): change the shell build, not the fit. In `make_blouse`, keep the old smooth for the
collar and only smooth the torso below the bust; cut the hem with a clean plane and build the turned edge
after the cut; then drop the per-vert cardigan offset in the front opening (only rings under the cardigan
need it). A fresh lower-front grid with its own UVs is the other way, about 1-2 h.

Verdict: keep the 3f blouse in Unreal. Do not import 3h.

Unreal import list (unchanged from 3g):
- Meshes: `export/garments/Maria_Blouse_skinned_3f.fbx`, `Maria_Cardigan_skinned_3f.fbx`, `Maria_Trousers_skinned.fbx`
- Textures: `T_Maria_Blouse_*`, `T_Maria_Cardigan_{BaseColor (3c colour), Normal, Roughness}`, `T_Maria_Trousers_*`
- 3h files exist for review only: `export/garments/Maria_Blouse_skinned_3h.fbx` (needs `garments/Maria/T_Maria_Blouse3h_*`,
  not copied to export/), `garments/Maria/Maria_Blouse3h.*`, `_work/Maria_skinned_3h.blend`,
  sheet `drafts/garments/Maria_outfit_skinned_check_3h.jpg`.

## Round 4a — blouse rebuilt as clean geometry (2026-11-23)

Scripts: `scripts/garments/make_blouse_4a.py` (build, bake, weights, export), `scripts/garments/r4a_render.py`
(renders + posed checks, `-- shot names` for a subset), sheet composed by `_work/sheet4a.py` (PIL).
Old shell (`make_blouse*.py`) not touched. Base: `_work/Maria_skinned_3f.blend` (cardigan 3f, trousers, body).

Method
- Front panel: one regular quad grid (57 x 107) from collar base to hem z 0.755, width = cardigan edge + 3.7 cm
  each side. Shape = height field (2.5 x 4 mm cells) over body / trousers / neck stand-in fronts, offset 5.5 mm +
  thickness, then a rolling-ball envelope (35 mm bend radius), row convex bridge over the breast valley, slope limit,
  constrained smoothing, capped 3 mm behind the cardigan inner face where the cardigan covers it. Top rows blend
  onto the collar stand bottom ring. Solidify with a weight: 2.4 mm turned hem (bottom 1.2-2 cm), 0.6 mm elsewhere,
  rim on (no back face at the edges).
- Placket: 0.8 mm raised band |x| < 13.5 mm, stitch lines and edge in the normal map, 5 pearl buttons at 72 mm
  pitch + 1 on the collar stand (r 5 mm, 1.6 mm thick, M_Blouse_Button).
- Collar: stand + 2 mm fold + fall sheet per half from a curve around the neck base (stand r 57-60 mm), two points
  at the front (point at 30 deg), fall pushed out to 3.5 mm outside the cardigan/panel (smoothed push), capped at
  r_e + 14 mm; halves welded at CF and CB; 1.4 mm thick, rim on. No back yoke.
- UVs: new; UVMap packed 0-1 (panel island + 2 collar islands), KnitUV in metres (print scale = 3f, sc 46).
  Baked `T_Maria_Blouse4a_{BaseColor,Normal,Roughness}.png` (2048) straight into `export/garments/`.
- Weights: barycentric from the body (panel: body point straight behind; collar: neck-base ring at the same angle),
  then 40 Laplacian smoothing passes over the mesh edges, clean 0.01, limit 8, normalize. 34 groups, 0 unweighted.
  First try (nearest-point weights) made a step at the trouser top and a hole when posed - fixed by this.

Pass / fail (own check, full-size renders)
- PASS front panel in the opening: smooth, no step, no crumple, soft belly curve, clean over the trousers
  (`belly_tq`, `round_front`, `blouse_only_*`). Faint long vertical soft folds only.
- PASS hem: one clean turned edge, no spike, no back face.
- PASS placket + buttons, print scale, new UVs and maps.
- PASS back neck: only the collar shows above the cardigan back neckline (`neck_back`), no yoke.
- PASS weights: 0 unweighted verts; head turn 30 deg: collar stand does not tear or cut into the neck (`neck_turn`).
- FAIL collar fall at the shoulders: where the fall meets the cardigan shoulder/neckline band (worse on character
  right, visible in `neck_front`, `neck_turn`, `round_front` shoulder tips) the cardigan cuts through the fall edge
  -> ragged edge. Cause: the cardigan shoulder rises steeply outside r 0.06 at t < 0.04; the push cap (r_e+14 mm)
  lets the cardigan through. Next: shorten the fall at 50-120 deg (t_e ~0.045, r_e ~0.072) or let the fall
  follow the cardigan surface (shrink-wrap the fall rows onto the cardigan + 3 mm instead of a radial push).
- MINOR collar print: a few stretched flower marks on the fall near the shoulders (UV shear from the push).
- NOT DONE optional cardigan slit fix (no `Maria_Cardigan_skinned_4a.fbx`).
- Script checks in `r4a_render.py` are crude (the "inside neck" count tests a capped cone and is not valid);
  judge by the renders.

Unreal import list (4a, review build - collar fail above)
- Mesh: `export/garments/Maria_Blouse_skinned_4a.fbx` (skeleton metahuman_base_skel, 2 material slots:
  M_Maria_Blouse, M_Blouse_Button).
- Textures: `export/garments/T_Maria_Blouse4a_{BaseColor,Normal,Roughness}.png` (Normal = normal map, Roughness linear).
- With: `Maria_Cardigan_skinned_3f.fbx`, `Maria_Trousers_skinned.fbx` and their textures (unchanged).
- Work files: `_work/Maria_skinned_4a.blend`, renders `drafts/garments/skin4a_*.png`,
  sheet `drafts/garments/Maria_outfit_skinned_check_4a.jpg`.

## Round 4b - blouse collar fall at the shoulders (2026-11-23)

Script: `scripts/garments/make_blouse_4b.py` (copy of 4a; only the collar fall changed), renders `scripts/garments/r4b_render.py`,
sheet `_work/sheet4b.py`. Panel, hem, placket, buttons, weight method, cardigan and trousers not changed.

What changed
- Try 1 (preferred fix): fall rows moved along the sheet normal onto the cardigan/panel + 4 mm (ray from outside, 6 passes,
  smoothed push). FAIL: the push did not converge (about 30 verts still pushed each pass), the fall ballooned at the
  shoulder and the cardigan band came through it as a large tongue (char right). Code kept, switched off (env `B4_CLR`).
- Try 2 (kept): fall shortened at 38-138 deg: edge 8 mm higher (t_e + 0.008) and 8 mm closer to the neck (r_e - 0.008),
  smooth ramp in/out (`B4_BUMP`, `B4_DT`, `B4_DR`). Collar points not changed (not sharpened). UV shear not treated.

Pass / fail (own check, full-size renders, rounded pose unless named)
- PASS front at 0.5-1 m (`neck_front`, `rest_neck_front`, `round_front`): the torn cream flaps over the knit are gone on both
  shoulders; the collar reads as one clean shape inside the cardigan neckline.
- FAIL collar over the band: at the shoulders the fall now goes UNDER the cardigan neckline band, not on top of it. The
  band cuts the fall along a wavy line (`shoulder_charR`, `shoulder_charL`); in `neck_turn_charR` a short ragged cut shows
  at the char-right band top. Smaller than 4a, but still a cut edge, not a cloth edge. Cardigan poke-through: none
  through the collar face; cut into the neck: none seen.
- PASS head turn 30 deg to char left (`neck_turn_charL`) at viewing distance; char right = see FAIL above.
- SAME as 4a back neck (`neck_back`): collar only shows as a thin rim above the cardigan back neckline.
- NOT DONE: sharper collar points, UV shear fix.
- Weights: 34 groups, 0 unweighted. Export 19,692 verts / 39,296 tris (incl. buttons).

Cause / next step: the cardigan 3f neckline band sits higher and further out than the fall at 40-130 deg, so any fall that
is short enough to avoid it goes under it, and a fall that goes over it needs a stable surface-follow. Next: build the fall
over the shoulder as its own surface from the cardigan band outer surface (sample the band top line, offset 3 mm along the
cardigan normal, interpolate the rows from the fold to that line) rather than pushing the radial sheet; or lower the
cardigan neckline band 1 cm at the shoulders (a cardigan change, out of scope here).

Unreal import list (4b, review build - over-band FAIL above; better than 4a at viewing distance)
- Mesh: `export/garments/Maria_Blouse_skinned_4b.fbx` (metahuman_base_skel, slots M_Maria_Blouse, M_Blouse_Button).
- Textures: `export/garments/T_Maria_Blouse4b_{BaseColor,Normal,Roughness}.png` (UVs changed with the collar).
- With: `Maria_Cardigan_skinned_3f.fbx`, `Maria_Trousers_skinned.fbx` and their textures (unchanged).
- Work: `garments/Maria/_work/Maria_skinned_4b.blend`, renders `drafts/garments/skin4b_*.png`,
  sheet `drafts/garments/Maria_outfit_skinned_check_4b.jpg`.
