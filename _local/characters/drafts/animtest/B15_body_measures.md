# B15: bare body measures, MariaElder_R3N (rest pose) vs women 80+

Date: 2026-11-24. Helper B15. Measure only; no mesh changed, no export, no .blend saved.

## Method
- Blender 4.5.16 headless. Imported `_local/characters/export/MariaElder_R3N_body.fbx` and `MariaElder_R3N_face.fbx` into an empty scene (read-only).
- Units: FBX is in cm; the importer puts a 0.01 empty above each mesh, so world values are metres. All values below are cm.
- Stature = face-mesh top (1.4932 m) minus body-mesh sole (-0.0553 m) = **154.85 cm**.
- Pose: **A-pose rest**, upper arm 37 deg from vertical. Bones match the mesh (checked by vertex-group centroids).
- Torso girths: horizontal plane slices; the loop that holds the midline is the torso (arms excluded). "per" = true perimeter, "hull" = convex-hull perimeter (= tape measure).
- Limb girths: planes perpendicular to the bone axis (thigh, shank, humerus, forearm); loop that holds the axis point.
- Landmarks: bust point = most forward vertex 3-16 cm from midline; underbust = most recessed front point below the bust (fold); waist = narrowest torso loop between pelvis+5 cm and underbust-3 cm; abdomen = most forward midline point between crotch+5 cm and waist; buttock = most rear point; crotch = lowest midline vertex; acromion = point where the top silhouette line turns down more than 30 deg; menton = lowest midline chin point 3 cm forward of the neck.
- Kyphosis / CVA are rest-pose values only. The posed values come from the other helper (Unreal).
- Scripts: `_local/characters/scripts/v3_scratch/b15/b15_measure.py` (measures + renders), `b15_garments.py` (clearance), numbers in `b15_numbers.json`, `b15_garment_clearance.json`.
- Pictures: `_local/characters/clips/b15_body/b15_front.png`, `b15_side.png`, `b15_back.png` (1100 x 1800), `b15_sheet.png`.

## Table (cm unless stated). Flag: ok / EDGE / OUT / n/m

