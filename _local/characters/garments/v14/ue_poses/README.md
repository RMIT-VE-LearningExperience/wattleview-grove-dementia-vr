# Unreal clip poses for Blender (H11 / P14, 2026-11-24)

Real bone poses and clip camera of the Maria clip (`LS_Clip24`, 24 fps, AnimDriver + `RT_AS_RelaxedIdle_R3_v3k`)
at clip frames 0, 48, 96, 156, 192, 216, 240, 264, 288, 296, 304, 311. Dumped in the same Slate tick as a
capture, after the pose wait (copy of `h6/clip_h6.py`: `set_current_time` + `refresh_current_level_sequence`,
3 ticks, 16 warm captures). Driver: `_local/characters/scripts/v3_scratch/h11/pose11.py`.

## Files
- `pose_fNNNN.json`: `frame`, `call`, `components[]`, `camera`.
  - Components, in order: `H4_Cardigan.SkeletalMeshComponent0` (SKM_Maria_Cardigan_v13c),
    `H4_Blouse.SkeletalMeshComponent0` (SKM_Maria_Blouse_v13), `MariaElder_R3N.Body`, `MariaElder_R3N.Face`.
  - Per component: `asset`, `leader`, `world` (loc, quat, scale) + `world_rotator`, and `bones[]` with
    `i`, `name`, `parent` (null for root), `loc` (cm), `quat`, `scale`, all in COMPONENT space.
  - Call: `SkeletalMeshComponent.get_socket_transform(bone, RelativeTransformSpace.RTS_COMPONENT)`.
  - `camera`: `component_world` (loc, quat, scale) + `component_rotator` of the `Studio_Capture` SceneCapture2D,
    actor location/rotator (same values), `fov_angle_deg_horizontal` (19.0), `resolution` [1920, 1080],
    `aim_point`, `eye_point`, `cam_params` (clip_h6 camera table values at that frame).
- `pose_ref.json`: reference (bind) pose of the cardigan mesh v13c. `get_ref_pose_transform(i)` (parent-local,
  also stored as `local`) composed to component space with `MathLibrary.compose_transforms(local, parent_cs)`.
- `shots/f_NNNN.png`: 1920x1080 captures of the same frames (cross-check). `shots/frames_meta.json`.

## Conventions (Unreal)
- Left-handed, Z up, centimetres. World: Maria stands at the origin and faces world +X.
- Component world transform of all four components: loc (0, 0, 6), rotation yaw -90 deg
  (quat 0, 0, -0.7071, 0.7071). So component +Y = world +X (character forward), component +Z = up.
- Quaternion field order: (x, y, z, w). Rotators: roll / pitch / yaw in degrees (UE FRotator).
- UE transform compose: `A * B` = apply A, then B (world = component_space_bone * component_world).
- Camera: UE camera looks down its local +X, local +Z up, local +Y right. Horizontal FOV 19 deg.
  Rotation = `find_look_at_rotation(loc, aim)` (roll 0).
- Leader: AnimDriver `SkeletalMeshComponent0` (hidden actor) is the leader pose component for Body, Face
  (leader mode), cardigan, blouse and trousers. 342 bones on body and garments, 875 on Face.
- The garment bones read back equal to the Body bones: max difference over all 342 bones = 0.000 cm in all
  12 frames. The "z hold" bones show no difference in this read-back.

## Self-check: Body neck_01 and head, component space

| frame | neck_01 quat (x,y,z,w) | head quat (x,y,z,w) | head angle vs f0 (deg) |
|---|---|---|---|
| 0 | 0.0061, -0.7103, 0.2474, 0.6589 | 0.1038, -0.6866, 0.1914, 0.6936 | 0 |
| 48 | -0.0086, -0.7032, 0.2324, 0.6719 | 0.0803, -0.6914, 0.1798, 0.6951 | 3.05 |
| 96 | 0.0011, -0.7106, 0.2452, 0.6594 | 0.1209, -0.6741, 0.1528, 0.7125 | 5.49 |
| 156 | 0.0103, -0.7080, 0.2423, 0.6633 | 0.1383, -0.6747, 0.1560, 0.7080 | 6.05 |
| 192 | 0.0171, -0.7131, 0.2442, 0.6569 | 0.1515, -0.6868, 0.1506, 0.6947 | 7.20 |
| 216 | 0.0109, -0.7098, 0.2384, 0.6627 | 0.1229, -0.6925, 0.1069, 0.7028 | 10.02 |
| 240 | -0.0103, -0.7030, 0.2361, 0.6708 | 0.0038, -0.6912, 0.0443, 0.7213 | 20.66 |
| 264 | -0.0028, -0.7065, 0.2522, 0.6612 | 0.0126, -0.6859, 0.0550, 0.7255 | 19.18 |
| 288 | 0.0045, -0.7102, 0.2392, 0.6621 | 0.0180, -0.6827, 0.0501, 0.7287 | 19.40 |
| 296 | 0.0067, -0.7086, 0.2373, 0.6645 | 0.0204, -0.6826, 0.0478, 0.7290 | 19.48 |
| 304 | 0.0126, -0.7073, 0.2374, 0.6658 | 0.0302, -0.6833, 0.0446, 0.7281 | 19.25 |
| 311 | 0.0134, -0.7056, 0.2373, 0.6676 | 0.0326, -0.6834, 0.0446, 0.7280 | 19.14 |

Head f192 to f240: 21.1 deg. f0 to f311: 19.1 deg. neck_01 f192 to f240: 3.8 deg.

## Match with the rendered clip
- Eye points (camera source) equal `clips/v3_frames/frames_meta.json` (final render) at 11 of 12 frames.
  f296 differs by 0.04 cm in x (final render had the Face in blink mode, `LS_Clip24_Blink`; this dump used Face
  leader mode, as the H10 proof shots did). The f296 camera can differ by that small amount. Body and garment
  poses do not depend on the Face mode.
- Shots against H10 v13c proofs (same method): mean abs pixel diff 0.2 to 0.4 of 255 (hair / noise).
