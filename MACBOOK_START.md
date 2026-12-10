# MacBook start — read this first
See also `CHARACTER_DESIGN.md` for a summary of the work on this branch.

This branch (`character-design`) is the Windows PC project **plus** the character work that was
never committed to `main`. A Claude session on the MacBook should read this file, then `BRIEF.md`,
then the latest handoff, before it does anything.

## 1. What is on this branch (and not on `main`)

| Path | What |
|---|---|
| `BRIEF.md` | The goal, the decisions and the user's feedback verbatim with dates. **Read first.** |
| `_local/characters/drafts/animtest/HANDOFF_characters8.md` | Latest star-chat handoff (state, rules, next steps). |
| `_local/handoff/` | Older handoffs. |
| `_local/characters/drafts/**/*.md` | Per-round notes (E-series recipes, QC verdicts). |
| `_local/characters/scripts/` | Blender + UE Python scripts (code and small data only). |
| `_local/characters/export/` | Body/face FBX and every garment FBX round (v15–v21, v19b, v20b). |
| `_local/characters/garments/` | Garment notes, `Body/`, and two reference `.blend` files. |
| `_local/characters/clips/Maria_clip_v6_grade.mp4` | Latest clip sent to the team (+ QC sheet in `clips/qc/`). |
| `_local/reference/` | Project sources: Story V2 script (pdf + txt), SC&H centre brief, **Miro board exports** (`miro/`), Neda's 2D designs (`neda/`), script comments, UE 5.8 notes. |
| `_local/characters/targets/`, `drafts/targets_round1/` | Look targets per character. |
| `_local/characters/drafts/<Character>/` | Maria, Maria40, David, Enzo, Gardener, Men: design rounds and renders. |
| `_local/characters/drafts/{styleframes,presets,proportions,textures,bruise,garments}/` | Style frames, MetaHuman presets, proportion studies, skin/garment textures. |
| `_local/characters/drafts/{animtest,test}/` | Notes and proof/compare sheets only (frame folders stayed on the PC). |
| `_context/claude-memory/` | The Claude memory files from the PC (working rules learned from the user). |
| `_context/USER_GLOBAL_RULES.md` | The user's global Claude rules (reply style, star chat, handoff). Copy to `~/.claude/CLAUDE.md` on the Mac if it has none. |
| `Content/_Local/` | Imported garment, animation-test and studio assets (UE 5.7). |
| `Content/MetaHumans/Src/` | MetaHuman source assets. |
| `Content/Characters.umap`, `Content/Maria.umap`, `Content/Maria_clothingtest.umap` | The user's own maps (as last saved on the PC). |
| `Config/DefaultEngine.ini` | Adds `r.GPUSkin.Support16BitBoneIndex`, `r.GPUSkin.UnlimitedBoneInfluences`, `SkeletalMesh.UseExperimentalChunking=1` (needed by the garments). |

Left on the PC (too big for GitHub): render frame folders, old clips, the `.blend` work files of
every round, `.npy`/large solver data, caches. Ask the user if one of them is needed.

## 2. Install on the Mac

1. Epic Games Launcher → **Unreal Engine 5.7.4**. For the headset build, also tick **Android** in
   the engine Options (see `CLAUDE.md`). Install the **PICO OpenXR** plugin from Fab.
2. `brew install git git-lfs gh` then `git lfs install`.
3. Blender **4.5 LTS** for macOS (the PC used 4.5.16). Scripts run it headless
   (`blender -b -P script.py`).
4. `ffmpeg` (`brew install ffmpeg`) for clip muxing and QC.

## 3. Clone

```bash
gh auth login            # an account that can read the RMIT-VE-LearningExperience repo
git clone --branch character-design https://github.com/RMIT-VE-LearningExperience/wattleview-grove-dementia-vr.git WattleviewGrove
cd WattleviewGrove
git lfs pull
```

Open `WattleviewGrove.uproject` with UE 5.7.4. The first open compiles shaders (long).

## 4. Path differences

Scripts and notes use Windows paths such as `C:/Users/homie/Documents/Unreal Projects/WattleviewGrove`
and `C:\Users\homie\Tools\Blender\...\blender.exe`. On the Mac, replace them with the clone path and
the Mac Blender path (`/Applications/Blender.app/Contents/MacOS/Blender`). Do not edit the old
round scripts in place — copy them to a new round folder.

## 5. Rules that carried over (from BRIEF.md / the handoff)

- Judge characters against the **script target**. Realism at viewing distance is the bar.
  "A fault that you can see is a FAIL, whatever the numbers say."
- Never overwrite the garment rounds v13–v21 (and v19b, v20b). Make a new round number.
- Do not change `Content/MetaHumans/Maria`, `Content/Characters`, `MariaElder_G`, `MariaElder_R3F`.
- The three `.umap` files above are the user's: no overwrite, rename or delete without asking.
- No credit spend, purchase or download without the user's OK. Marvelous Designer is **not** approved.
- Open question for the user: start the Blender cloth test on the cardigan now, or wait for the
  team feedback on clip v6? When the team feedback comes, append it verbatim to `BRIEF.md` first.

## 6. Where the work stands (2026-12-10)

Clip v6 (pose v3n, cardigan v17, trousers v16, blouse v20, footwear v14) was delivered.
Star verdict: **PART** — the collar is better than v5; the other v5 faults remain. The fault list
is in `BRIEF.md` under "Characters 8: star verdict on clip v6".
