# Branch `character-design` — what this branch is

**Author:** Homie (character workstream), with Claude Code.
**Base:** `main` at `5253bf8` (UE 5.7.4, PICO OpenXR 1.6.1). One commit on top, plus this summary.
**Purpose:** hand over the Maria Russo (82) character work done on UE 5.7.4 between 2026-11-23 and
2026-11-24, and give a second machine (MacBook) everything needed to continue it.

**This branch is not ready to merge into `main`.** It is a work-in-progress and context branch.
Merge only the parts the team approves (see "Merge guidance" below).

---

## 1. Why this work is on UE 5.7.4

The team plan (`origin/ue58:Docs/Production/Character_Workstream_Onboarding_Plan.md`) put the
characters in UE 5.8. Decision 2026-11-23: *"The final build will be done in 5.7"*. A `.uasset`
saved in 5.8 does not open in 5.7, so all character work was made again on 5.7.4 on `main`.
From `ue58` only version-free material was used: concept images, `character_reference_v1.json`,
FBX files, scripts and documents.

## 2. What was done

**Character drafts (all five cast members, first pass).** MetaHuman Character drafts on 5.7.4
from the team identity spec: Maria at ~40 (master identity), elderly Maria, Enzo, David,
Gardener. Grey background, neutral light. Key findings:
- The MetaHuman landmark controls have a weak effect; a true **vertex-level face fit**
  (`_local/characters/scripts/vfit.py`) works.
- A body change makes the head too large; the fix is alignment `NONE`.

**Elderly Maria — the main deliverable.** Face rounds R1–R3 (`MariaElder_R3F`), then a body-shape
scan asset `MariaElder_R3N` (`Content/_Local/MariaElder_R3N*.uasset`) that removed the nape lip.
Neck seam crack and skin-tone step found and fixed (N1–N5). Hair, eyes, eyebrows, blink, eye
light and fill light tuned (H1–H8).

**Garments (Blender → FBX → UE).** Script outfit: cream blouse, dusty-rose cardigan, dark
straight trousers, slippers. Built in Blender 4.5 (headless, scripted), skinned to the MetaHuman
body, imported to UE 5.7. Rounds v8 → v21. Root cause of the early garment failures: **bone
scale 100** on import. Current best set: **cardigan v17, trousers v16, blouse v20, footwear v14**.

**Posture / animation test.** Stooped elderly pose rounds up to **v3n**, short clips rendered in
UE (no Movie Render Queue — scripted capture) for review.

**Clip v6** (`_local/characters/clips/Maria_clip_v6_grade.mp4`, 13 s) = pose v3n + the current
garment set. This is the clip taken to the team for feedback.

## 3. Honest status (reviewer's verdict on clip v6: PART)

Better than v5 at the collar. **Not photoreal yet.** Known faults:
- small ragged pink slit below the collar closure; ragged inner collar edge (her right)
- crease below the bust (cardigan v21 failed, v17 kept); bust high and round
- upper back straighter than the target; hem ring
- hands large and smooth; slippers flat
- small mark on the trousers at her right hip; trouser bands
- hair cards visible at the crown
- skin patch with a hard edge on her left cheek
- no back view yet

Open decision: start a **Blender cloth simulation** test on the cardigan, or wait for team
feedback. Marvelous Designer was discussed but **not** bought or approved.

## 4. What is in this branch (vs `main`)

| Area | Path | Notes |
|---|---|---|
| Start guide | `MACBOOK_START.md` | Install + clone steps for a second machine. |
| Decision log | `BRIEF.md` | Full log: goal, decisions, every review verdict, user feedback verbatim with dates. |
| Handoffs | `_local/handoff/`, `_local/characters/drafts/animtest/HANDOFF_characters8.md` | Session handoffs; the latter is the newest. |
| Project sources | `_local/reference/` | Story V2 (pdf/txt), SC&H centre brief, Miro board exports, Neda's 2D designs, script comments, `ue58` identity specs. |
| Fact sheets | `_local/characters/Character_Fact_Sheets.md` | One sheet per character, each fact sourced; conflicts and gaps listed. |
| Drafts & targets | `_local/characters/drafts/`, `_local/characters/targets/` | Per-character rounds, style frames, presets, textures, proof sheets. |
| Scripts | `_local/characters/scripts/` | Blender + UE editor Python (code and small data only). |
| Garment FBX | `_local/characters/export/` | Body/face FBX and garment rounds v15–v21. |
| UE assets | `Content/_Local/` | Garments, R3N body, studio, anim-test and clip assets. |
| MetaHuman source | `Content/MetaHumans/Src/` | MetaHuman Character source assets. |
| Maps | `Content/Characters.umap`, `Content/Maria.umap`, `Content/Maria_clothingtest.umap` | Character work maps. |
| Engine config | `Config/DefaultEngine.ini` | See merge guidance. |
| Claude context | `_context/` | Claude memory files and the author's working rules. |

Left out (too large, on the author's PC): render frame folders, old clips, per-round `.blend`
work files, large solver data, caches.

## 5. Merge guidance for `main`

- **Do not merge `_local/`, `_context/`, `BRIEF.md`, `MACBOOK_START.md`** — working material.
- `Config/DefaultEngine.ini` has two kinds of change:
  - Added for the skinned garments: `r.GPUSkin.Support16BitBoneIndex=True`,
    `r.GPUSkin.UnlimitedBoneInfluences=True`, `SkeletalMesh.UseExperimentalChunking=1`.
    **Check PICO performance before merging.**
  - Changed by the PICO plugin during a cook: `xr.MobileLDRDynamicResolution=False` →
    `xr.MobilePrimaryScalingMode=False`. Probably a newer Fab plugin revision — confirm the
    team's plugin version.
- `Content/_Local/` and the three maps can be cherry-picked once the character is approved.
- `.uproject` is **unchanged** on this branch (MetaHumanCharacter plugin enable stayed local).
