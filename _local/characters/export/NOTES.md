# Exports (2026-11-23)

## MariaElder_body.fbx
- Source: MariaElder_T2 (the body is the same in T1-T3). Body constraints: Height 154, Chest 92, Waist 82, Hip 98.
  These come from the target body values (Height 154, Fat about 0.45, Muscularity -1.5).
- Content: the MetaHuman body skeletal mesh (LOD0 only), A-pose reference pose, with the full MetaHuman skeleton
  (118+ bones, MetaHuman names: pelvis, spine_01..05, clavicle_*, upperarm_*, lowerarm_*, hand_*, middle_03_*,
  thigh_*, foot_*, neck_01, head, plus the helper and corrective bones).
- No garment: the default outfit is a separate component and is not in the file. No head mesh: the MetaHuman body
  mesh stops at the neck (the head bone is there).
- Units: cm (UE export). gcommon.py corrects the 0.01 scale on import.
- Morph targets and collision not exported.
- Method: editor Python, `AssetExportTask` on the transient body mesh of the placed actor (the asset is not changed).
