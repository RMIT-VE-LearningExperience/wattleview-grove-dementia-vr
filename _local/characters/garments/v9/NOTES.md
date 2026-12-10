# Maria garments v9 — cloth drape

Scripts: `_local/characters/scripts/garments/v9/` (v8 modules copied in unchanged: `v8common.py`, `v8shape.py`,
`v8garm.py`, `sheet.py`; v9 code: `v9lib.py`, `gen9.py`, `drape_v9.py`, `finish_v9.py` + `finish_v9_part2.py`).

## Re-run (one body FBX in, everything out)

```
B="C:/Users/homie/Tools/Blender/blender-4.5.16-windows-x64/blender.exe"
cd _local/characters/scripts/garments/v9
"$B" -b --factory-startup -P drape_v9.py  -- --body <MariaElder_body.fbx> --frames 70
"$B" -b --factory-startup -P finish_v9.py -- --body <MariaElder_body.fbx> [--export]
```

Stage 1 (~5 min) writes `v9_drape.blend`, `drape_log.json`, `renders/drape_*.png`.
Stage 2 writes `v9_finish.blend`, `v9_final.blend`, `numbers.json`, `renders/f_*`, `renders/c_*`, `contact_sheet.png`,
and with `--export` one FBX per garment in `_local/characters/export/garments/v9/`.

## Pipeline

1. Fit body `F` (`S.make_fit`) and landmarks `L` (`S.measure`: bone heads + measured slices), design `D = G.design(F, L)`.
2. Foundation proxy (`V.foundation_proxy`, collision only, never exported): bust form from bust_z+8.5 cm down to
   bust_z-15 cm with the under-bust slope filled (no apex points, no under-bust shelf); seat bridge from hip_z+3 cm
   to crotch_z-2.5 cm (buttock cleft and crotch bridged). Both are capped closed tubes.
3. Ease envelopes (`gen9.py`): convex hulls of body+proxy every 5 mm, a hang rule (each slice includes the slice
   above contracted by slope·dz, so cloth falls straight off the bust and seat), then a Minkowski offset per slice so
   that garment girth = body girth + ease(z). Sleeves are rings round the shoulder→elbow→wrist chain.
   Cardigan ease: hem/hip 10, waist 12, bust 9, armpit 8 cm; sleeve +6 cm upper arm, cuff close.
   Blouse: 7/8/6/5 cm. Trousers: waist 3, hip 5, crotch 6 cm, straight legs, min 43 cm girth below the knee.
4. Tubes are joined by a 4 mm voxel remesh + smooth, then QuadriFlow (FACES mode, faces = area / edge², edge 9 mm).
5. Cuts: plane cuts at hem / waist / trouser hem (floor + 2 cm), implicit cuts for cuffs (near the wrist only),
   neck (`G.neck_field`) and the cardigan V (`G.v_width` above zB).
6. Cloth sim (`V.simulate`), order trousers → blouse → cardigan, each against the fit body + proxy + the frozen
   layers below. Collision distance 3.5 mm, self collision 3 mm, quality 10, collision quality 4, friction 5.
   Pins only: waistband border (trousers, 3 cm falloff), neck/shoulder border above armpit+5 cm (tops, 2.5 cm).
   Knit (cardigan): mass 0.35, tension 8, bending 0.15. Woven: blouse mass 0.15 / tension 30 / bending 0.3;
   trousers 0.3 / 35 / 1.0. Rib shrink 12 % on the cardigan hem (4 cm) and cuff (5 cm) borders. Result applied.
7. Finish: rest resolve (each layer pushed ≥ 2–2.5 mm off body/proxy/lower layers), corrugated rib bands
   (hem 4 cm, cuffs 5 cm, front band 2.5 cm, placket), 5 buttons on the placket, blouse collar (stand 1.3 cm,
   leaf 5 cm, 6.2 cm at the points, lies 3 mm over the cardigan), rims (cardigan 3 mm, trousers 1.2 mm,
   blouse 0.6 mm).
8. UVs: one cylinder per panel (torso, each sleeve, each leg); u = angle × panel radius, v = along the grain
   (up, or along the arm). Same scale on all panels: **1 UV unit = 100 cm** (bands: 1 unit = 1 m as well).
9. Skin: per garment vert, nearest fit-body triangle, barycentric mix of the body weights, 3 smooth passes,
   12 extra passes within 9 cm of the armpits and the crotch, max 4 influences, normalised. Armature modifier on
   `root`. FBX export via `C.export_fbx` (cm, root scale 1).

## Why the old sims failed

The v7/v8 shells started on the skin with no ease and no foundation proxy, so the cloth had nothing to fall from
and caught in the bust apex and the buttock cleft. They also ran few frames, had no self collision and no rib
shrink, so the result was shrink-wrap with crinkles rather than drape.

## New body: nothing is fixed to vert indices or typed coordinates

All fit lines come from the body FBX at run time:
- neck ring (`F.neck`: centre, rx, ry) and the neckline field `G.neck_field` are measured on the body mesh;
- shoulder line / acromion, armpit height, bust, waist, hip, crotch, floor come from bone heads and measured
  slices in `S.measure` (`L`); `G.design` derives hem, zB (V point), pit line and neck points from them;
- the armhole is not a cut line: sleeves are rings round the measured shoulder→elbow→wrist chain, unioned with the
  torso by the voxel remesh, so a new shoulder slope moves the armhole with it;
- pins are found by graph distance (`gen9.bnd_dist`) to the cut borders selected by landmark heights
  (border above armpit_z+5 cm, border at the waist), never by index;
- ease, proxy extents, cuffs and hems are offsets from these landmarks.
So one re-run with `--body <new fbx>` refits everything.

## Results and faults

See `numbers.json` and `contact_sheet.png`. Status and the faults seen are in the round log below.

## Round log

Round 1 (2026-11-23): NOT passed, stopped on the time limit. Faults seen on the sheet:
- trousers: the upper tube + leg tubes voxel-union into one webbed bag between the legs (culotte look); hems
  gather and pool on the feet; the sim never settled (7-13 cm per 10 frames).
- blouse sim was unstable (max move 43 cm, caught between body and the thin trouser shell); blouse pokes
  through the cardigan as white patches (Cardigan_through_Blouse 1538 verts at rest).
- blouse collar floats wide off the neck and the cardigan rib front band partly hides under it; neck band shreds.
- cardigan front is closed below the V (reads as a pullover with a fake placket); bust/waist ease measured
  36/48 cm (the slice includes the sleeves; real torso ease not measured cleanly).
- 80.9k tris (budget about 60k): cardigan 42k, mostly the rib bands (sampling too fine).
Next fixes: legs as separate tubes cut by a crotch plane (no union below the crotch), hem 2 cm off the floor with
pinned hem weight, blouse sim against body+proxy only then push-out of the blouse under the cardigan, open
cardigan front with a real lap, collar built from the measured neck ring, band sampling 4 mm.
