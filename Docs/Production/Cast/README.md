# Wattleview Grove | Cast and performance

Read the [22 December handoff](HANDOFF-2026-12-22.md) for the latest cast status and unresolved checks.

## Scope

The first release tells one story in two first-person views. Both use the same clock. The film also has an observer camera. Prioritise smooth seated playback on PICO 4 Ultra Enterprise. Increase visual detail only after a device test.

This directory contains production specifications. The CSV files do not contain motion data. The earlier character assets remain in their original folders.

- [CastPresets.csv](CastPresets.csv) names 44 planned actions, poses and bindings. Each row gives a source candidate or method and a visual check.
- [SceneCues.csv](SceneCues.csv) maps all 44 entries and 19 dialogue IDs to seven continuous intervals. Each interval describes the action order. Set exact keys against approved audio.
- Treat the seven intervals as half-open. End the sequence at 05:00. Keep the delivery times of D04, D06, D09 provisional. Confirm who says M10.
- Use the October hairbrush edits. David is a support worker. Maria declines hair care before breakfast. Her calm at the end does not resolve the wrist concern.

## Cast and visual review

| Character | Starting reference | Direction |
| --- | --- | --- |
| Maria at 40 | Maria40_T2 for rig checks only | Match the new A portrait. Keep the eye spacing, brow heights, nose and chin. Use her dark waves and the garden photograph as continuity references. |
| Maria at 82 | MariaElder_R3N and the v3n test | Age the same face. Use the B portrait to guide the eyelids, lower face and neck. Test a shorter silver wave with softer roots and a tapered nape. |
| David | David_T2 | Early thirties. The early board describes him as white. Check the age, expression and shirt against the researcher's references. |
| Enzo | Enzo_T2 | Italian, about 40, dark swept hair in the photograph. Check the face and neck tone. Keep his own facial features. Align David and Enzo at the hands, shoulders and eyes. |
| Gardener | GardenerReference_B | Older worker with a grey beard. The story gives no ethnicity. Test the hat, apron and garden gesture from the chair. |

The story establishes Italian as Maria's first language. It gives no region, religion or migration date. Check the referent of “l’hai trovato” with an Italian Australian speaker. Use the garden story to connect the photograph, the gardener and the request for water. Antonio is her son. The handover mentions him. He needs no performance.

## Motion library

1. Compare the idle and walk sources below to each target skeleton.
2. Author the chair transition early. The old seat script expects LS_MariaAnimTest_Seat, which the handover omits.
3. Match the feet, pelvis and elbow supports to the chair. Repeat the check with clothes.
4. Author the brush block and wince as separate layers. Check the right wrist against the script before the final bake.
5. Bind David and Enzo to the same timed body motion. Compare eye position and hand contact during the swap.
6. Bake motion to animation sequences. Keep the Control Rig tracks outside the mobile playback path.

The idle and walk files are source candidates. Confirm the retarget pose, root motion and stride before reuse. Use separate targets for the different body proportions. Do not use the old idle directly as Maria's complete performance.

| Source | Unreal path |
| --- | --- |
| Maria idle | /Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3n |
| Mannequin idle | /Game/Characters/Mannequins/Anims/Unarmed/MM_Idle |
| Mannequin walk | /Game/Characters/Mannequins/Anims/Unarmed/Walk/MF_Unarmed_Walk_Fwd |
| Earlier retargeter | /Game/Retarget/RTG_MannyToMaria |

## Device test

1. Keep the 5.7.4 PICO-HQ baseline separate. Log the headset firmware, plugin, refresh rate and quality settings.
2. Test 01:35–02:05 from each seat. Include the glass, garden, moving brush and wrist.
3. Test 04:00–05:00 separately. Check the chair, hand contact, gaze and Enzo transition.
4. Use static lightmaps for the fixed room. Test the indirect light on the moving face, body and clothing. Keep the window light direction consistent.
5. Start with UE Optimized Low, LOD 3, hair cards and skinned clothing. Compare LOD 4 before you remove a vital gesture.
6. Load the next assets before the transition. Warm the required shaders. Check a cold launch and two full repeats on a warm headset.
7. Record the CPU and GPU frame times separately. At 90 Hz the budget is 11.11 ms. At 72 Hz it is 13.89 ms. Check the actual mode.
8. Reject visible stalls, repeatable missed frames, audio drift, broken hand contact or a lost teaching cue. Record any heat-related degradation.
9. If the native build loses essential facial detail, compare a fixed-seat stereo clip. Check depth at the hand and brush, seams, compression and the absence of positional parallax.
10. Render the flat film separately. Use the same animations and higher quality hair, skin, cloth and lighting.

## Sources

Use the [team build profile](../../BUILD_PROFILES.md), [story breakdown](../Story_V2_VR_Breakdown.md) and [December recovery notes](../../../CHARACTER_DESIGN.md). Use the 5.8 branch for the reference specifications and dialogue list only. The later team decisions take precedence over the engine version in the story breakdown.

[Museums Victoria, St Albans, 1980s](https://collections.museumsvictoria.com.au/items/1950204) and [Reservoir, about 1994](https://collections.museumsvictoria.com.au/items/2531946) provide local historical context. Keep the family photograph original. [Dementia Australia](https://www.dementia.org.au/living-dementia/staying-healthy/hygiene) describes personal care preferences.

Check [PICO specifications](https://business.picoxr.com/gb/products/pico4-ultra-enterprise/specs), [Epic static lighting](https://dev.epicgames.com/documentation/unreal-engine/static-light-mobility-in-unreal-engine), [MetaHuman platforms](https://dev.epicgames.com/documentation/metahuman/platform-support-and-lod-specifications-for-metahumans) and [Control Rig](https://dev.epicgames.com/documentation/metahuman/animating-metahumans-with-control-rig-in-unreal-engine).
