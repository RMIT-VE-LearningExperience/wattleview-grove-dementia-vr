# N2 state (body-constraint scan on R3N) - live note, updated as work goes

Order: star chat ORDER N2 (2026-11-23). Duplicate `/Game/MetaHumans/Src/MariaElder_R3F` -> `/Game/_Local/MariaElder_R3N`, change BODY CONSTRAINTS on R3N only, scan, save R3N only (save_asset(path, only_if_is_dirty=False)), stop. No assembly, no mesh build, no cloud, no auto-rig.

## Tools
- Editor Python via MCP `util.execute_python`. Constraints: `ss=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)`; `ss.get_body_constraints(ch)` / `ss.set_body_constraints(ch, list)` / `ss.commit_body_state(ch)` (see `_local/characters/scripts/make_identity.py` apply_body; array elements are copies, write back).
- Read verts: `unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(mesh, DynamicMesh, ...)` + `GeometryScript_MeshQueries.get_all_vertex_positions` (see `scripts/vfit.py`, scratch `v3/j/skw.py`). Ref bones: `GeometryScript_BoneWeights.get_all_bones_info(dm)` world_transform (scratch `v3/j/bt.py`).
- Scratch (session temp): `C:/Users/homie/AppData/Local/Temp/claude/f769517d8cedc871/0f313f20-348f-41b5-bf74-f2db77003da4/scratchpad/k/` (N1 + N2 scripts: n1.py base model, n2*.py). Old solver scratch `.../67f20437-.../scratchpad/v3/{h,j}` (nm.py, meas.py, shot.py, p_set2.py). Copies: `_local/characters/scripts/v3_scratch/k/`.

## Cameras
- `v3/h/shot.py` with G_TAG, G_VIEWS = (name, yaw offset, z, ortho width, cx, cy). nape (90,135,44,0,0), side (90,128,80,0,0) were the T2 ref shots. Capture follows the R3 actor; set sequence+frame in one call, shoot in the next.

## Bump measure (same as N1)
- Mid-sagittal back curve CUR = back-most ref vertex per 0.5 cm z bin (|x|<1, y<-1, z -14..+12 over neck_01), vertex indices fixed (same topology).
- Profile in (forward, up), lateral axis = upperarm_l - upperarm_r. Lip window CUR idx 12..32 (lip at idx 22, z +4.2 over neck_01).
- bump = max distance behind the chord idx12-idx32; rmin = smallest 3-point radius (2-sample spacing). R3F ref: bump 1.30, rmin 1.97.

## Progress
- [x] read method found: set_body_constraints + commit_body_state (one call), then read the R3N actor transient meshes FaceMesh_2 (33845 v) / BodyMesh_3 (30455 v) in the next call. No assembly.
- [x] baseline R3N = R3F values -> bump 1.30 / rmin 1.95 (repeat 1.48 / 1.67). Matches the ref.
- [x] scan: 29 cases (N2_scan.txt, N2_scan_profiles.png). The nape curve is FACE verts; Neck Base moves it most. Solver repeat noise: bump about +-0.25, so key cases ran 2-3 times.
- [x] pictures: N2_baseline_*, N2_A_nb38_*, N2_B_nb38_nl65_*, N2_D_nb38_nl8_nk31_* (side, nape, front, back).
- [x] best case set + R3N saved (22:28, save_asset only_if_is_dirty=False -> True).

## Result (22:30)
- BEST = D: Neck Base 38 + Neck Length 8 + Neck 31 (all active), rest = R3F base. 3 runs: bump/rmin 0.25/4.22, 0.33/4.51, 0.34/5.10 (all pass <=0.5 / >=4).
- D final run: MH Neck 31.0, my mid-neck slice 36.74 (base 36.93; the slice includes trapezius skin, so the 32-34 girth target is not met by this measure in any case), acromion 81.27 %, stature 154.85, shoulder width 33.23, shoulders level 0.00, chin-pit 7.23 (base 6.86), pit of throat 0.6 cm lower.
- C7: surface detector fails on a smooth nape (79.96). Skeleton neck_01 = 82.2 % in all cases (constraints do not move the skeleton), so C7 84-86 is not met.
- Second best = B: Neck Base 38 + Neck Length 6.5 (0.28/4.24, 0.06/4.16, 0.46/4.40).
- Look: D nape is one smooth slope occiput -> upper back, lip gone; no trapezius shelf in the back view. Neck a little narrower in front. A thin side-neck line shows in base and D alike (not from the change).

## Later R3N build (facts)
- The R3N skeleton is unchanged (all ref bones equal), so RT_AS_RelaxedIdle_R3_v3i and the v3i keys apply without retarget or re-bake (check by readback).
- Needed: place R3N (studio.place, local editor preview), refit the garments to the 0.25 cm body change (local), and assembly only if a cooked/packaged mesh is needed.
- Cloud / sign-in: the MetaHuman auto-rig (face rig for blinks) needs the Epic sign-in (HANDOFF_characters4.md). Assembly and texture source for R3N were not tested here.
