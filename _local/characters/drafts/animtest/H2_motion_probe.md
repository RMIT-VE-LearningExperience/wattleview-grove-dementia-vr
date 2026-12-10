# H2 motion probe (2026-11-23)

Method: R3N Body bone world positions (`get_socket_location`) and head world rotation, R3N driven by AnimDriver (leader pose) through LS_V3Proof.
Each sample = `v3.use_seq(anim)` + `animtest.set_frame(f)` in one MCP call, read in the next call (script `_local/characters/scripts/v3_scratch/h2/probe.py`, report `probe_report.py`).
Note: `set_frame` alone (without `use_seq` in the same call) does NOT change the pose; my first 3 reads with that method were all equal to frame 0 and were thrown away.
Check: v3k f150 head = (3.32, 0.53, 142.87), the same as the H1 value. No asset changed (LS_V3Proof is re-saved by `use_seq`, as before). No frames shot.
Head rotation is reported as the largest angle between any two samples (quaternion), because the head bone X axis points up (pitch about 85 deg) and the Euler values are near gimbal lock.

## 1. `/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3k`

- 390 frames (391 keys), 13.0 s, 30 fps, skeleton `metahuman_base_skel`, asset Loop flag = False.
- Samples: 0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330, 360, 389.

| bone | range x | range y | range z | max 3D span (cm) |
|---|---|---|---|---|
| head | 2.16 | 1.78 | 0.40 | 2.26 |
| neck_01 | 1.68 | 1.80 | 0.26 | 1.82 |
| spine_05 (top spine) | 1.20 | 1.43 | 0.26 | 1.48 |
| clavicle_l | 1.50 | 1.65 | 0.25 | 1.68 |
| clavicle_r | 1.50 | 1.64 | 0.24 | 1.66 |
| hand_l | 4.02 | 2.71 | 1.65 | 5.10 |
| hand_r | 2.12 | 1.76 | 1.10 | 2.42 |
| pelvis | 0.57 | 0.64 | 0.28 | 0.86 |

- Head rotation: max 21.1 deg. It is one head turn: head yaw stays within about 4 deg for f0-f240, then turns about 19 deg between f240 and f300 and holds to the end. Head pitch range about 4 deg.
- First vs last frame: head 0.51 cm, rotation 19.1 deg. The clip does NOT loop: a loop shows a 19 deg head snap at the wrap.

## 2. `/MetaHumanCharacter/Optional/Animation/TemplateAnimations/Technical_Loops/Idle/mhc_mh001_fmn_b_idle`

- Found with the asset registry. 1359 frames, 45.3 s, 30 fps, skeleton `/MetaHumanCharacter/Female/Medium/NormalWeight/Body/metahuman_base_skel` (the same skeleton as v3k), asset Loop flag = False.
- It plays on AnimDriver/R3N with no retarget. (The face partner `mhc_mh001_fmn_f_idle` uses `Face_Archetype_Skeleton`; not probed.)
- Its posture is not Maria's: head about 6 cm lower and 7 cm further back than v3k (head z 136.8 vs 142.6, x -4.1 vs +3.6). It carries the source body's stance.
- Samples: 0, 100, 200, ... 1300, 1358.

| bone | range x | range y | range z | max 3D span (cm) |
|---|---|---|---|---|
| head | 3.98 | 4.42 | 0.36 | 5.23 |
| neck_01 | 3.87 | 3.29 | 0.31 | 4.27 |
| spine_05 | 3.44 | 2.76 | 0.21 | 3.62 |
| clavicle_l | 3.69 | 3.08 | 0.32 | 4.00 |
| clavicle_r | 3.72 | 3.09 | 0.26 | 4.02 |
| hand_l | 5.50 | 3.90 | 1.07 | 5.68 |
| hand_r | 5.63 | 3.22 | 1.16 | 5.65 |
| pelvis | 2.85 | 2.33 | 0.14 | 3.12 |

- Head rotation: max 62.2 deg between samples (head yaw/pitch about 57/25 deg). Big head looks around.
- First vs last frame: head 0.02 cm, rotation 0.08 deg: it loops cleanly.

## Verdict (thresholds: chest >= 0.3 cm, head >= 1 cm, hands >= 1 cm)

v3k passes all three (chest 1.48 cm, head 2.26 cm, hands 2.4-5.1 cm), but it does not loop (19 deg head snap) and most of the head motion is one turn.
b_idle passes with 2-3x more motion (chest 3.6, head 5.2, hands 5.7 cm, head turns 62 deg) and loops cleanly, but it shifts weight with the pelvis (3.1 cm) and keeps the source body's posture.

End state: pose set back to v3k frame 150; read in the next call: Face head socket (3.320, 0.527, 142.871), LS_V3Proof anim v3k, end 390.
