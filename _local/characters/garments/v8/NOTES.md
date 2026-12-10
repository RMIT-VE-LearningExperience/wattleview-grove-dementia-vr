# Maria garments v8 — state 2026-11-23

Status: NOT passed. No FBX exported (star verdict 21:11: do not export this state).

## Pipeline (cardigan)
region -> shape_shell with envelope (az_smooth 4) -> front_bridge x2 -> relax (40 it, front under bust)
-> clamp_clearance -> front_bridge (round_w 1.5 cm) -> radial_bridge (front quarter only, |x|<18 cm,
az_max 60) -> relax -> radial_bridge -> clamp_clearance -> push_over trousers -> clean snap cuts
(hem, cuffs, V + neck field, slit; SNAP 0.35) -> button band -> add_rim(0.008, 0.003) -> buttons ->
make_object -> edge_bands -> push_object_over -> snap_borders -> skin.

- Drape: cloth sim was tried twice and dropped (DRAPE = False); geometric fallback is used.
- push_object_over: now pushes along the horizontal radial normal, capped at 2 cm (the old rim
  normals pointed down and pulled hem spikes to 72.7 cm).
- snap_borders: hem clamp, no trunk vert below hem_z (0 verts below hem now).
- radial_bridge with az_max 105 over the whole trunk pulled the side seams out into flaps round
  the hands (hand inside 11, -3.9 cm). Limited to the front quarter: hand inside 0.
- The straight sleeve envelope tore the sleeves at the elbow; removed.
- Neck: body FBX has no neck; synthetic F.neck (ring_c, rx, ry). Neck opening of cardigan and
  collar is a parameter; collar skin gap 0.72..3.16 cm (target 0.8..1.0 cm not met everywhere).
- Metrics added: collar_leaves_on_cardigan; collar excluded from cardigan_vs_blouse.

## Numbers (numbers.json, last run)
- Rest: cardigan / trousers / blouse inside body 0; hand 0; legs 0. cardigan pokes into blouse 43 (min -0.83 cm).
- armsdown: cardigan inside 890 (arm 639), trousers 172 (nearest skin = arm, arm-torso contact).
- rforearm90: cardigan 890 (arm 634), trousers 130.
- narrow: cardigan 953 (arm 708), trousers 122.
- Trousers hem 2.0 cm above floor (1.7 in narrow); legs do not cross.

## Open faults (seen at full size on contact_sheet.png)
1. Bust still prints through the cardigan (apex points visible in neck close-ups); faint under-bust crease.
2. Rib bands (hem 4 / cuff 5 / front 2.5 cm) do not read in the render.
3. Collar leaves small, partly under the cardigan neckline (60/158 verts under, min -4 cm).
4. Cuffs ruffled; small fold at top of the slit; small spikes at armpits.
5. Posed inside-body counts not 0 (arm-torso contact from the skin weights, not fixed).
6. Neck targets (new thicker neck) not applied: final numbers not received.
