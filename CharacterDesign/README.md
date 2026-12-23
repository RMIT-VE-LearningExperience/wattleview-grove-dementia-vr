# Wattleview Grove character design

This folder holds the character work for Wattleview Grove, a VR story about dementia: the people, their clothes, their movement, the garden, and the scripts that made them. It is a small Unreal project of its own, so the asset paths (`/Game/...`) keep working. Nothing outside this folder was changed on this branch.

## Which version to use

| Person | Approved character | Approved clothes | Film character | Film clothes |
| --- | --- | --- | --- | --- |
| Maria, 82 | `Maria82_A8` | `S82zc` | `Maria82_R2` | `S82zw` (the clip uses `S82zu`) |
| David | `David_F3` | `SDs` | `David_R2` | `SDsi` |
| Enzo | `Enzo_F6` | `SEs` | `Enzo_Q` (photograph only) | `SErf` |
| Gardener | `Gardener_F1` | `SGd` | `Gardener_R1` | `SGn` |

The approved pairs are the signed-off looks. The film versions are later copies, adjusted so the clothes and skin hold up in motion. The film clips are accepted for now, not finally approved.

On 24 December the standing poses were corrected. David no longer leans back. Maria's back now curves from the waist up to the neck, and her head stays level; her trousers were taken in at the waist so they stay under the cardigan (`S82zw`). Enzo wears a closer, tucked-in shirt with a lower, open collar (`SErf`), and his neck is longer. The poses are in `Content/Stage1/Pose`, and `posture.sh` makes them:

| Person | Pose | Values for `posture.sh` |
| --- | --- | --- |
| Maria | `AS_Maria82_R2_Posture` | `hip=-8,s1=-6,s2=-2,s3=15,s4=20,s5=13,n1=1,hz=-1,cl=10,cf=12` |
| Enzo | `AS_Enzo_Q_Posture` | `hy=-2.5,s1=2,s2=2,s3=1,nk=1.35,cl=4` |

Enzo's longer neck (`nk`) is part of the pose, not of the body. If he ever has to move, set it in the body or in the take. These corrections were approved for now on 24 December 2026, with one open remark: Maria's neck still goes a little too far forward. The new clothes have only been checked in the standing pose, and the three film clips were rendered before the corrections.

The framed 1984 photograph uses `Maria40_P` with `S40dr` and `Enzo_Q` with `SErc`. Maria at 40 only ever appears as that photograph. Older versions and clothes sets are not included, although a few earlier hair versions are, because the character files still point to them.

## Opening it

1. Install Git LFS, then clone the repository and run `git lfs pull`.
2. Open `CharacterDesign/WattleviewStage1.uproject` in Unreal Engine 5.7.4 with the MetaHuman plugins installed.
3. The people are MetaHuman Character assets in `Content/MetaHumans/Src`. Open one to see it, or assemble it to get a Blueprint.

There is no saved level. The scenes were built by script (`motion/scene_maria.py`, `scene_david.py`, `scene_garden.py`, `photo.py`). Those scripts expect a running editor, and some read intermediate files that are not kept here, so treat them as a record of the method rather than a one-click build. Private folder paths were replaced with `/path/to/...`; set those to your own folders first.

## Folder map

| Folder | Contents |
| --- | --- |
| `Content/MetaHumans/Src` | The characters |
| `Content/Stage1` | Clothes, hair, skin, animation, garden and props |
| `Content/Python/claude` | Editor scripts for the studio, faces and captures |
| `Blender` | Source files for the clothes sets (Blender 5.3) |
| `garments`, `motion`, `garden`, `facefit` | Scripts for clothes, movement, plants and face matching |
| `looks` | Skin, hair and eye settings for each character |
| `tools` | Small helper scripts for checks and film shots |
| `Renders` | Comparisons, before and after pictures, final renders and three clips |

The final animations are in `Content/Stage1/Motion`: `AS_Maria1`, `AS_David6`, `AS_Garden2`, and `AS_PhotoM` and `AS_PhotoE` for the photograph. Each has a body and a face part.

## Install separately

- **Modular 3D hospital environment** (Fab) and the **HospitalPack** furniture. The room scenes use them. Five wall, door and floor materials that depend on the Fab pack (`MF_Wall`, `MF_Frame`, `MF_Floor`, `MF_Wood`, `MF_Door`) are left out; `motion/film.py` makes them again once the pack is installed.
- **MetaHuman common files.** Unreal adds `Content/MetaHumans/Common` when you assemble a character.
- **PICO OpenXR plugin**, only for the headset.
- **UnrealMCPython plugin**, only for the shell scripts that talk to a running editor.

## Credits and licences

- Maria's movement is based on The 100STYLE Dataset - Ian Mason, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It was retargeted and edited.
- David's and the gardener's body movement is based on the Microsoft Rocketbox library, [MIT licence](Licences/Microsoft-Rocketbox-MIT.txt). It was retargeted and edited.
- Idle and facial movement started from Epic's MetaHuman animations.
- The characters were made with Epic's MetaHuman tools and remain subject to Epic's licence terms.
- Clothes, fabrics, hair, plants, notes and wall props were made for this project.

The original motion recordings are not included. Some test scripts mention the BEAT dataset, but none of the animations here use it.

## Known limits

- Not tested on the headset. Performance and shimmer are still unknown.
- No voices and no lip sync.
- The hair and clothes are built for film quality and will need lighter versions for VR.