| Measure | Body | Survey or ESTIMATE (woman 82) | Flag |
|---|---|---|---|
| Stature | 154.85 | 155.6 (145.3-166.7) S1 | ok |
| Head height (vertex-menton) | 25.6 | 21.5 (20.5-22.0) ESTIMATE in file | OUT (+3.6); method check: menton read from midline profile, render agrees within 1 cm |
| Heads tall | 6.06 | 7.0-7.4 | OUT |
| Chin height | 129.3 | 132-134 ESTIMATE (stature - head) | OUT (low chin / short neck) |
| Neck girth, perpendicular to neck axis, mid | 31.1 (w 9.0, d 11.1) | 33-36 ESTIMATE | OUT (-2) |
| Acromion height | 125.8 (0.81 H) | 122-127 ESTIMATE | ok |
| Shoulder-top skin width (turn point x2) | 32.5 | 34-37 ESTIMATE | OUT (-1.5) |
| Glenohumeral joint breadth | 26.2 | 28-32 ESTIMATE | OUT low |
| Shoulder slope | 16.9 deg | 18-25 ESTIMATE | EDGE (square) |
| Bust girth (hull / true) | 94.3 / 99.1 | 92-102 ESTIMATE | ok |
| Bust point height | 106.9 (0.69 H) | 104-110, 0.68-0.71 ESTIMATE (ptotic) | ok |
| Bust point above the fold | 4.4 (bust 106.9, fold 102.5) | -2 to +1 ESTIMATE (82 y: ptosis grade II-III, nipple at or below fold) | OUT (high, young) |
| Bust projection (front of bust point vs fold) | 4.4 | 3-6 ESTIMATE | ok |
| Bust - underbust girth (hull) | 13.0 | 10-16 ESTIMATE | ok |
| Bust point spacing | 14.3 | 20-24 ESTIMATE (old breast falls lateral) | OUT (narrow, young) |
| Underbust girth | 81.6 (h 102.5) | 80-90 ESTIMATE | ok |
| Natural waist (narrowest) | 83.3 at h 99.0 (just below fold) | 91.7 (73.6-109) S2 | ok (low side) |
| Waist at 0.60 H (h 92.9) | 88.7 (w 31.2, d 23.5) | 91.7-98.3 (73.6-118.8) S1/S2 | ok |
| Waist height | 99.0 narrowest / 92.9 std | 90-96 ESTIMATE | narrowest OUT high (no waist) |
| Abdomen girth (h 88.3) | 96.4, depth 25.8 | depth 24-29 ESTIMATE; girth 95-108 ESTIMATE | ok |
| Abdomen forward of bust line | -0.3 (level with bust) | -4 to +2 ESTIMATE | ok (soft belly present) |
| Hip/buttock girth (h 80.1) | 101.1 (hull 100.0), w 37.1, d 25.5 | 101.5 (85-120) S3; 99.4 (85.2-118.3) S2 | ok |
| Waist/hip | 0.82 (narrowest) / 0.88 (0.60 H) | 0.95 S3 | EDGE / OUT low (more hourglass) |
| Buttock projection vs back at waist | 4.2 | 2-6 ESTIMATE | ok |
| Crotch height | 69.9 (0.45 H) | 67-71 ESTIMATE | ok |
| Vertex-crotch / stature | 0.55 | 0.54-0.57 ESTIMATE | ok |
| Mid-thigh girth | 42.4 | 46.8 (37.9-57.6) S2 | ok (low side, about p20) |
| Thigh gap mid-thigh / crotch-3 cm | 6.2 / 3.2 | 0-2 ESTIMATE (BMI 27, feet together) | OUT (stance wide in rest pose) |
| Knee joint height | 41.7 | 41-45 ESTIMATE | ok |
| Knee girth | 36.5 | 35-39 ESTIMATE | ok |
| Calf max | 34.1 (h 31.2) | 32-35 ESTIMATE | ok |
| Ankle min | 21.8 | 21-24 ESTIMATE | ok |
| Foot length | 23.0 | 22.5-23.5 ESTIMATE | ok |
| Upper arm, acromion to elbow joint centre | 27.0 (joint-joint 24.1) | 34.4-35.6 (31.4-39.1) S1/S2 acromion-olecranon; about 31-33 as joint ESTIMATE | OUT (short, about -5) |
| Forearm, elbow-wrist joint centres | 21.8 | 21.5-23.5 ESTIMATE | ok |
| Total arm, acromion to tip | 65.0 | 71.9 at 154 (DERIVED) | OUT (-7, from the upper arm) |
| Mid upper arm girth | 26.7 | 28.5 (21.5-35.8) S2 | ok (low side) |
| Forearm max girth | 21.8 | 22-25 ESTIMATE | EDGE low |
| Wrist min girth | 15.6 | 15-16.5 ESTIMATE | ok |
| Hand length, wrist joint to tip | 16.2 | 16.5-17.5 ESTIMATE | OUT (-0.3, small) |
| Hand breadth at MCP | 7.7 | 7.2-7.9 ESTIMATE | ok |
| Middle finger, MCP joint to tip | 8.9 | 7.0-7.8 from crease ESTIMATE (joint is about 1.5 cm proximal of crease) | ok |
| Fingertip height | n/m | 55-60 | n/m: A-pose (76.3 in A-pose) |
| Upper-back surface kyphosis (rest) | 24 deg | 40-55 ESTIMATE | OUT in rest; posed value from other helper |
| CVA (rest, approx tragus) | 51 deg | 36-46 | OUT in rest; posed value from other helper |

## Garment clearance (rest pose, source FBX, girth garment minus body)
- Trousers v13: waist(0.60H) +3.7, abdomen +3.4, hip +2.8, mid thigh +13.9, knee +8.4, calf +11.1. The source trousers are loose on the legs, not tight.
- Cardigan v14: underbust +16.1 and 5.0 cm forward of the body, waist +12.4, abdomen +8.6, forearm +8.6. Bust slice merges with the sleeves (n/m).
- Blouse v14 and cardigan mid upper arm: no closed loop around the axis point (n/m).

## Verdict lines
- Bust height/shape: **body is the cause (part)**. Bust point 4.4 cm above the fold and points only 14.3 cm apart: a high, close, unsagged young breast. Girth 94.3 and height 0.69 H are in band.
- Abdomen and waist: **body is not the cause**. Abdomen level with the bust (-0.3), abdomen 96.4, depth 25.8. Cardigan stands 5 cm off the underbust and hides it.
- Hip and buttock: **body is not the cause**. Hip 101.1 matches the survey mean; W/H 0.82-0.88 is a bit hourglass (part).
- Thigh and calf: **body is not the cause**. Thigh 42.4 (p20), calf 34.1, knee 36.5 in band; source trousers have +14/+11 ease. A "leggings" look comes after import (skin/sim), not from these sources. Rest stance has a 6 cm thigh gap.
- Upper arm and shoulder: **body is not the cause of thickness**. Mid upper arm 26.7 (low side), shoulder top 32.5 (narrow), slope 16.9. Thickness comes from garment or the bake scale. Upper arm is short (27 vs about 32).
- Hands: **body is not the cause**. Length 16.2 (small), breadth 7.7 (in band).
- Leg length: **body is not the cause**. Crotch/stature 0.45, vertex-crotch 0.55.
- Head/neck (extra): head 25.6 tall, chin at 129.3, neck girth 31.1: big head, short thin neck. Check this against the face/head target.
