# L14 footwear v14 - notes

Start: 2026-11-24 03:50. Helper L14. Blender 4.5.16 only. No Unreal contact.
Source scene: `_local/characters/garments/v13/v13_final.blend` (read only, not saved over).

## Outputs

- `footwear_v14.blend` - final build scene.
- `export/MariaElder_Footwear_v14.fbx` - one skinned mesh "Footwear", parented to armature "root".
- `renders/` - EEVEE proofs 1920x1080 (rest, f0, f240, full) and `renders/marker/` (Workbench, body = flat green).
- `contact_sheet.png` - 19 tiles.
- `numbers.json` - all numbers, incl. `green_px` and `reimport_check`.
- Test runs `renders_tN/`, `numbers_tN.json`, `footwear_v14_tN.blend` are kept for history only.

## Build (script `_local/characters/scripts/garments/v14/footwear/build_footwear.py`)

- Slipper upper: hull of the foot, voxel remesh, offset, toe smooth, spread push-out, decimate, collar cut.
  Solidify 0.42 cm with a spike guard. Binding tube on the collar (soft bound edge).
- Sole: 2D hull ring of the foot, bevel profile, about 1.0 cm under the foot, 0.25 cm wider than the upper,
  with a raised outer lip `sole_lip` (cup-sole edge, so it does not read as a flat plate).
  Option `sole_wrap` wraps the outline to the real upper footprint (`sole_wrap_sm` = smooth passes).
- Sock: body skin offset 0.3 cm, rib along V, up to about 14 cm above the ankle bone.
- Left and right: same code on the mirrored foot bones.

Re-run (final):
```
blender.exe -b --factory-startup -P build_footwear.py -- --build 1 --export 1 --render all
python verify_fbx.py      (re-imports the FBX into a clean scene, writes reimport_check)
python contact_sheet.py <renders_dir> <out_png>
```
Any P key is an arg (`--sole_lip 0.55`, `--sole_wrap 1`, ...). `--tag tN` writes test outputs to separate names.

## Materials (Principled BSDF, final colours, sRGB 0-255)

| Slot | Base colour | Roughness | Sheen | Note |
|---|---|---|---|---|
| M_slipper | (94, 78, 74) #5E4E4A mauve-brown | 0.95 | weight 0.25, rough 0.6, tint (0.70,0.62,0.60) | felt look |
| M_sole | (60, 48, 46) #3C302E dark brown | 0.75 | none | |
| M_sock | (222, 214, 198) #DED6C6 oat | 0.90 | weight 0.3 | fine rib along V |

Colour history: (116,88,88) read dusty pink, close to the cardigan pink (t6 and earlier).
(100,80,80) still pink (t9). (94,78,74) with a less pink sheen tint reads mauve-brown (t10, final).

Slot order in the FBX: M_slipper, M_sole, M_sock.

## Numbers (final run)

Final run 04:21, params: sole_lip 0.55, sole_wrap 0, hb -0.45, sole_bot -1.05, sole_out 0.25.

- Tris 13048 (budget 16000). Upper 2496/2476, binding 1152 x2, sole 1008 x2, sock 1878 x2.
- Slot tris: M_slipper 7276, M_sole 2016, M_sock 3756. Verts 6828. All 10025 faces smooth.
- UV: one map `UVMap`. cm per UV unit: M_slipper 72.11, M_sole 49.95, M_sock 33.52.
- Re-import (clean factory scene, `verify_fbx.py`): armature "root" scale 0.01, 341 bones, mesh "Footwear"
  scale 1.0, slots [M_slipper, M_sole, M_sock], 14 vertex groups, 0 groups without a bone,
  0 verts with weight sum < 0.99.
- Vertex groups: foot, ball, ankle_bck, ankle_fwd, calf_twist_01, calf_twist_02, calf_twistCor_02 (l and r).
  Slipper = foot + ball (soft blend at the ball). Sock = weights from the body.
- Lowest sole point, bind pose, armature space: (-20.29, -12.39, -6.58) cm.
- Clearance: sock to skin min 0.28 / p5 0.299 / max 0.30 cm. Upper to skin min 0.121 / p5 0.42 cm.
- Green px (body show-through, Workbench marker): 0 in all 18 views (rest 10, f0 4, f240 4).
- Trouser hem (v13, not changed): 7 (left) and 14 (right) trouser verts are inside the slipper wall,
  max depth 0.20 / 0.21 cm, at the front throat (s 10-13 cm from heel, h 6-7.6 cm). No visible crossing.
- FBX export warning: n-gons, so no tangents in the file. UE computes the tangents on import.

## Faults (worst first)

1. From front and back the toe box and heel counter read square and boxy (a little clog-like). At the
   medial arch the sole shows as a shelf. Tests t7/t8 (`sole_wrap 1`) removed the shelf but gave a wavy
   lip (t7) or a sole narrower than the upper at the toe (t8). Not used.
2. The vamp is plain: no seam, little felt texture. Small noise crinkles at the toe front, near the sole.
3. Small trouser hem crossing at the throat (see numbers). Not visible in the renders.
4. A band of sock shows at the heel between the hem and the collar. It reads as a sock, which is correct.
5. Sole and upper are now close in value; the sole still reads as a darker separate part.

## Process notes

- A Bash call `sleep 100; cat ...` was refused by the tool permission. It was not retried.
- `--build 1 --export 1` without `--render` rewrites numbers.json and drops green_px. The final run uses
  one call with `--build 1 --export 1 --render all`.
- In `renders/`, log_build.txt, log_render.txt and log_export.txt are from an older run (04:13).
  The current logs are log_final.txt and log_verify.txt.
- verify: `blender -b --factory-startup -P verify_fbx.py -- --fbx export/MariaElder_Footwear_v14.fbx --nums numbers.json`
