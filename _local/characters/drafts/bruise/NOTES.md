# Bruise test: notes (2026-11-23)

Result: works. A painted bruise in the body detail map shows on the rendered skin of `MariaElder_G`.
Test only: left forearm. The arm is not decided.

## Files
- `Bruise_strengths.jpg`: before, faint, medium, strong (outer close view, about 0.6 m).
- `Bruise_distance.jpg`: medium at 0.6 m, medium at 1.5 m, before at 1.5 m, medium full body (front, A-pose).
- Single views: `bruise_<before|faint|medium|strong>_<front|outer|side|back>.png`, `bruise_medium_1m5.png`,
  `bruise_before_1m5.png`, `bruise_medium_front_bust.png`, `bruise_medium_front_body.png`.
- Work images (diagnostic marks, earlier rounds): `work\`.
- Maps (2048 PNG): `_local\characters\drafts\test\T_BodyBC_Bruise_<Faint|Medium|Strong>.png`, `T_BodyBC_Diag.png`.
- Engine textures (saved): `/Game/_Local/Probe/T_BodyBC_Bruise_Faint|Medium|Strong`, `T_BodyBC_Diag`.

## Method that works
1. Export the body detail map `/MetaHumanCharacter/Optional/BodyTextures/T_Skin_V1_Body_BC_VT` (done: `drafts\test\body_bc.png`).
2. Paint with `_local\characters\scripts\bruise.py` (system Python). The paint is a multiply of each channel
   (the material multiplies the grey map with the skin tone, so an absolute colour is wrong).
3. Import with `bruise_probe.import_map(png, name)`. It now runs the import in a one-shot Slate post-tick
   callback with the legacy `unreal.TextureFactory`. Check `bruise_probe.STATUS[name]` in the NEXT MCP call.
   A direct `AssetImportTask` inside the MCP call crashed the editor (Interchange, TaskGraph RecursionGuard).
4. Set it on the body MID: `bruise_probe.apply("Probe_MariaG", unreal.load_asset(path))`. `apply(label, None)` sets the original back.

Texture settings (copied from the original by `_settings`): sRGB False, compression `TC_DEFAULT`, virtual texture
streaming True, mip gen `FROM_TEXTURE_GROUP`, LOD group `TEXTUREGROUP_CHARACTER`, address wrap / wrap.
The virtual texture copy showed at once; no black or grey result.

## Placement
- Diagnostic marks (`work\diag_strip.jpg`): the outer / back side of the left forearm is u 0.735 to 0.75 (image u,
  UDIM 1002 minus 1). u 0.69 to 0.72 faces the front in the A-pose. The magenta marks show v 0.284 (elbow side)
  and v 0.350 (wrist side).
- Centre used: u 0.737, v 0.332 (a little toward the wrist from the middle), axis (-0.46, 0.89) along the arm.
- Scale: about 16 px = 1 cm. `length` 58 gives a visible mark of about 3 to 4 cm with the halo.

## Arguments
`python bruise.py body_bc.png <out.png> 0.737 0.332 <strength> 58` (axis default -0.46 0.89, seed default 7)
- Faint: strength 0.55
- Medium: strength 0.9 (the target)
- Strong: strength 1.35
Colour constants in `bruise.py`: purple core (-0.50, -0.48, -0.16), brown outer core (-0.32, -0.38, -0.44),
yellow-green halo (-0.10, -0.03, -0.32), as relative R, G, B change. Change `seed` for a different shape.

## Right arm (mirror)
- Body UVs are mirrored left to right about u 0.5 (left forearm u 0.70 to 0.73, right 0.27 to 0.30, tile u).
  Use u' = 1 - u and axis_u' = -axis_u: `bruise.py ... 0.263 0.332 0.9 58 0.46 0.89`.
- Not tested. Do a diagnostic map first (as `T_BodyBC_Diag.png`), because the outer side of the right arm may
  not be the exact mirror.

## My read
- Medium: a soft purple-brown mark with a broken edge and a faint yellow-green edge. At 0.6 m it reads as an old
  bruise. At 1.5 m it is only just visible. I think it fits "there, but not too obvious".
- The core shape at this seed has a small crescent ("C") form. Another `seed` can give a rounder, more natural blot.
- The skin tone of this body is orange in these renders, so a cool purple reads a little magenta.
- Strong shows the yellow-green edge best. Faint is almost not visible at 0.6 m.

## Not tested
- The arm in a rest pose (on a bed or a lap). All views are A-pose; at A-pose the outer forearm faces sideways,
  so the front body view does not show the bruise.
- The right arm, other seeds, other light set-ups, the headset.
- The `Use Dirt` / `Use Blood` child-material method (not needed).

## Carry-over to the final character and to PICO (partly a guess)
- The preview uses a transient MID with the virtual-texture body map. The assembled MetaHuman (assembly for UE
  or the optimized assembly) bakes the body textures into its own body base colour. GUESS: the assembled body
  base colour is then a full skin colour, not the grey detail map. Then the multiply in `bruise.py` still works
  (it is relative), but the strength values must be checked again, because the material no longer adds the tint.
- Thus the simple path: assemble first, then paint the bruise into the baked body base colour of the assembled
  character (same UV place, same script), and keep a clean copy. GUESS: one paint step, the same as here, on a
  different source map.
- PICO (mobile forward, lower LOD, compressed textures, smaller texture size): a 3 to 4 cm soft mark is about
  30 to 60 px at 2048. At 1024 or 512 it stays visible but softer. The medium may read as faint in the headset;
  test medium and strong on the device before a choice. GUESS: mobile skin shading has less subsurface, so the
  colour may look harder and darker.

## Editor state at the end
- Studio level (unsaved `/Temp`) with `Probe_MariaG` placed; body map set back to the original.
- `MariaElder_G` not saved. Only the four textures in `/Game/_Local/Probe` are saved.
- `bruise_probe.py`: `import_map` now uses the deferred import and copies `lod_group` too.
