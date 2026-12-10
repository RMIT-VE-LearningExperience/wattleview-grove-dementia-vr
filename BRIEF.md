# BRIEF: Wattleview Grove (Dementia VR) on this PC

Local working file. Not in git (listed in `.git/info/exclude`). Every chat and worker reads it first.

## Goal (the user's words)

- 2026-11-23: "Follow this git and set things up accordingly. https://github.com/RMIT-VE-LearningExperience/wattleview-grove-dementia-vr.git"
- 2026-11-23: "I am a collaborator on this git via another account, let me know if you need access/credentials"
- 2026-11-23: "Use unreal engine mcp or any other tools needed to get this done right. UE 5.7.4 should be installed already"
- 2026-11-23: "I am going to step away for a bit, continue setting it up fully and do whatever is necessary"
- 2026-11-23: "Our setup/claudemigration should have brought skills and what not"
- 2026-11-23: "No, we need to be able to work independently of the D drive, so lets set something up in My docs or soemthig"
- 2026-11-23: "Remember to set this up locally in a folder on this pc where we can work from. I also need you to maximise all this setup has to offer, also follow the starred chat system as every other chat does"
- 2026-11-23: "delete the unused partial clone at D:\Unreal-Projects\WattleviewGrove. We will strictly be following the git instructions so no UE5.8"
- 2026-11-23: "our main objective with this project is to create metahuman characters. Refer to this as this is the project plan (our focus will be the characters) D:\Dementia VR"

## What the project is

RMIT (SC&H) dementia VR experience "Wattleview Grove". Unreal Engine, Blueprint-only on `main`. Target: PICO 4 Ultra Enterprise (Android arm64, ASTC). Package `com.rmit.wattleviewgrove`. Team repository: `RMIT-VE-LearningExperience/wattleview-grove-dementia-vr` (public). The repository `CLAUDE.md` is the 8-step machine setup guide. `Docs/BUILD_PROFILES.md` is the source of truth for builds. `Docs/Production/Story_V2_VR_Breakdown.md` is the story.

RMIT design standard applies to anything shown to RMIT (see memory `rmit-design-standard`).

## Decisions

- 2026-11-23: Project lives at `C:\Users\homie\Documents\Unreal Projects\WattleviewGrove`. Nothing may depend on the D drive (it stopped responding for about one hour on 2026-11-23).
- 2026-11-23: User approved the full Android toolchain installation with licence acceptance, and the UnrealMCPython v2.2.0 download and installation.
- 2026-11-23: `JAVA_HOME` is Temurin JDK 21 (`C:\Users\homie\AppData\Local\Android\jdk-21`), not the Android Studio JBR. Reason: Android Studio 2026.2.2 ships JBR 25, and the UE Gradle (8.7) needs JDK 21. This is a deviation from the repository guide.
- 2026-11-23: Editor MCP on UE 5.7 is UnrealMCPython (`.mcp.json` in the project root, server `unreal-mcpython`). Epic's own Unreal MCP and the `unreal-metahuman` skill need UE 5.8.
- 2026-11-23: Local Claude files (`BRIEF.md`, `_local/`, `.claude/settings.local.json`) stay out of the team repository through `.git/info/exclude`. Do not commit or push to the team repository unless the user asks. The current `gh` account is `Homie-7`; the user is a collaborator through a different account and must sign in themself if a push is necessary.
- 2026-11-23: The work branch is `main` (UE 5.7.4 + Fab PICO OpenXR plugin 1.6.1). The repository `CLAUDE.md` is followed strictly. No UE 5.8 and no `ue58` worktree. Epic's Unreal MCP and the `unreal-metahuman` skill do not apply.
- 2026-11-23: The user ordered the deletion of the clone at `D:\Unreal-Projects\WattleviewGrove`. It was compared with the C drive clone (no unique files, no local commits, no stash) and deleted.

## State on 2026-11-23

Done and checked:

- Clone of `main` at `5253bf8`, 990 LFS files, `git lfs fsck` OK, working tree clean.
- Android: Android Studio 2026.2.2.10; SDK at `C:\Users\homie\AppData\Local\Android\Sdk` with cmdline-tools 23.0, platform-tools, platforms `android-34` and `android-36`, build-tools `35.0.1` and `36.0.0`, CMake `3.22.1`, NDK `27.2.12479018`. User variables `JAVA_HOME`, `ANDROID_HOME`, `NDKROOT`, `NDK_ROOT` are set. `adb` is on the user PATH.
- UnrealBuildTool result for UE 5.7: `##PlatformValidate: Android VALID`. Run it with `DOTNET_ROOT` set to `C:\Program Files\Epic Games\UE_5.7\Engine\Binaries\ThirdParty\DotNet\8.0.412\win-x64` (no system .NET is installed; `RunUAT.bat` finds the bundled .NET itself).
- UnrealMCPython 2.2.0 in `Plugins\UnrealMCPython` (plugin + `mcp-server`, Python 3.12 through uv). `uv run src/unreal_mcp/main.py --test` lists 21 tool groups.
- Story source documents copied from `D:\Dementia VR` to `_local\reference\`.

Open (needs the user):

- Done 2026-11-23: the user installed PICO OpenXR 1.6.1 (`Engine\Plugins\Marketplace\PICOOpenfe9bc3609ba1V9\PICOOpenXR.uplugin`, checked).
- Package (step 7): this PC has no Visual Studio, so the team script `Scripts\Build\Build-PicoHQ.ps1` cannot run as it is. Use the local wrapper `_local\build\Run-PicoHQ.ps1`. It runs a copy of the team script with `-nocompileeditor -unrealexe=UnrealEditor-Cmd.exe` (the two flags from the repository `CLAUDE.md` step 7). Output goes to `Build\Profiles\PICO-HQ\Development\<timestamp>`, logs to `_local\build\logs`. First run started 2026-11-23 09:25; read the log for the result.
- Headset is connected (see Closed). When the build is complete: install with `Install_WattleviewGrove-arm64.bat PA94Y0MGJ9180034G` from inside the build directory, start the app, read logcat. At 10:08 the cook was at 870 of 915 packages (slow shader compile, no errors).

Closed on 2026-11-23:

- Branch decision: `main`. See Decisions.
- The D drive clone is deleted. The empty folder `D:\Unreal-Projects` stays.
- The user ordered the removal of the `ue58` LFS objects. `git lfs prune` removed 1254 objects (2.5 GB); 959 objects of `main` stay; `git lfs fsck` OK.
- Headset connected: serial `PA94Y0MGJ9180034G`, model `A9210`, SDK 34.

Watch:

- During the cook on 2026-11-23 09:27, the PICO plugin changed one line in the tracked file `Config/DefaultEngine.ini`: `xr.MobileLDRDynamicResolution=False` became `xr.MobilePrimaryScalingMode=False`. Not committed, not reverted. It can mean that the Fab plugin revision is newer than the team's. Ask the team.

Notes:

- `WattleviewGrove.uproject` on `main` enables `OpenXREyeTracker`, but the repository `CLAUDE.md` says it is disabled on purpose. Ask the team before a change.
- cmdline-tools 23.0: `sdkmanager.bat` is a shim over the new Android CLI. From PowerShell, call it through `cmd /c` with each package name in double quotes.
- Shells and the editor must start again to see the new user variables.

## Characters (the main objective, found 2026-11-23)

Sources, newest first:

- `origin/ue58:Docs/Production/Character_Workstream_Onboarding_Plan.md` (Lawrence, 2026-10-30). Copy: `_local\reference\ue58\`. It gives the character work to Homie (the user). Neda owns the character sheets (Miro). Lawrence approves.
- `origin/ue58:Docs/Production/Character_Recreation_Reference.md` (2026-10-28). Copy: `_local\reference\ue58\`.
- `Docs/Production/Story_V2_VR_Breakdown.md` on `main` (2026-10-26).
- Project plan `_local\reference\SC&H Wattleview Grove Social Care & Health Centre.md` (same as `D:\Dementia VR`; 1 September board uses the old names Meena and Raymond).

Cast (Story V2 names):

- Maria Russo, 82, resident, Alzheimer's disease moderate stage, Italian background, injured right arm. Outfit direction: cream blouse, dusty-rose cardigan, dark straight trousers.
- Maria at about 40: the master identity (1980s dark hair). Elderly Maria is aged forward from her.
- Enzo at about 40, Maria's husband: Italian, dark swept-back hair, clean-shaven. Shares David's body rig for the cross-fade.
- David, support worker, early 30s: lighter complexion, neat dark hair, uniform, glasses and badge later. First-person hands.
- Gardener: older, stocky, receding grey hair, full grey beard. Low detail, seen through glass.

Team order of work: Maria 40, elderly Maria, Enzo, David, Gardener. One complete Maria first. Ten gates for each character; the last gates are a PICO test and a performance record. Evidence: grey background, neutral light, all angles.

State:

- `main` (UE 5.7.4): only the old Maria MetaHuman (`Content/MetaHumans/Maria`). Story V2 says it does not match the brief.
- `ue58` (UE 5.8.4): five reference MetaHumans (`/Game/MetaHumans/Src/*Reference`), assembled Optimized/Medium, in white T-shirt and shorts; 221 files in `SourceArt/Characters`; garments in work.
- The team plan puts the character work in UE 5.8, in a second project `WattleviewCharacterLab-ue58` (package `com.rmit.wattleviewcharacterlab`). That project is not in the repository; it is on Lawrence's PC.
- UE 5.8 is installed on this PC (`C:\Program Files\Epic Games\UE_5.8`).

- Version facts (2026-11-23): a `.uasset` saved in UE 5.8 does not open in UE 5.7; a 5.7 asset opens in 5.8. The `ue58` README says "Engine build: UE 5.8.4 on branch `ue58` (the 5.7.4 hospital prototype stays on `main`)" and "Why UE 5.8 (changed 2026-10-26)". But `main` got commits on 2026-10-30 and 2026-11-19. The user said on 2026-11-23 that the team does the main build in 5.7.4. Question for Lawrence: which branch gives the final build?

DECISION CLOSED 2026-11-23 (the user's words): "i was told The final build will be done in 5.7". Thus the characters are made on UE 5.7.4, on `main`. Nothing is saved in UE 5.8. From `ue58`, use only material that has no engine version: concept images, the identity specifications (`character_reference_v1.json`), FBX files, scripts and documents. The `ue58` `.uasset` files do not open in UE 5.7.

Checked 2026-11-23 for the UE 5.7.4 route:

- `_local\reference\ue58\` has: the two team documents, `character_reference_v1.json` (identity specification of the five references: preset blend, skin, body, teeth, grooms, hair colour), `maria_reference_v1.json`, the team's assembly image and the wall photo render.
- UE 5.7 has the `MetaHumanCharacter` plugin (1.0.0, beta) with all ten presets that the specification names (Grace, Vivian, Jelena, Orlando, Mateo, Dominic, Walter, Bruce, Lorenzo, Jorge) and 28 script functions in `MetaHumanCharacterEditorSubsystem`. Thus the five references can be made again on UE 5.7 from the specification. Not tested yet: the editor cannot start while the package build runs.
- The project `.uproject` does not enable `MetaHumanCharacter`. To enable it changes a tracked file; keep the change local until the user asks for a commit.
- Auto-rig and texture download use Epic's MetaHuman cloud. The user must sign in to Epic in the editor.
- The approved concept images (`SourceArt/Characters/References/Concepts/*.png`) are NOT in the repository on any branch. Neda's character sheets (Miro) are also not here. Asked the user for them on 2026-11-23.
- The team's own renders are weak as references: the assembly image shows three figures in white T-shirts with rough hair cards and burnt highlights; the wall photo is a low-detail render.

Fact sheets (2026-11-23): `_local\characters\Character_Fact_Sheets.md` has one sheet for each character (age, ethnicity, background, role, look, clothing, lines, nearest viewer), each fact with its source, plus 8 conflicts between the sources and a list of gaps. Neda's 2D sheets (Higgsfield, for the web experience) give the general look only. Not in hand: the full `Wattleview Story_V2.docx`, the "proper character descriptions" the user spoke of, the approved concept images, Neda's Miro board.

Handoff 2026-11-23 10:36: the setup chat handed the work to the new star chat "★ Wattleview Grove (characters) — talk to me here". The old chat holds the package build task; archive it only after the build has ended. The new chat runs in permission mode `auto` (the app refused `bypassPermissions`).

Next: (1) install the build on the headset when the build is complete; (2) get the answers to the conflicts and gaps in the fact sheets from the user or the team; (3) make the identity draft of Maria at about 40 on UE 5.7.4 from the team specification, on a grey background with neutral light, and show it to the user.

## Feedback from the user (verbatim, with dates)

- 2026-11-23: "i was told The final build will be done in 5.7"
- 2026-11-23 (with the image of Neda's 2D sheets, saved at `_local\reference\neda\Neda_character_sheets_2D_2026-11-23.webp`): "Netta's character she generations came from Hexfield for 2D web experience, so that only informs the general gist of how they look and what it's like. But he has the proper character descriptions, ethnicity, backgrounds, etc. So we will be making a realistic version of this for each character in meta-human. Imperative that we have all of the aspects of that character accurately, such as their background, their ethnicity, their age, lines, clothing, etc." (Reading by Claude: "Netta" is Neda, "Hexfield" is Higgsfield. Who "he" is, is not known; asked the user.)
- 2026-11-23: "make sure you are Following the rules set by this setup, which is starting new chats with handoffs and keeping them starred, etc. archiving the old ones, you can look up the rules, but that's just how the Claude migration pack has set it up. So you will follow all of those rules."

- 2026-11-23 (to the characters chat): "I will find out more information as we go, but let's just start with Maria first. The idea behind the bandage is that the bruise was just not visible enough in the Hicks field illustrations. But if you can make a bruise that is subtle enough that it's there, but not too obvious, then that is what we'll go for. And if that doesn't work, then we will do a bandage instead. I think it is supposed to be the left arm." (Reading by Claude: "Hicks field" is Higgsfield. Decision: bruise first, subtle; bandage is the fallback. Arm: the user thinks LEFT; Story V2 says RIGHT; not final, confirm with the team.)
- 2026-11-23: "This is the entire Miro board exported for you so you can use that D:\Dementia VR look at the pdf" (The PDF is `_local\reference\SC&H Wattleview Grove Social Care & Health Centre.pdf`, same file as on the D drive.)
- 2026-11-23: "No, we need to be able to work independently of the D drive, so lets set something up in My docs or soemthig"
- 2026-11-23: "I also need you to maximise all this setup has to offer, also follow the starred chat system as every other chat does"
- 2026-11-23: "I have also added this script in there now"
- 2026-11-23: "There are additional comments and supporting materials that I don't know if they came through or not, so you can look at them here D:\Dementia VR\Script comments" (Copied to `_local\reference\script_comments\`: 11 comment screenshots and `Mock handover sheet.pdf`. The facts are in `_local\characters\Character_Fact_Sheets.md` with the source marks COMMENTS and HANDOVER.)
- 2026-11-23, about 11:10: "Continue working and preparing things, starting chats as you need to. if you need me to start unreal or something else tell me. I will be going away for about 3 hours so I need you to keep working and making progress while I am away"
- 2026-11-23, about 11:20: "i wont be Here to click on yes and agree on things, so you'll have to take full control and handle it"
- 2026-11-23, about 13:52 (from the mobile): "Checking in from my mobile. How's it going. Also, just remindong you of how the migration pack works, this main starred chat is only supposed to be for planning and conversation while you start side agent chats who will handle the tasks based on their complexity." (Reading by Claude: the star chat did the character work itself until this message; that was not correct. From this message: the star chat plans, talks, decides and looks at results; side chats do the tasks, with model and effort matched to the complexity.)
- 2026-11-23, about 13:55 (from the mobile): "Do not burn fable credits when not necessary" (Reading by Claude: the star chat runs on Fable and must do only the conversation, the plan and the decisions. Side chats run on Sonnet or Opus.)
- 2026-11-23, about 14:05: "I'm not sure what you're making but look at the script and all the details I have given you, and the use neda's character designs to inform how the character will be and then create what we are after that is accurate to background and information" (Reading by Claude: the drafts until now came from the team recipe file `character_reference_v1.json`, not from Neda's designs and the script. The user wants the order: script and details first, Neda's designs for the look, then the build. Step 1 is a target sheet for each character with a comparison against the current draft; step 2 is the new build.)

## Bruise test: state at 13:55 (2026-11-23), handed to a side chat

- A test only. The arm is not decided. The test uses the left forearm of `MariaElder_G` (actor `Probe_MariaG` in the studio level).
- Finding: the body skin of the preview actor is a transient `MaterialInstanceDynamic` (parent `MI_Skin_Body_MHC_VT`, base `M_skin_unified_UI`). Its `Basecolor VT` texture `/MetaHumanCharacter/Optional/BodyTextures/T_Skin_V1_Body_BC_VT` is a neutral grey detail map (2048 x 2048, virtual texture, not sRGB). The material adds the skin tone.
- Body UVs are in UDIM 1002. Left forearm centre line: u 1.70 to 1.73, v 0.28 to 0.35. The right forearm is the mirror (u 1.27 to 1.30).
- The material also has `Use Dirt`, `Use Blood` and `Use Makeup` static switches with mask textures. They are a second method (not tested).
- Tools: `_local\characters\scripts\bruise.py` (system Python, paints the bruise into a copy of the map) and `bruise_probe.py` (editor Python: import, apply, arm views; not run yet). Files: `_local\characters\drafts\test\body_bc.png` (export), `T_BodyBC_Bruise.png` (first paint, not looked at in the engine).

## Package build: cause of the endless cook and the local repair (2026-11-23)

- The first build (09:25) did not end. The cook stopped at 870 of 915 packages and two `ShaderCompileWorker` jobs repeated without end.
- Cause (proven): `Content/Maps/HospitalRoom.umap` uses the engine Datasmith material `/DatasmithContent/Materials/StdTranslucent/M_StdTranslucentFrostedGlass`. Its blur node needs `DecodeSceneColorForMaterialNode`, which the mobile forward renderer does not have, so its mobile base pass shader cannot compile. The engine default `r.DumpShaderDebugInfo=2` (`Engine\Config\ConsoleVariables.ini`) compiles a failed shader again to write debug files. For two jobs the debug path stayed empty, so the engine sent them again without end. Why the path stayed empty is not known ("path too long" is not proven).
- Repair (local, no team file and no engine file changed): `_local\build\Run-PicoHQ.ps1` adds `-AdditionalCookerOptions=-cvarsini=C:\Users\homie\AppData\Local\WattleviewGrove\cook_cvars.ini`; the source file is `_local\build\cook_cvars.ini` (`[Startup]`, `r.DumpShaderDebugInfo=0`).
- Result (build 11:16, log `_local\build\logs\pico-hq-20261123-111606.log`): the cook ended in 48 seconds, 916 of 916 packages, with the Warning "Failed to compile Material ... M_StdTranslucentFrostedGlass ... Default Material will be used in game."
- For the team (do not decide here): that frosted glass shows the default material on the headset until a glass material that compiles on mobile forward is assigned in `HospitalRoom.umap`.
- Package step: `BUILD SUCCESSFUL` at 11:19. Output: `Build\Profiles\PICO-HQ\Development\20261123-111606\Android_ASTC\` (`WattleviewGrove-arm64.apk` 107 MB, `main.1.com.rmit.wattleviewgrove.obb` 256 MB).
- Install at 11:20 on headset `PA94Y0MGJ9180034G`: "Installation successful"; `pm list packages` shows `com.rmit.wattleviewgrove`. The start command made the process, but the headset was `Asleep` (nobody wore it), so the engine did not start and logcat has no engine lines. No crash line. OPEN: the user puts the headset on the head, starts "Wattleview Grove" and tells the live chat; then the live chat reads logcat.
- The headset clock is ACST (90 minutes behind the PC clock, AEDT).
- The old setup chat was not archived at 11:21: the app said that it "still has live work". Try again later.
- Editor for the character work: started at 11:21 with `UnrealEditor.exe <uproject> -EnablePlugins=MetaHumanCharacter`. This enables the plugin for that editor session only; the tracked `.uproject` is NOT changed. The team script refuses a package build while the editor runs, so close the editor before the next package build.

- 2026-11-23, about 11:25: "i wont be Here to click on yes and agree on things, so you'll have to take full control and handle it" (Reading by Claude: continue without approval prompts. Decisions that are the user's stay open: creative choice, spend, actions that cannot be undone.)

## Character drafts on UE 5.7.4: state and method (2026-11-23, about 12:00)

- The old setup chat is archived (the line "was not archived at 11:21" above is outdated).
- Editor start for the character work (this replaces the 11:21 line above): `UnrealEditor.exe <uproject> -EnablePlugins=MetaHumanCharacter -log -ini:Engine:[/Script/Engine.RendererSettings]:r.ForwardShading=False,[/Script/Engine.RendererSettings]:r.AntiAliasingMethod=2`. Reason: with forward shading on the PC, the MetaHuman skin material `M_skin_unified_UI` fails ("Shader is using too many SRVs: 65 (only 64 supported)") and the skin shows a checker pattern. The command line changes this editor session only; no tracked file is changed. THUS all drafts are desktop deferred renders. The look on the headset (mobile forward, lower LOD, hair cards) will be different; that is a later gate.
- Scripts (local, `_local\characters\scripts\`): `make_identity.py` (identity from `character_reference_v1.json`: face blend by landmark mean, body, skin, teeth, eyes, makeup removal, grooms), `studio.py` (grey studio, lights, six-view capture with a SceneCapture2D), `variants.py` (skin variants), `sheet.py` and `strip.py` (contact sheets, system Python with PIL).
- Local assets (not in git): `/Game/MetaHumans/Src/*` (`Content/MetaHumans/Src/`), drafts in `_local\characters\drafts\<character>\`.
- The studio level is `/Temp/Untitled_1` and is not saved. Build it again with `unreal.EditorLoadingAndSavingUtils.new_blank_map(False)`, `studio.build(new_level=False)`, `studio.relight(scale=6.0, sky=1.0)`.
- Findings:
  - UE 5.7 does not expose the preset blend to Python. The script moves the first 79 face landmarks to the weighted mean of the presets. This is an approximation of the team's blend, not the same result.
  - The presets have makeup (eyes, blush). The specification has none; the script removes it.
  - `r.HairStrands.Simulation 0` is necessary, or a scalp groom with guides does not show in the scene capture.
  - Grooms follow an actor turn only after an editor tick. For the three-quarter and profile views the camera, the walls and the lights turn; the actor stays.
  - Skin `u`: low is light, high is dark. Skin `v`: low is golden, high is pink.
  - `face_texture_index` sets the apparent age and sex of the skin detail (0 to 150 tested). It is not in an order. The catalogue is `_local\characters\drafts\textures\` (made on Maria at about 40, tone u 0.33 / v 0.40).
  - The team specification for Maria at about 40 (texture 56, u 0.41 / v 0.64) gives a young face (about 25 to 30) with a medium tan skin and blemishes. The fact sheet says light warm-olive, about 40, narrower lower face. The style frames show this difference; the user or the team decides.

## Character drafts: state at 12:20 (2026-11-23)

- Style frames for Maria at about 40 (local assets in `Content/MetaHumans/Src/`):
  - A = `MariaAge40Reference`: the team specification (skin u 0.41 / v 0.64, texture 56).
  - B = `MariaAge40_B`: A with the fact sheet skin (u 0.33 / v 0.40 "light warm-olive", texture 9 for "about 40"). Texture alternatives that look a little older: 140, 18, 100.
  - C = `MariaAge40_C`: B with a narrower lower face (jaw landmarks moved in by about 0.3 to 0.5 cm each side).
- Good images: `_local\characters\drafts\Maria40\Maria40_A_*` (11:50). The B and C images from 12:01 were faulty (no hair). They are replaced: all `Maria40_A/B/C_*` images are good now (see the 12:35 section).
- Hair fault (12:01 to 12:13): no character showed hair, eyebrows or eyelashes, in the scene capture and in the viewport. A stock preset (Vivian) showed the same fault, so the fault was in the editor session, not in the assets. Not the cause: groom bindings, `assemble_for_preview`, the skin cache limit, `r.HairStrands.Simulation`, `r.HairStrands.Enable` off and on, GPU memory (2.5 of 8 GB). The fault started when a second character was put in the level while the first one was there (12:01). Repair: editor restart at 12:14 (process stopped; all assets were saved before). `Saved\Autosaves\PackageRestoreData.json` was renamed to `.bak` so that no restore dialog stops the start.
- Rule from this (OLD, replaced by the 12:35 section): one character in the level at one time. The correct rule is one editor restart for each character. A duplicate of a MetaHuman character has no preview until the grooms step (`make_identity.run(..., steps=("grooms",))`) runs.

## Character drafts: state at 12:35 (2026-11-23)

All six style frames of Maria are captured with hair. The live chat looked at each one. The user picks one frame for each age; nothing more is built before that.

### Hair in the editor: final findings and the proven procedure

- Only the FIRST character placed in an editor session gets correct hair. For each later character the grooms do not follow the turn of the actor, and the scalp groom with guides (`Hair_S_SweptUp`, `Hair_M_Layered`) does not show at all. No order of the grooms step, `r.HairStrands.Simulation` and the capture repairs this in the same session.
- Proven procedure: one editor restart for each character. Each line is its own editor call:
  1. Studio set-up (`new_blank_map`, `studio.build(new_level=False)`, `studio.relight(scale=6.0, sky=1.0)`, `studio.prepare()`).
  2. `studio.place(path, label)` (default yaw -90).
  3. `make_identity.run(spec, asset_name=..., steps=('grooms',))` (this saves the asset).
  4. `studio.capture(...)` as a test. The eyebrows show. `Hair_S_SweptUp` shows at once; `Hair_M_Layered` does not show yet.
  5. Wait 10 seconds, then `studio.wake_hair()`.
  6. `studio.capture(...)`: the scalp hair shows.
- A skin change with `variants.skin(...)` on the placed first character keeps the hair. Thus several skin variants can be captured in one editor session.
- Editor restart: stop `UnrealEditor`, rename `Saved\Autosaves\PackageRestoreData.json` to `.bak`, start with `-EnablePlugins=MetaHumanCharacter -log` and the two `-ini:Engine:` overrides for deferred shading (`r.ForwardShading=False`, `r.AntiAliasingMethod=2`). No tracked file changes.

### The six frames

Maria at about 40 (`_local\characters\drafts\Maria40\`, strip `Maria40_ABC_front.jpg`, sheets `Maria40_A/B/C_sheet.jpg`):

- A = `MariaAge40Reference`: team specification (skin u 0.41 / v 0.64, texture 56). Reads about 25 to 30. Blemishes, medium tan saturated skin, wide lower face.
- B = `MariaAge40_B`: fact sheet skin (u 0.33 / v 0.40, texture 9). Reads about 40. Lighter warm skin, more age detail.
- C = `MariaAge40_C`: B with a slightly narrower lower face. The difference from B is small.

Elderly Maria (`_local\characters\drafts\Maria\`, strip `Maria_ABC_front.jpg`, sheets `Maria_A/B/C_sheet.jpg`). Only A is an asset (`MariaReference`); B and C are captures with a skin change that is not saved:

- A: team specification (u 0.46 / v 0.6, face texture 121, body texture 8, roughness 1.1). Reads about 75 to 80. Heavy sun spots on the forehead. Orange-tan saturated face and body.
- B: A with the fact sheet skin (u 0.33 / v 0.40), texture 121. Lighter and less orange. The sun spots stay.
- C: B with face texture 120. The cleanest and most natural skin. The body skin (body texture 8) is more orange than the face; repair this if C is picked.

Face texture tests on the elderly Maria (`_local\characters\drafts	est\EldTex_strip.jpg`): 121 heavy sun spots; 51 clean with deep forehead lines; 120 cleanest; 50 pinker with strong wrinkles; 70 darker lips. Other textures that look elderly in the catalogue: 52, 53, 54, 55, 47, 11, 20, 21, 109, 127.

### Observations of the live chat (for the user; not decisions)

- The iris is very dark; the eyes read nearly black.
- The short swept grey hair matches the team MetaHuman sheet ("short white hair"). It does not match Neda's 2D sheet (fuller swept-back silver hair).
- The team face blend (Grace / Vivian / Jelena) does not read clearly as Italian. Elderly C reads somewhat East Asian. A frame with a more Mediterranean face blend is an idea only; it is a decision of the user or the team.
- The earlier statement "the project path is too long for the shader debug folder" is not proven. Proven: the failed glass material and the endless engine retry with `r.DumpShaderDebugInfo=2`.

### Waits for the user

- The pick: A, B or C for each age (or a new direction).
- The headset on the head for the launch check of the installed build.
- The open questions in `_local\characters\Character_Fact_Sheets.md` (arm, hair style, blouse, Enzo, gardener, and others).

## Character drafts: state at 13:10 (2026-11-23): preset catalogue, frames D and F, vertex fit

The user is away until about 14:10 to 14:25 ("you'll have to take full control and handle it"). The live chat continued without approval prompts and held all decisions that are the user's.

### Editor crash by autosave, and the repair

- The editor crashed when the autosave tried to save dirty plugin presets (`/MetaHumanCharacter/Optional/Presets/...`). Repair: set `bAutoSaveEnable` to False in memory after each editor start (first line of the studio set-up). No tracked file changes.
- About 140 MB of autosave files stay in `Saved\Autosaves`. They are by-products. They are not deleted.

### Preset catalogue (29 presets)

- Images: `_local\characters\drafts\presets\P_<name>_front_face.png` and `_three_quarter_face.png`; strips `cat_female_1.jpg`, `cat_female_2.jpg`, `cat_male_1.jpg`, `cat_male_2.jpg`.
- Female: Ada (Black), Aera (East Asian), Aoi (East Asian, elderly, male-looking), Asha (Black), Celeste (European / Latina-like), Etta (young, mixed / Black), Grace (ELDERLY EAST ASIAN), Jelena (pale European), Lani (elderly Pacific), Sook-ja (elderly East Asian), Sunita (South Asian), Tuya (East Asian), Vivian (European), Zuri (Black). No elderly European woman exists.
- Male: Bo, Bruce (European, 55 to 60), Cameron, Dominic, Isaiah, Jorge, Kelvin, Lorenzo (elderly, lean, European / Mediterranean read), Mateo (Black, very dark iris), Mikel, Omari, Orlando (European, young), Trey, Victor, Walter (elderly European).
- Consequences for the team specification (not decisions): the Grace-dominant blend of the elderly Maria (Grace 0.5) explains the East Asian read of frames A, B and C. "Iris from Mateo" explains the nearly black eyes.

### Key finding 1: the landmarks have a weak effect

`make_identity` and `variants.face_like` move the 79 face landmarks only. This changes proportions a little. The base mesh decides the ethnicity and the age. Frame E (`MariaElder_E`, a landmark test) failed for this reason; it is a by-product.

### Key finding 2: a true face fit at vertex level works (`_local\characters\scripts\vfit.py`)

- `MetaHumanCharacterEditorSubsystem.fit_state_to_target_vertices(character, params)` fits a character to a full set of head vertices. `params` = `unreal.MetaHumanCharacterFitToVerticesParams` (`head_vertices`, `teeth_vertices`, `left_eye_vertices`, `right_eye_vertices`, `options` = `unreal.FitToTargetOptions` with `alignment_options` and `disable_high_frequency_delta`).
- The face skeletal mesh LOD0 as a DynamicMesh has 33845 vertices in DNA mesh order: head 0..24048, teeth 24049..28294, left eye 28955..29724, right eye 29725..30494 (checked with material ids).
- Self-test: a Vivian duplicate fitted to its own vertices does not change. A Vivian duplicate fitted to the vertices of Grace shows the face shape of Grace with the skin of Vivian (`drafts\test\VF_grace_cmp.jpg`; by-product asset `VFit_Test`).
- Use alignment `TRANSLATION`, because the head height differs between presets (about 22 cm between Grace and Vivian).
- After the fit: `commit_face_state(character=ch)`, then `save_asset(path, only_if_is_dirty=False)`. The shape stays after an editor restart.
- Vertex sets are in `_local\characters\cache\verts_<name>.json` (Aera, Bruce, Celeste, Grace, Jelena, Lani, Lorenzo, MariaAge40_B, Orlando, Sook-ja, Tuya, Vivian, Walter, F2_target, MariaElder_F). `vfit.cache_preset(name)` adds one.
- What this permits: a correct weighted blend of preset heads (the team recipes for all five characters), and an "age delta" that makes a face older or younger.

### Frame D and frame F of the elderly Maria

- D = `MariaElder_D`: duplicate of `MariaAge40_B` (European face shape) with elderly skin (u 0.33 / v 0.40, face texture 120, body texture 0, roughness 1.1) and the elderly grooms. Reads European, but only about 55 to 60: a young face shape with old skin. Body texture: 0 is nearest to the face; 1 is orange; 8 is deeper orange-brown.
- F = `MariaElder_F`: duplicate of D plus a vertex fit to the "F2" target: `MariaAge40_B + 1.0 x (mean(Walter, Lorenzo, Grace, Sook-ja) - mean(Bruce, Orlando, Aera, Tuya))`. Reads as an elderly woman of about 70 to 75 with a European base: jowls, hooded eyes, thinner lips, narrower lower face. A weighted mean (F1: MariaAge40_B 0.45 / Grace 0.25 / Walter 0.15 / Lorenzo 0.15) was worse: a little masculine and a little East Asian (`drafts\test\F2_cmp.jpg`).
- HAIR AND THE FIT (important): a character that has a fitted head when it is placed shows NO scalp hair (six tests). The order that works, each line its own editor call, in a fresh editor session: duplicate D and save → `studio.place` → grooms step → capture → wait 10 s → `studio.wake_hair()` → capture (hair shows) → `vfit.fit(path, vfit.load('F2_target'))` + `commit_face_state` → capture (hair stays, face has the new shape) → capture all views → save. It is not tested whether the saved `MariaElder_F` shows hair when it is placed in a new session; if not, do the fit again in this order (asset backup of D: `_local\characters\cache\MariaElder_D.backup.uasset`).
- Files: `_local\characters\drafts\Maria\Maria_D_*` and `Maria_F_*` (six views each), `Maria_D_faces.jpg`, `Maria_D_body.jpg`, `Maria_F_faces.jpg`, `Maria_F_body.jpg`, strips `Maria_ABCD_front.jpg`, `Maria_DF_front.jpg`, `Maria_ABCDF_front.jpg`.
- Observations for F (not decisions): the arms and legs are more orange and smoother than the face (young body skin); the eyes are nearly black (iris from Mateo); forehead sun spots come from face texture 120; a small East Asian read can stay at the eyes because two of the four "old" presets are East Asian.

### By-products (not deleted)

`Content\MetaHumans\Src\MariaElder_E` (failed landmark test), `VFit_Test` (fit proof), `_local\characters\cache\` (vertex sets, D backup), autosave files in `Saved\Autosaves`, test images in `_local\characters\drafts\test\`.

### Waits for the user (13:10)

- The pick for the elderly Maria: A, B, C, D or F. The pick for Maria at about 40: A, B or C.
- All items of the list above (headset on the head, open questions).

## Character drafts: state at 13:20 (2026-11-23): Maria at about 40 frame D, elderly frame G, matched pairs

Superseded pick list: see "Waits for the user (13:20)" below.

### New vertex targets (`_local\characters\cache\verts_<name>.json`)

- `M1_target` = mean(MariaAge40_B 0.5, Celeste 0.5). `M2_target` = mean(MariaAge40_B 0.25, Celeste 0.75). Celeste is the nearest preset to a Mediterranean woman.
- `M3_target` = M1 + 0.4 x age delta. `G_target` = M1 + 1.0 x age delta. Age delta = mean(Walter, Lorenzo, Grace, Sook-ja) - mean(Bruce, Orlando, Aera, Tuya).
- Bald tests: `_local\characters\drafts\test\M1_*`, `M2_*`, `M3_*`, `M_cmp.jpg`, `M3_cmp.jpg`. M2 moved too far from the B identity; M1 kept it. M3 (M1 with a little age) reads mid-40s.

### Maria at about 40, frame D (proposal)

- `MariaAge40_D`: duplicate of `MariaAge40_B` (skin, eyes and grooms of B), hair shown first, then fitted to `M3_target`, committed and saved.
- Reads mid-40s, European / Mediterranean, narrower face than B and C. The widow's peak hair line is the same as B. An ear tip shows through the hair in the three-quarter view (the hair follows the old head shape).
- Files: `_local\characters\drafts\Maria40\Maria40_D_*` (six views), `Maria40_D_faces.jpg`, `Maria40_D_body.jpg`, `Maria40_D_sheet.jpg`, strip `Maria40_ABCD_front.jpg`.

### Elderly Maria, frame G (proposal)

- `MariaElder_G`: duplicate of `MariaElder_D` (elderly skin u 0.33 / v 0.40, face texture 120, body texture 0, elderly grooms), hair shown first, then fitted to `G_target`, committed and saved.
- Reads about 70, European / Mediterranean: long narrow face, hooded eyes, thin lips, jowls, a clear nose bridge. Less East Asian read at the eyes than F. The left and right eyes are not equal (the right eye of the character is more hooded). The neck shows deep rings.
- Same observations as F: arms and legs are more orange and smoother than the face (young body skin); eyes nearly black (iris from Mateo); forehead sun spots from face texture 120.
- Files: `_local\characters\drafts\Maria\Maria_G_*` (six views), `Maria_G_faces.jpg`, `Maria_G_body.jpg`, `Maria_G_sheet.jpg`.

### Matched pairs ("the same person at two ages")

- Pair 1: about 40 frame B (or C) with elderly frame F. Same base shape (`MariaAge40_B`), F = B + 1.0 x age delta.
- Pair 2: about 40 frame D with elderly frame G. Same base shape (`M1_target`), D = M1 + 0.4 x age delta, G = M1 + 1.0 x age delta.
- Strip of the two pairs: `_local\characters\drafts\Maria\Maria_pairs_front.jpg`.
- Elderly A, B and C (team recipe with landmarks, Grace-dominant) and elderly D (young shape with old skin) have no matched face at about 40.

### Sent to the user (SendUserFile)

`Maria_ABCDF_front.jpg`, `Maria_F_faces.jpg`, `Maria_F_body.jpg`, `Maria_D_faces.jpg`, `Maria_pairs_front.jpg`, `Maria40_ABCD_front.jpg`, `Maria_G_faces.jpg`, `Maria40_D_faces.jpg`.

### Waits for the user (13:20)

- The pick for the elderly Maria: A, B, C, D, F or G. The pick for Maria at about 40: A, B, C or D. A matched pair (B or C with F; D with G) keeps the two ages the same person.
- Garments and the bruise start after the pick.
- All items of the lists above (headset on the head, open questions).

## Character drafts: state at 13:46 (2026-11-23): Gardener, David, Enzo, and the head size finding

The user is still away (return at about 14:10 to 14:25). All items below are proposals. No decision of the user or the team was made.

### Key finding 3: a body change makes the head too large; the repair is alignment `NONE`

- After `make_identity` changes the body (Height, Fat, Muscularity), the head of the character is larger than a preset head and sits lower. A fit with alignment `TRANSLATION` keeps that scale.
- Measured (least-squares scale of the upper head half against the target; `_local\characters\scripts\scale_check.py`, system Python): Enzo A 1.231, David B 1.111, Gardener A 1.077. All preset heads have the same size (about 20.3 cm across the ears, 23.3 cm front to back).
- `MetaHumanAlignmentOptions` values: NONE, ROTATION_TRANSLATION, SCALING_ROTATION_TRANSLATION, SCALING_TRANSLATION, TRANSLATION. Test on Enzo: SCALING_TRANSLATION 1.095; TRANSLATION 1.231; NONE 1.002.
- Repair: `vfit.fit(path, target_abs, alignment='NONE')`. `target_abs` = the target moved in z by the neck-base difference (lowest 5 % of the target z range: mean z of the placed actor minus mean z of the target). Shifts: Enzo -0.85 cm, David -6.50 cm, Gardener -10.83 cm. Cache files `verts_David_target_abs.json`, `verts_Gardener_target_abs.json`.
- The Maria frames are NOT affected: 40 D 1.016, elderly G 1.020, elderly F 1.020 (their bodies changed little). They stay as they are.
- This replaces the line "Use alignment `TRANSLATION`" of key finding 2 for characters with a changed body. The note is also in the `vfit.py` docstring.

### Vertex targets of the three men (team recipe as a true vertex blend)

- `Gardener_target` = Walter 0.45 / Bruce 0.30 / Lorenzo 0.25. `David_target` = Orlando 0.50 / Mateo 0.25 / Dominic 0.25. `Enzo_target` = Lorenzo 0.45 / Mateo 0.35 / Jorge 0.15 / Walter 0.05.
- Order for each man, one fresh editor session each: studio set-up → `make_identity.run(spec, asset_name=NEW, steps=('body','skin','teeth','eyes','makeup'))` → `studio.place` → grooms step (+ slot clear) + capture → wait 10 s → `studio.wake_hair()` + capture → fit with `NONE` + `commit_face_state` → captures → save.
- Left-over preset grooms: `make_identity` does not clear slots that the specification does not name. Clear them in the grooms call: `inst = ch.internal_collection.default_instance; inst.set_single_slot_selection('Beard', unreal.MetaHumanPaletteItemKey())` inside `make_identity.Editing(ch)`, then `assemble_for_preview(ch)`. If the scalp hair is gone after that, `studio.wake_hair()` brings it back.

### Current drafts (correct head size)

- Gardener: `Content\MetaHumans\Src\GardenerReference_B`. Files `_local\characters\drafts\Gardener\Gardener_B_*`, `Gardener_B_faces.jpg`, `Gardener_B_body.jpg`, `Gardener_B_sheet.jpg`. Reads: elderly European man, about 70, bald top, grey curly side hair, full grey beard, frown, stocky body with a belly. Walter's moustache (`WI_Mustache_L_Wavy`) stays in the slot; the specification does not name it; with the full beard it reads natural. The side hair stands away from the head behind the ears.
- David: `Content\MetaHumans\Src\DavidReference_C`. Files `_local\characters\drafts\David\David_C_*`, `David_C_faces.jpg`, `David_C_body.jpg`, `David_C_sheet.jpg`. Reads: about 35, dark hair with a side part, clean-shaven with a stubble shadow (the shadow is in face texture 72), pink ears, pink area below the eyes. Beard and Mustache slots are clear.
- Enzo: `Content\MetaHumans\Src\EnzoReference_B`. Files `_local\characters\drafts\Enzo\Enzo_B_*`, `Enzo_B_faces.jpg`, `Enzo_B_body.jpg`, `Enzo_B_sheet.jpg`. Reads: about 45 to 50, dark slick-back hair, no moustache, Latin / Mediterranean read, red nose, visible pores, stocky body. Beard and Mustache slots are clear.
- Strips of the three men: `_local\characters\drafts\Men\Men_v2_front.jpg`, `Men_v2_bust.jpg`, `Men_v2_body.jpg`.
- All three: eyes nearly black ("iris from Mateo" in the specification).

### Observations for the team (not decisions)

- David and Enzo have a share of the Mateo preset (0.25 and 0.35; Mateo is a Black preset). The background in the story is Italian. Does the face read as Italian enough?
- Enzo reads about 45 to 50. Which age does the story need (Enzo in Maria's memory, or Enzo now)?
- David: stubble shadow or a clean face texture?
- Gardener: keep the moustache with the beard? The ethnicity of the gardener is open.
- The body skin is more orange than the face on all three men.

### By-products (superseded, not deleted)

`GardenerReference` (draft A, head 1.08), `DavidReference` (draft A, left-over moustache and stubble groom), `DavidReference_B` (head 1.11), `EnzoReference` (draft A, head 1.23); images `Gardener_A_*`, `David_A_*`, `David_B_*`, `Enzo_A_*`, `Men\Men_front.jpg`, `Men\Men_body.jpg` (old fits); cache reads `verts_*_fitted.json`; test images `drafts\test\En*`, `Dv*`, `Gd*`.

### Waits for the user (13:46)

- The pick for Maria (see 13:20). Garments and the bruise start after the pick.
- A first opinion on the three men (direction good, or a different face blend).
- The headset on the head for the launch check. The open questions in `_local\characters\Character_Fact_Sheets.md`.
- State of the editor: it runs with `-EnablePlugins=MetaHumanCharacter` and deferred shading from the command line; close it before the next package build.

## Bruise test: result (2026-11-23, about 15:30)

- The method works: a bruise painted into a copy of the body detail map shows on the skin (left forearm, test body `MariaElder_G`). Details, arguments and the right-arm mirror: `_local\characters\drafts\bruise\NOTES.md`. Strips: `Bruise_strengths.jpg`, `Bruise_distance.jpg` (sent to the user).
- A direct texture import inside an MCP call crashes the editor. `bruise_probe.import_map` now does the import in a one-shot Slate post-tick callback.
- My read: "medium" (strength 0.9) fits "there, but not too obvious" at 0.6 m and is only just visible at 1.5 m. The shape of seed 7 is a small crescent; a different seed is necessary for a rounder mark.
- Not tested: rest pose, right arm, headset, the assembled character (the baked body map may need different strength values).
- Waits for the user: the strength (faint, medium, strong). The arm stays an open conflict.
- 15:10: the app refused `start_session` because the user works over Remote Control. The character target work runs as a background worker on Opus (no Fable).

## Target sheets and build round 1 (2026-11-23, about 15:45)

- Target sheets from the script, the comments, the handover sheet, the Miro export and the designs from Neda: `_local\characters\targets\` (`OVERVIEW.md`, `Maria_Elderly.md`, `Maria_40.md`, `Enzo.md`, `David.md`, `Gardener.md`, `Others.md`, `Compare_<Name>.jpg`, `Overview_compare.jpg`). `Overview_compare.jpg` is sent to the user.
- Main gaps of the old drafts: iris nearly black (copied from Mateo), body skin orange, no clothes, flat hair; elderly Maria reads 65 to 70 and too thin; Maria at 40 and Enzo read Latin American, not Italian; David has the wrong ethnicity read (restart); the Gardener head is usable, his workwear is missing.
- UE 5.7 MetaHuman Character has only one garment (`WI_DefaultGarment`). Each garment must be made (Marvelous Designer to Outfit Asset) or bought. This route is the user's decision.
- 13 open questions with their sources: `OVERVIEW.md`. Not decided by me.
- Build round 1 (editor worker = the former bruise-test side chat, `local_1e2c58be-24f8-4433-8d29-e46ca7d53561`, Opus): new identities `_T1.._T3` for Maria at about 40, David and Enzo; choice sheets go to `_local\characters\drafts\targets_round1\`. Then: the user picks, then elderly Maria is aged from the picked face.

### User feedback, 2026-11-23 about 15:50 (verbatim)

"I think the lady has Italian roots? Verify and ensure that is reflected in her design."

Checked: yes. Story V2 gives Maria Russo, 82, an Italian background; she speaks Italian when she is settled (line M09 "Enzo... l'hai trovato."); Italian kitchen garden; husband Enzo. The team recipe note also says "Italian / Mediterranean". Not in any source: her region of Italy, her year of migration, if she was born in Italy. The old drafts did NOT read Italian (Maria at 40 read Latin American; elderly Maria had a Grace-dominant blend). Build round 1 makes the new face of Maria at about 40 as a Southern Italian woman; elderly Maria is then aged from the picked face.

### User feedback, 2026-11-23 about 15:55 (verbatim)

"Body proportions, costumes etc all has to be really well done and refined"

My reading: the quality bar covers the whole character, not only the face. Body proportions (height, build, posture for the age) follow the target sheet and get their own check. Costumes are made to a refined standard (correct cut, fit, fabric and pattern for each character and period), not a default garment. The clothes route (Marvelous Designer or bought assets) is the user's decision and is asked.

### User feedback, 2026-11-23 about 16:05 (verbatim)

"I don't have marvelous designer, is it free? Can you run it for me if it is? Can we use fab assets for it?"

Checked on the web (2026-11-23): Marvelous Designer is not free. Personal licence USD 39 for each month or USD 280 for one year; a 14-day free trial with all functions; a student plan (USD 8.25 for each month) and an indie tier on request. The free one-year licence from Epic was for UEFN creators (2024) and I found no current offer. Fab has MetaHuman parametric outfits (`.mhpkg`, wardrobe items) for UE 5.6 / 5.7 that resize to the body. A Sonnet worker makes the candidate list: `_local\characters\targets\Fab_candidates.md`. Purchases are the user's decision and the user's action.

### User feedback, 2026-11-23 about 16:15 (verbatim)

"The design for Maria doesn't look right compared to the script and neda's generations, think again"

### User feedback, 2026-11-23 about 16:20 (verbatim, three messages)

"We can stray a bit from neda's designs as long as they are rooted in script"

"Can we no alter epic games assets from fab to adjust to our need? Can you not create from scratch?"

"I am asking all this as I am relying on you a lot for getting this done while I oversee things"

"Also, I don't see you starting new chats, are you following the migration setup and rules for Claude code properly?" (user, verbatim, 2026-11-23 about 16:25)

## Maria: design and method corrected (2026-11-23, about 16:30)

My read after a new look at Neda's sheet against draft G: the draft is a lean, taut face of about 60, tan-orange, cropped hair, upright athletic body. The sources show a small, soft, stooped Italian woman of 82. The method was wrong too: "Maria 40 plus an age delta" adds lines, not soft tissue, weight and posture.

Decisions (mine, method only):
- Elderly Maria is built directly to the target and is the first deliverable. Maria at about 40 comes later and is derived from the approved elderly face.
- Script-rooted points that go past Neda: hair long enough to brush and a little untidy (morning, not yet brushed); frail and small (osteoporosis, unsteady, fall); light olive skin with sun age spots, hands match the face; tired and worried, not stern.
- Sent to the build chat `local_1e2c58be-24f8-4433-8d29-e46ca7d53561` at about 16:30. Expected: `_local\characters\drafts\targets_round1\MariaElder_choice.jpg`.

Proposed to the user, not decided: photoreal style frames of elderly Maria first (Higgsfield credits, balance 2443); the wall photo as a made image, so that no MetaHuman of Maria at 40 is necessary.

## Clothes route (2026-11-23, about 16:30)

Fab research done: `_local\characters\targets\Fab_candidates.md`. One pick for each piece is about AUD 189 to 210 (stated prices, tax not included); one blouse is free. No candidate: gold cross, belts, lanyard and ID card, thin rectangular glasses, gardener boots, the fitted floral sundress. Free from Epic: MetaHuman Fashion Starter Kit (UE 5.7, a tailoring example project, not a clothing pack). Fab licence summary permits a private repository shared with project collaborators; the full EULA is not read.
Blender is not found on this PC in the default location. A from-scratch route needs Blender (free; a download needs the user's permission).
Waits for the user: spend on Fab (the user buys), permission for the Blender download, credits for style frames.

### User feedback, 2026-11-23 about 16:40 (verbatim)

"Download blended, no issues. Tell me exactly how many credits you plan to spend on hf so that I can see if that is acceptable.

Ideally I don't want to spend money at all, let's make whatever progress we can before I have to spend money"

My reading: Blender download and install is approved. No Fab purchase now. No Higgsfield credits before the user sees an exact number and agrees. Progress first with the routes that cost nothing: MetaHuman build in the editor, clothes from scratch in Blender.

## Higgsfield quote and work with no spend (2026-11-23, about 16:50)

- `start_session` was refused again (Remote Control turn). A background helper (Opus, effort medium) does the Blender work: install Blender from the official source, scripts in `_local\characters\scripts\garments\`, Maria's trousers, cardigan and blouse, check sheet `_local\characters\drafts\garments\Maria_outfit_check.jpg`, notes `_local\characters\drafts\garments\NOTES.md`. It does not use the Unreal Editor.
- Quote from the Higgsfield server (no image made): Nano Banana Pro, 2k, 3:4 = 2 credits for each image; 3 images = 6 credits. Soul 2.0, 2k = 0.12 credits for each image. No unlimited allowance is available on the account. Balance 2443.05 credits (ultra plan).
- Proposal to the user: first round 3 photoreal style frames of elderly Maria = 6 credits; hard limit 24 credits for all Maria frames (12 images: face, body and one correction round). These credits are already in the account: no new payment. WAITS for the user's OK. Nothing is generated before that.
- No Fab purchase, no Marvelous Designer.

### User feedback, 2026-11-23 about 16:55 (verbatim)

"Also, start the next starred chat as the setup suggests"

Result: the app refused `start_session` again ("The user is working over Remote Control, and this turn can't start that session"). The handoff is saved in `_local\handoff\HANDOFF_2026-11-23_star2.md`. The star chat continues here until a turn that the user types in the desktop app; then the successor starts first.

### User feedback, 2026-11-23 about 17:00 (verbatim)

"Approve 6, limit 24"

Meaning: 6 Higgsfield credits are approved now for 3 photoreal style frames of elderly Maria (Nano Banana Pro, 2k, 2 credits for each image). Hard limit 24 credits for all Maria frames. Bruise strength is still open.

## Maria style frames, round 1 made (2026-11-23, about 14:45 by the system clock; new star chat "characters 2")

- 3 photoreal style frames of elderly Maria made on Higgsfield (Nano Banana Pro, 2k, 3:4, text only). 6 credits spent; balance 2443.05 to 2437.05. 18 credits remain under the limit of 24.
- Files: `_local\characters\drafts\styleframes\Maria_A.jpg`, `Maria_B.jpg`, `Maria_C.jpg` (PNG originals beside them), contact sheet `Maria_ABC_sheet.jpg`. Prompts, settings, job ids and the read: `_local\characters\drafts\styleframes\PROMPTS.md`.
- Star chat read against Neda's sheet. A: soft round face, jowls, hooded lids, fair skin, silver-white hair brushed back; reads about 80; nearest to Neda; a little stern and passport-flat. B: more bone, longer steel-grey hair; reads about 70 to 75, too young. C: most tired and worried face and best blouse print, but tanned skin with many spots, darker vignetted background, crucifix with a figure; not frail.
- Recommendation given to the user: A as the face target, with the worried expression of C as the mood note. None of the frames shows the stooped body (chest-up front view).
- Sent to the user for the pick (A, B or C). Bruise question (faint, medium, strong) asked again.
- Worker state at about 14:45: editor side chat `local_1e2c58be-24f8-4433-8d29-e46ca7d53561` is in work; `MariaElder_choice.jpg` does not exist yet. The Blender helper of the old star chat shows no output (no `garments` folder, Blender not installed). Old star chat not archived yet.

### User feedback, 2026-11-23 about 14:50 by the system clock (verbatim)

"Frame A"

Meaning: frame A (`_local\characters\drafts\styleframes\Maria_A.jpg`) is the face target for the elderly Maria MetaHuman. The star chat's mood note stays a proposal: the tired, worried expression of frame C. Bruise strength is still open.

### User feedback, 2026-11-23 about 14:55 by the system clock (verbatim)

"Remember, neda's design is just inspiration, the script dictates the final look"

Meaning: the script is the authority for the final look of each character. Neda's 2D designs are inspiration only. Each sheet and frame is judged against the script target first (`_local\characters\targets\*.md`), then against Neda's design as a secondary note. Applies to all characters, not only Maria.

### User feedback, 2026-11-23 about 15:05 by the system clock (verbatim)

"You have all the info that is relevant. I need you to make smart decisions and be critical of your own work. I'm relying on you to handle this."

Meaning: the star chat decides the working questions itself (for example the bruise strength) and does not put them to the user. It reviews its own work and the workers' work critically before it shows a result. Still the user's: spend beyond the approved credits, purchases, downloads other than Blender, commits, and anything that cannot be undone. The source conflicts in `OVERVIEW.md` stay with the team; the script reading is the working default.

## Star chat decisions and review (2026-11-23, about 15:10 by the system clock)

Decided by the star chat (the user delegated the working decisions; see the feedback above):
- **Bruise:** medium strength, right wrist / distal forearm (script reading; working default, the arm is still a team conflict), 2 days old, half under the cardigan cuff. Reason: the script says "only visible on a second look"; a faint bruise can disappear on the PICO forward renderer. The headset check can change the strength.
- **Hair:** stock groom `S_BobLayered` (option 1 of `targets_round1\MariaElder_hair_best3.jpg`), colour corrected to silver-white. Reason: brushed back, nape length, enough length for the hair-brush task in the script.
- **No more style frames now.** Frame A is enough as the face target. A body frame is not necessary: the body target is in `Maria_Elderly.md` and the stoop is animation. 18 credits stay unused.
- **Garments are fitted to the real MetaHuman body.** The editor side chat got a request to export `_local\characters\export\MariaElder_body.fbx`. The garment scripts read MetaHuman bone names, so a refit is one script run.

Review (critical, against the script target):
- MetaHuman face in the hair sheet: not acceptable yet. Lean angular face, reads about 70 and not Southern Italian, ruddy blotchy skin, neck more orange than the face, irises near black. Sent to the editor side chat as the defect list.
- Trousers (Blender helper, first pass on a stand-in body): not acceptable yet. Too tight (ease about 11 to 13 mm; they read as leggings, target is a loose straight leg), a pinch defect at the front, a lump at the seat in the side view, colour too light (target dark brown-black). The method (scripts driven by body landmarks) is sound.
- My own error: I ranked the style frames by nearness to Neda's sheet, and I asked the bruise question three times. Corrected: the script target is the measure, and the star chat decides.
- David, Enzo and Maria40 sheets exist (`targets_round1`), with frank notes from the worker. Deferred until elderly Maria is right.

## Star chat review: elderly Maria round 1 and the first outfit (2026-11-23, about 15:25 by the system clock)

Both results fail the script target. Neither is offered to the user as a choice.

**MetaHuman face (`targets_round1\MariaElder_choice.jpg`, comparison `MariaElder_round1_vs_frameA.jpg`).**
- Keep: height 154.7 cm, dark brown iris, crepey neck, start of jowls, light hair, stock groom `S_BobLayered`.
- Fails: T1, T2 and T3 are one face (same base preset), so there is no choice. Age reads 65 to 70, not 80 to 85 (the worker's own read "75-85" is too kind). Face is long and lean, not round-oval. Reads Latin American, not Southern Italian. Face skin is red and blotchy with an orange forehead; target is one even fair olive tone. Lids are not hooded. Body and arm skin reads about 45.
- Round 2 orders sent to the editor side chat: one best face to frame A plus one real alternative, stronger age, fuller lower cheeks, lid mask, skin without red, sheet `MariaElder_round2.jpg` with frame A as the reference row. The body FBX export comes first.
- Tool limits (worker's notes): no stoop in the character asset (animation later); stock grooms only, so the hair falls forward a little; a groom shows only once per editor session.

**Outfit (`drafts\garments\Maria_outfit_check.jpg`; the Blender helper of the old star chat; blouse not made).**
- Keep: the method (scripts, about 4 minutes for a full run), the rib cuffs and rib hem, loose straight trouser cut.
- Fails: cardigan is baby pink (target dusty rose), has stair-step patches on the shoulders, square padded shoulders, felt-like sleeves, stiff torso. Trousers are mid grey (target dark brown-black) and too short. No blouse. Fitted on a stand-in body.
- A new helper (Opus, effort medium, background) corrects these and adds the blouse: sheet `Maria_outfit_check_v2.jpg`. It uses the real body export if that exists in time.
- Not modelled, and not decided: the bandage on the forearm in Neda's sheet (the script says a bruise; the arm is a team conflict).

The old star chat reported "no more running work". Correction (about 15:27): the archive call was refused, because the app reports live work in that chat. The old star chat is NOT archived. One more attempt later, or the user archives it from the sidebar.

## Star chat status (2026-11-23, about 15:30 by the system clock)

- The editor worker confirmed that it read the round 2 orders. It exported the real body: `_local\characters\export\MariaElder_body.fbx` (LOD0, A-pose, MetaHuman skeleton, no head mesh; Chest 92, Waist 82, Hip 98, Height 154). The round 2 face against frame A is in progress.
- Worker note, not acted on: Enzo_T2 is not equal to David_T2 in the body (chest +6 cm, waist +11 cm). Deferred with David and Enzo.
- Garment helper, interim view `Maria_outfit_v2_front.png` (my look): trousers colour, length and leg are now correct; the cardigan colour is near dusty rose. Not accepted: the blouse comes through the cardigan, torn faces at the elbows and the hem, moiré on the forearm knit, the collar is a lump. The helper has these points and the order to fit all three garments to the real body.

## User feedback (2026-11-23, about 15:35 by the system clock), verbatim

"Remember that the whole point of doing this in UE is to get very close to accurate and realistic character so make sure we get all things right that looks accurate and really refined in this experience"

### Star chat: the quality bar that follows from this (my interpretation)

"Good for a game" is not accepted. A result passes only if it looks accurate and refined at the distance of the experience.

- Where it is judged: in Unreal, in the hospital scene light, from the viewer position at 0.5 to 1 m. Blender check renders and flat editor captures are only a first filter. The last gate is the PICO headset (mobile forward renderer; the README says that this conflicts with MetaHuman skin, so the device look is a risk and is checked early, not at the end).
- Face: reads 80 to 85; the round-oval shape with full lower cheeks and jowls; hooded lids; folds and neck creases in the surface, not only in colour; even fair warm olive skin without red or orange patches; dark brown eyes; silver-white hair without dark strands and with a natural hairline; sparse grey brows; no smudge or artefact.
- Hands and forearms (the nearest thing to the viewer in VP2): aged skin of the same tone as the face, veins, nails, and the bruise.
- Clothes: no clipping, no torn faces, real folds and drape, fabric that reads as knit or cotton at 0.5 m, clean seams, buttons, a pointed collar, correct colours under the scene light.
- Each sheet from now on includes a close view of the face and a close view of hand and cuff at 0.5 m.
- Order of work: accuracy first on elderly Maria, complete (face, hands, outfit, in the scene, on the device), before the other characters start.

## Star chat review: elderly Maria round 2 (2026-11-23, about 15:45 by the system clock)

Sheet `_local\characters\drafts\targets_round1\MariaElder_round2.jpg`; my comparison at equal pupil distance `MariaElder_round2_vs_frameA.jpg`. Assets `MariaElder_R2A` (kept) and `MariaElder_R2B` (dropped: hooked nose, no gain).

- Verdict: better, but it does not pass the script target or the quality bar. My age read is 72 to 78 (the worker said 78 to 82; the script says 80 to 85).
- Passes: clearly an old woman now; neck and jowl skin detail; face width, jaw width and chin height are within about 3 % of frame A (my measurement on the comparison). So the method (preset blend plus terms, age k 0.8) stays; no change of route yet.
- Fails, in order of effect: (1) eyes are round, wide open, almost black, with red rims: startled and ill; (2) the worry brow is too strong and reads angry, and there are almost no brows; (3) skin colour is patchy: orange forehead, pink eye zone, grey nose, pink lips; (4) hair is mid grey and falls forward, not silver-white and brushed back; (5) sharp jowl corners and a dark crease under one jowl; (6) nose a little long and narrow.
- Decision: round 3 on R2A with these six points, a pupil-aligned side-by-side and overlay with frame A, a close face view at 0.5 m and a close hand and forearm view. The bruise waits for the approved face.
- Tool limits confirmed by the worker: no stoop control (animation later); no dark-strand control for hair; body texture 8 gives age creases on the arms.

## Star chat review: Maria outfit round 2 (2026-11-23, about 15:48 by the system clock)

Sheet `_local\characters\drafts\garments\Maria_outfit_check_v2.jpg`; close views `Maria_outfit_v2_rcuff.png` and `Maria_outfit_v2_vneck.png`. Fitted to the real body `export\MariaElder_body.fbx`. Helper notes: garments `NOTES.md`, section "Round 2".

- Verdict: it does not pass at 0.5 m. It is a placeholder at 2 m. The helper's own read says the same, and I agree.
- Passes: the colours agree with the script (dusty rose, cream, dark brown-black); the rib cuff and rib hem read as real rib at 0.5 m (the best part); the forearm moiré is gone; the collar has two points; the floral is faint but visible; the back view is clean.
- Fails that I see: (1) the shoulders and upper sleeves are balloons, and the cardigan reads short and wide, not "hip length, slightly loose"; (2) no real drape: no elbow folds, no hang from the shoulder, no seams; (3) the blouse is torn beside the placket, and white patches show through the cardigan hem; (4) the collar ends crumple and the collar does not sit on the neck; (5) blotchy knit patches on the upper sleeve and side; (6) the blouse is only a front panel, but the script says long sleeves under the cardigan and "cloth that folds when she sits and rocks"; (7) the trouser hem reads gathered at the ankle, not a straight hem.
- Cause: the "shell from body" method. It cannot make real folds, seams, a collar stand or a set-in sleeve.
- Decision: change the method for the cardigan and the blouse to flat pattern pieces, sewn and simulated with the Blender cloth sim on the real body (free; Marvelous Designer stays excluded). Keep the trousers and correct the hem. Keep the rib bands and the cylinder sleeve UV. First a proof of the cardigan only, then the blouse.
- Risk recorded: the garments are made in the A-pose, but Maria sits and rocks. A test in Unreal on the body in a seated pose (Cloth Asset, Outfit Asset, Wear) must come early. I order it from the editor worker after face round 3, with the current trousers as the test piece.
- Not decided by me: the bandage in Neda's sheet (team conflict 1; the working default is the subtle bruise).

## User feedback (2026-11-23, about 15:50 by the system clock), verbatim

"Don't try to be a 100% match to neda's references. Remember, the script dictates who they are. We definitely have the ability to take some creative freedoms but accuracy is imperative."

"Just letting you know I need an animation test with Maria by the end of the day to show my team. Is that possible?"

### Star chat: what follows (my interpretation)
- Neda's sheets are not a match target. The script decides who each character is. Creative freedom is permitted where the script is silent; accuracy to the script, the age, the background and real-world detail is not negotiable.
- Deadline today: an animation test of elderly Maria for the team. It gets priority over polish. Plan: prove the pipeline first (assemble the MetaHuman, hospital scene, seated motion, render a clip), then improve the face and render again if time remains. The clip is labelled work in progress. Clothes are placeholders today.

## User feedback (2026-11-23, about 15:52 by the system clock), verbatim

"Don't forget that injury/bandage"

### Star chat: what follows (my interpretation)
- The injury is part of elderly Maria and must be in the work, not left for later. Working default (script, and the user's decision of 2026-11-23): a subtle bruise on the back of the right wrist, half under the cardigan cuff; the bandage is the fallback. Orders: the editor worker adds the bruise for the animation test after the first clip; the garment helper keeps the right wrist half visible and makes a simple bandage mesh as a fallback asset. Which arm stays a team question (conflict 1).

## Star chat review: Maria elder face round 3, asset MariaElder_R3F (2026-11-23, about 15:58 by the system clock)

Sheet: `_local\characters\drafts\targets_round1\MariaElder_round2.jpg` (the worker kept the old file name; the content is round 3, asset `/Game/MetaHumans/Src/MariaElder_R3F`). I looked at the sheet and at `work\R3F_close_face.png` and `work\R3F_close_hand.png` at full size. Judged against the script target `Maria_Elderly.md` first; frame A second.

Verdict: the best face so far. Good enough for the work-in-progress animation test today. NOT approved as final at 0.5 m.

Passes (script target):
- Age reads 80 to 85 at 0.5 m (my own read, not only the worker's): jowls, nasolabial folds, crepey cheeks, neck cords, thin lips with downturned corners.
- Eyes small, hooded, dark brown. Face tone even.
- Hair colour silver-white.

Fails (script target), in order of how much they show on camera:
1. Tone seam at the jaw: face yellow-olive, neck, chest and arms peach-pink. A hard line. It is the first thing a viewer sees.
2. Hair shape: a bob that hangs forward over the temples and ears to the jaw. The target is short to the nape, swept back from the face, volume on top.
3. Dark smudge under the jaw (baked in the face texture). The nose reads grey beside the yellow cheeks.
4. Brows almost absent. Target: thin, sparse, grey, but visible.
5. Iris a little red and bright. Target: warm dark brown with a slight age haze.
6. Hands and wrist smooth and young beside the crepey forearm. No age spots, no veins. VP2 depends on the hands.
7. Lower face a little narrow at the jaw for "oval-to-round, fuller lower cheeks". Small. Not a blocker.
8. No age spots on the face (target: light age spots).

Decision:
- R3F is the asset for the animation test today.
- Today, only cheap corrections that show on camera, with a time limit: jaw tone seam (tint of the body skin material after assembly), hair swept back if a stock groom gives it, brows a step darker, iris less red. Clip v1 is not delayed for these.
- After the deadline: painted skin texture overrides (smudge, nose, hands with spots and veins, light age spots on the face), made with free tools.
- The injury stays in clip v2 (subtle bruise, back of the right wrist).

## Blocker for the animation test: Epic sign-in for the face rig (2026-11-23, 16:00 by the system clock)

- The MetaHuman auto-rig of `MariaElder_R3F` is a cloud service. It needs an Epic account sign-in. The editor opened a sign-in page in the default browser of the PC at 15:57 (04:57 UTC). I confirmed it in `Saved\Logs\WattleviewGrove.log`: "No existing persistent auth credentials", then "authorization_pending" each 10 seconds, then `can_build False`.
- Only the user can sign in. No session types a password. The log hides the link, so the sign-in is possible only on the PC.
- Without the rig there is no face rig: no blinks, no eye motion, no expression on the new face.
- Fallback in work (editor worker): clip v1 with the R3F preview actor, body skeleton and idle animation, no face animation. Step 1 (iris warm brown and less red, hair whiter) is saved on R3F.
- When the user has signed in: the worker requests the rig again if necessary, builds the Blueprint with the face rig and makes the clip with blinks and eye motion.

## Star chat decision: garment round 3 failed, new route for today (2026-11-23, 16:10 by the system clock)

- The sewn-pattern cardigan failed its stage gate. I looked at `_local\characters\drafts\garments\r3sim2_sheet.jpg`: the cardigan rides up to a crop top, with ruffles on the shoulders and the back. The helper stopped as ordered. No `Maria_outfit_check_v3.jpg`, no sewn blouse, no trouser hem fix, no bandage mesh.
- Decision for the deadline: the round 2 garments (script colours: dusty-rose cardigan, cream blouse, dark trousers) go on Maria in the animation test as skinned meshes (weights from the body, no cloth sim), in place of stock MetaHuman clothes. Order sent to the garment helper with a 40 minute limit: repair the torn blouse and the white hem patches, skin to the MetaHuman skeleton, pose test, FBX export to `_local\characters\export\garments\`, Unreal import steps in garments `NOTES.md`.
- I will compare the two in the render (own garments against stock clothes) and use the one that looks better at 1.5 m. The round 2 garments still fail at 0.5 m; they are placeholders.
- The sewn method retry (unpinned cuffs, start shape 25 mm out, sew with gravity off, stiffer bending, coarser mesh) comes after the deadline.

## Star chat review: animation test clip v1 (2026-11-23, 16:14 by the system clock)

File: `_local\characters\drafts\animtest\MariaElder_animtest_v1.mp4` (12 s, 1920x1080, 30 fps, H.264, 360 frames; I confirmed with ffprobe) and `MariaElder_animtest_v1_sheet.jpg`. I looked at the sheet and at two frames at full size (2 s medium, 9 s close).

Verdict: a technical proof only. Not good enough to show to the team. It proves that the new face (R3F) stands in the hospital room, plays the idle, keeps its hair and renders to video.

Passes:
- The face skin holds at 0.6 m in room light: wrinkles, folds, jowls and neck read as a real woman of 80 to 85.
- Hair renders after the level change. No T-pose. The jaw tone line is much less visible in this light.

Fails, worst first:
1. No face life: no blinks, no eye motion, no head turn. She looks down for 12 s and reads as asleep. Cause: no face rig (Epic sign-in, user).
2. Iris is now light orange-amber. Target: warm DARK brown. The step-1 change went too far.
3. A hard grey shadow blob from the hair sits on the wall beside her head. Flat light; the room reads as a game level.
4. Clothes: short pink T-shirt with ragged sleeve hems; shoulder skin shows through at the neckline; no long sleeves, so no cuff for the bruise.
5. Static camera. No depth.
6. Dark strands at the hair edge near the right ear.

Decision for clip v2 (order sent to the editor worker): darker iris; move her away from the wall, soft key light and fill, slow camera move, shallow depth of field; a slow head lift and turn on the body skeleton (works without the face rig); bruise on the right wrist with a hand shot at 0.5 m; the skinned round 2 garments when the garment helper delivers; the face rig at once when the user has signed in. Seated with rock is dropped for today unless time remains.

## Star chat review: skinned garments round 3b (2026-11-23, 16:17 by the system clock)

Files: `_local\characters\export\garments\Maria_{Trousers,Cardigan,Blouse}_skinned.fbx` plus 9 textures. Sheet: `_local\characters\drafts\garments\Maria_outfit_skinned_check.jpg`. I looked at the sheet and at two enlarged crops.

Verdict: usable for the animation test. The outfit reads as the script clothes (cream blouse with pointed collar, pink button cardigan with rib cuffs and hem, dark trousers) and follows the body in 3 poses without tears. Not final.

Fails against the script target:
1. A grey body patch shows at the trouser front below the cardigan hem.
2. Cardigan sleeves end at mid forearm. Script: to the wrist, half over the bruise.
3. Cardigan is baby pink. Script: dusty rose / mauve-pink.
4. Trousers end above the ankle. No slippers, bare feet.
5. Puffed shoulders; torn blouse edge beside the placket; collar floats a little.

Decision: the editor worker imports these files now for clip v2 (frame above the feet; tint the cardigan in the material). The garment helper does pass 3c (points 1 to 4, 25 minute limit, same file names). Points 5 and the slippers wait until after the deadline. No bandage today: the bruise is the working default.

## Star chat review: skinned garments pass 3c (2026-11-23, 16:27 by the system clock)

Sheet: `_local\characters\drafts\garments\Maria_outfit_skinned_check_3c.jpg` (I looked at it). Files: same names in `_local\characters\export\garments\`; 3b backups kept.

Verdict: a clear step. Close to the script outfit at 1.5 m, with one fault that must go before the team sees it.

Passes: cardigan is dusty mauve-pink with a knit read and rib cuffs and hem; sleeves reach the wrist, right cuff a little shorter for the bruise; trousers are straight and end at the ankle; no body shows at the trouser front.

Fails:
1. Dark holes in the blouse beside the lower cardigan buttons and at the blouse hem. They read as torn cloth. This is the worst fault.
2. Puffed shoulders and a bulge on the upper sleeve in the 3-4 view.
3. Bare feet (no slippers yet).

Decision: the editor worker reimports pass 3c now. The garment helper adds a cream liner under the blouse (body torso surface, offset 3 mm, blouse material, body weights), so that a hole shows cream cloth, not the body; 15 minute limit. Until then, frame the medium shot above the lower buttons. Shoulders and slippers wait until after the deadline.

## Star chat review: blouse liner pass 3d (2026-11-23, 16:31 by the system clock)

Sheet: `_local\characters\drafts\garments\Maria_outfit_skinned_check_3d.jpg` (I looked at it). New file: `export\garments\Maria_Blouse_skinned.fbx` (same name; 3c backup kept; 9,958 tris).

Verdict: pass for the animation test at 1.5 m. The dark holes are gone; they now show cream cloth. Finding of the helper: the dark was the trouser waist below the blouse, not the body.

Still visible on a close look: a jagged, lighter edge beside the lower cardigan buttons, and 2 small dark slivers at the button band. Not final at 0.5 m: the blouse needs a rebuild without the hidden-face cut. Puffed shoulders and bare feet stay open.

Decision: the editor worker reimports the blouse. The garment helper stops for today. Blouse rebuild, shoulders, slippers and the sewn cardigan wait until after the deadline.

## Star chat review: worker clip v2 (2026-11-23, 16:33 by the system clock)

File: `_local\characters\drafts\animtest\MariaElder_animtest_v2.mp4` (12 s, 1920x1080, 360 frames) and its sheet. I looked at the sheet. The worker made it before it read my v2 order. It adds a hand shot with the bruise; the wall shadow, T-shirt, amber iris and head-down pose are unchanged. Not shown to the user. Hand shot faults: too dark, hand in front of the grey shorts, hand tone red-orange against the face, bruise almost not visible. Pass: hand veins and wrinkles are good.

Decision: the clip that follows my order is named v3 (iris, stage and light, head turn, skinned garments 3c/3d, bruise shot corrected, face rig when the user has signed in).

## Star chat review: bruise at full size, clip v2 frame f_0299 (2026-11-23, 16:35 by the system clock)

The worker reported clip v2 as done (bruise map `/Game/_Local/Probe/T_BodyBC_WristR_H`, on a transient material only). I looked at the hand shot frame at full size. Pass: the bruise map works and the hand has veins and wrinkles. Fails: the bruise reads as a small dark red-brown spot with a hard core (scab or mole, about 2 cm), not a 2-day-old bruise; the arm is saturated red-orange; a pale line runs along the forearm; the shot frames the shorts.

Decision sent to the worker: v3 is the standing idle with head lift and turn (no seated rock today); bruise 4 to 5 cm, soft mottled edge, dull purple-blue centre, wider yellow-green halo, half below the right cardigan cuff; hand shot against the cardigan hem and trouser side with soft key; body tone to face tone. Epic code expired at 16:07: no new auto-rig request until the user is at the PC.

## Star chat decision: seated attempt stopped, one order for clip v3 (2026-11-23, 16:36 by the system clock)

The worker reported: seated rock failed (the Control Rig layer does not drive the transient body mesh); it named v2 as the clip for the team. I looked at the updated v2 sheet: wall shadow, T-shirt, amber iris, head-down pose and shorts in the hand shot are all still there. Cause: my orders were queued behind its long turn and it had not read them. They were all delivered at 16:35 (confirmed in its transcript).

Decision: v2 is not for the team. One consolidated order replaces the earlier ones: standing idle; 1 skinned garments, 2 stage and light, 3 iris, 4 head lift and turn (baked keys if the rig layer does not connect), 5 hand shot and bruise, 6 no Epic request until the user is at the PC. One test frame to me before the full render. Output `MariaElder_animtest_v3.mp4`.

## User feedback (2026-11-23, 16:37 by the system clock), verbatim

"Make sure the body proportions and everything is aligned. The neck and shoulders compare to the face and what not has to feel realistic. This is a time where we're trying to convey human emotions and the gravity of something like dementia. For students, it has to make sure that it is grounded and it looks right."

## Star chat review: proportions and posture, clip v2 frame f_0060 (2026-11-23, 16:41 by the system clock)

After the user feedback of 16:37 I looked at the medium frame at full size. Finding: an 80-year-old face on a body that stands like a young mannequin. Details: erect broad torso with a high round bust; straight arms held away from the body; the head only tilts down; neck pink-orange against a yellow-olive face with a tone step below the jaw; a wide lens at short distance enlarges the head against the shoulders; skin shows through the T-shirt neckline at both shoulders.

Decisions (no body mesh change today, because the garments are skinned to that mesh):
- Editor worker: elderly posture baked into the animation (rounded upper back, head carried forward, low rounded shoulders, arms close to the body, soft knees), subtle; measured proportions reported against ranges for a woman of 154 cm (stature / head height 6.7 to 7.2; shoulder joint distance / head breadth 2.1 to 2.5; neck breadth / head breadth 0.70 to 0.80); long lens from 2 m or more; one skin tone from face to neck to hands; front and side full-body proof frames to me before the render.
- Garment helper: pass 3e, cardigan and blouse shoulders and neck only (no puff, sloped shoulder line, collar flat, neckline closed), new file names `*_3e.fbx`, sheet `Maria_outfit_skinned_check_3e.jpg`. I decide on the reimport after I look at the sheet.
- After the deadline: review the body constraints themselves (shoulder breadth, bust height, neck) and rebuild the garments on the corrected body if the measured ratios are outside the ranges.

## User feedback (2026-11-23, 16:41 by the system clock), verbatim

"The body proportions should look realistic"

Star chat note: the user said this twice in 5 minutes. Posture alone is possibly not sufficient. I ordered a measurement of the exported body mesh (`_local\characters\export\MariaElder_body.fbx`) against ranges for a woman of about 80 and 154 cm, independent of the editor worker. If the body itself is outside the ranges, the body constraints change and the garments are rebuilt on the new body.

## Star chat review: body mesh measurement, garment pass 3e, editor block (16:48)

**Body mesh measured** (helper, Blender, `_local\characters\drafts\proportions\`: `measure_body.py`, `measurements.json`, `body_front.png`, `body_side.png`; I looked at both views).
- Girths match the constraints: chest 94.2, waist 82.4, hip 98.4 cm. Left and right are mirrored.
- Lengths (joint to joint): upper arm 24.0, forearm 21.8, thigh 38.3, calf 34.7 cm. Crotch height 69.4 cm (0.45 of 154). Bust point 107.0 cm (0.695 of 154). Shoulder joint distance 26.1 cm; widest shoulder breadth 42.2 cm (A-pose, deltoid included); hip breadth 37.3 cm.
- The helper's stature estimate of 146.8 cm is wrong: the body mesh ends at the neck base (125.3 cm), not at the chin. The neck belongs to the head mesh. Neck numbers and shoulder slope from this file are not valid.
- My reading: the length ratios and girths are inside real ranges for a plump woman of 154 cm. The body mesh is not the root fault. What reads young: a straight back and squared shoulders in the side view, a high full bust, smooth full limbs. Shoulder joint distance is on the narrow side (real about 28 cm), not broad; the broad look in clip v2 came from the wide lens, the T-shirt and the stance.
- **Decision:** no body constraint change today. The age must come from the baked posture, the clothes and the lens. The head against the shoulders (head height, head breadth, neck breadth) must be measured in the editor with the head on (order B to the worker). After the deadline: test a lower and smaller bust and slimmer limbs in the body constraints, then refit the garments. Conflict 5 (body fat) stays with the team.

**Garment pass 3e** (`Maria_Cardigan_skinned_3e.fbx`, sheet `drafts\garments\Maria_outfit_skinned_check_3e.jpg`; I looked at full size).
- Pass: shoulder slope (per side +1.6 cm over the body, was +4.9), button band intact.
- Fail: ragged white blouse faces along the cardigan opening (chest, lower buttons); sleeves and cardigan body merge into one wide mass in the rounded pose, so the figure reads broad and short; blouse collar stands off as a ring with a dark band at the back; sheet panels too small to judge cuffs.
- Order 3f sent to the garment helper: move the blouse cut 3 cm under the cardigan edge, taper sleeves and side ease, fit the collar to a neck stand-in, larger sheet. Limit 25 minutes.

**Editor block.** Crash 1 of 3 at 16:37 (synchronous FBX import). The editor came back without `-EnablePlugins=MetaHumanCharacter`, so `MariaElder_R3F`, the idle skeleton and the body texture do not load. The worker's close of the editor was refused by the permission system; I do not close it either (a refused call is not done another way). The garments are imported and saved under `/Game/_Local/Garments` (files on disk 16:41). The worker wrote `scripts\posture_bake.py` and a soft bruise map `drafts\test\T_BodyBC_WristR_S.png`; neither is tested. Clip v3 cannot start until the user closes the editor at the PC. The Epic sign-in also needs the user at the PC.

## Star chat review: garment pass 3f (16:58)

Sheet `drafts\garments\Maria_outfit_skinned_check_3f.jpg`, looked at full size. Files `Maria_Cardigan_skinned_3f.fbx`, `Maria_Blouse_skinned_3f.fbx`.
- Pass: silhouette in the rounded pose (sleeve and body separate; chest breadth +2.7 cm per side, was +6.1), cuff snug, cardigan back neckline.
- Fail, blocks the clip in a medium shot: ragged hole with black gaps in the blouse at the belly, between buttons 3 and 5. Smaller: torn piece at the right neckline, dark inside of the back collar, dark slits at pockets and side seams, faint knit ripples at the shoulder, cardigan back still boxy.
- Decision: blouse rebuild approved as pass 3g under new names (front panel not cut; current files stay as fallback). The "do not change existing files" rule was my working rule, not a user rule.
- Fallback for clip v3 if 3g fails: cardigan 3f plus blouse 3f, medium shot framed above button 3, hand shot against the cardigan hem and the trouser side.

## User message and star chat review: pass 3g, editor block (2026-11-23 17:15)

User, verbatim: "I am still away. What can you do to proceed"

Editor block, facts:
- The editor (PID 24404) runs without `-EnablePlugins=MetaHumanCharacter`. Clip v3 cannot start until the editor restarts with that flag.
- The worker's close of the editor (CloseMainWindow) was refused by the permission system. The deny list in `~/.claude/settings.json` has no rule for the close of a process, so the refusal came from a different part of the permission system (not identified).
- Star chat decision: I do not do a refused action for a worker by myself. The question "Do I close and restart the Unreal Editor myself?" is with the user. No second editor instance (it works around the refusal and puts two editors on one project).

Garment pass 3g, my review at full size: FAIL.
- The belly hole stays. The diagnostic render of the blouse alone shows the cause: a fold across the belly and a torn hem in the blouse shell itself.
- New fault: cream pieces of the blouse show through a hole at the cardigan back neckline.
- The collar edge is ragged in the close view. A dark notch stays at the neckline.
- Good: full front without a cut, inner collar stand has faces, weights complete.

Decisions:
- Pass 3h ordered (garment helper, 25-minute limit, new names): rebuild the lower front of the blouse as one smooth shell from the body and trouser surface, clean straight hem (untucked), back neck fixed, notch closed.
- Outfit for clip v3 until 3h passes: trousers (first import), cardigan 3f, blouse 3f, medium shot framed above button 3, hand shot against the cardigan hem and trouser side.
- Editor worker: import cardigan 3f and blouse 3f now (this works without the plugin); no new attempt to close the editor.
- Honest status: the clothes do not hold at 0.5 to 1 m. For today they are work in progress and the frame must hide the belly area.
- 17:16: editor worker imported `/Game/_Local/Garments/Maria_Cardigan_skinned_3f` and `Maria_Blouse_skinned_3f` (files confirmed on disk by the star chat). No crash (1/3 used). Not yet tested on Maria; that needs the restart.

## Star chat review: garment pass 3h (2026-11-23 17:27)

My review of `Maria_outfit_skinned_check_3h.jpg` at full size: FAIL.
- A smaller tear stays at the belly near button 4. The hem is wavy, not one clean edge.
- The collar edge is ragged. One blouse piece still shows at the cardigan back neckline.
- The cardigan itself still has dark slits at the pocket tops and at the hem ends.
- Cause (helper, confirmed by its raw shell renders): the blouse shell build makes the faults. Fit steps cannot repair them.

Decisions:
- No more patches on the old blouse shell. Passes 3g and 3h are not imported.
- New order to a fresh helper (Opus, medium): build a new blouse as clean geometry with its own UVs, only the parts that show with the cardigan on (collar, front strip between the cardigan edges with a hidden margin, clean hem). Name: pass 4a. Also close the cardigan slits and the back neck fault.
- Outfit for clip v3 until 4a passes my review: trousers (first import), cardigan 3f, blouse 3f, medium shot framed above button 3.

## User message: editor closed, restart done (2026-11-23 17:36)

User, verbatim: "I have closed unreal by saving the level as characters. You can start it again"

- The user closed the editor themself. New untracked file from the user: `Content/Characters.umap`. It is the user's file: no session overwrites, renames or deletes it. `git status --short` now shows ` M Config/DefaultEngine.ini` and `?? Content/Characters.umap`.
- Star chat started the editor at 17:36 (PID 19652) with `-EnablePlugins=MetaHumanCharacter -log` and the two renderer `-ini` overrides. The command line is confirmed.
- Go sent to the editor worker: load check, garments on Maria (trousers, cardigan 3f, blouse 3f), posture bake, wrist bruise, head/neck/shoulder measurement, then three proof frames for my review before any render. v3 work goes in a copy or new level under `/Game/_Local/AnimTest/`.
- Still open: Epic sign-in for the auto-rig (blinks, eye motion). It needs the user at the PC.

## User message: chat management rules (2026-11-23 17:38)

User, verbatim: "Dont forget to follow the studio max rules for chat management"

Star chat action: this chat (characters 2) auto-compacted, which is a handoff trigger in `C:\Users\Homie\Documents\Studio-Max\docs\HANDOFF.md`. Hand off to a new star chat (characters 3). State at handoff: editor PID 19652 runs with the MetaHumanCharacter plugin; editor worker has the go for clip v3 (proof frames first); blouse pass 4a helper at work; Epic sign-in still open.

Handoff done 17:40: new star chat is local_e8df006e-451f-4e8b-92e5-3ed823f497ed (characters 3, permission mode auto: the app refused bypassPermissions at start). Editor worker told to report there. Old chat characters 2 only relays the pass 4a hand-back.

## Star chat (characters 3) review: blouse pass 4a (2026-11-23 17:53)

Sheet `drafts\garments\Maria_outfit_skinned_check_4a.jpg` and the views `skin4a_neck_front.png`, `skin4a_neck_turn.png`, `skin4a_belly_tq.png` (I looked at them). Files `export\garments\Maria_Blouse_skinned_4a.fbx` and `T_Maria_Blouse4a_*.png`.

Verdict: the best blouse so far, with one fault that blocks it at 0.5 to 1 m.
- Pass: front panel and belly are clean (no hole, no tear), hem is one clean edge, placket and buttons, back neck, 30 degree head turn.
- Fail: the collar fall is ragged where it meets the cardigan at the shoulders, worst on the character's right. It reads as torn cloth and it is in the centre of a medium shot.
- Smaller: the collar is more round than pointed (script: pointed); a few stretched flower marks; the cardigan 3f still has knit ripples at the shoulder and small dark slits at the pocket tops.

Decisions:
- Pass 4b ordered (new Opus helper, medium effort, 20-minute limit, new names `*_4b`): collar fall only, so that it lies on the cardigan with 3 mm clearance.
- The editor worker keeps its order (proof frames with blouse 3f). The blouse swap (4b if it passes my review, otherwise 4a) goes into my corrections after the proof frames. One import, not two.
- Remote Control is on for this chat. The Epic sign-in question is with the user (asked 17:42).

## Star chat (characters 3) review: collar pass 4b (2026-11-23 17:59)

Views `drafts\garments\skin4b_neck_front.png`, `skin4b_neck_turn_charR.png`, `skin4b_shoulder_charR.png` (I looked at them). Files `export\garments\Maria_Blouse_skinned_4b.fbx`, `T_Maria_Blouse4b_*.png`. The helper's own verdict was FAIL (collar goes under the cardigan band, not over it).

My verdict: pass for the animation test at about 1 m, not final at 0.5 m.
- Pass: the torn cream flaps on both shoulders are gone. In the front view the collar reads as a collar worn inside the cardigan neckline, which is a real way to wear it. Front panel, belly and hem stay clean.
- Fail in close views: the cardigan band cuts the collar fall on a wavy line at the shoulders; a short ragged step shows at the character's right in the turned view. The collar is still more round than pointed. The cardigan 3f has knit ripples at the shoulder (texture shear).

Decisions:
- Blouse 4b is the blouse for clip v3. Order sent to the editor worker at 17:59: deferred import of 4b, attach in place of 3f, keep 3f as fallback. The medium shot can now show the figure down to the cardigan hem.
- No more blouse passes today. After the deadline: collar fall as its own surface over the cardigan band (or lower the band 1 cm at the shoulders), pointed collar, cardigan knit shear, pocket slits.
- The old chat characters 2 relayed the pass 4a hand-back. The app refused to archive it (Remote Control still connected); not retried.

## Star chat (characters 3) review: v3 proof frames (2026-11-23 18:12)

Files `_local\characters\drafts\animtest\v3_proof_front.png`, `v3_proof_side.png`, `v3_proof_medium.png` (written 18:11; I looked at each at full size). The worker had not yet read my 17:59 order.

Verdict: FAIL as proof; the base is good.
- Pass: the face (age, wrinkles, sad calm), dark iris, head size against the shoulders, head carried forward, soft knees, long lens.
- Fail 1: no clothes; the body stands in grey underwear.
- Fail 2: no hair (the worker knows).
- Fail 3, front: feet too far apart, arms away from the body with elbows out. It reads as a "ready" pose.
- Fail 4, side: the trunk leans from the hips with the pelvis back (athletic). An old posture has the pelvis tucked under and the curve in the upper back.
- Fail 5: body skin is pink-orange and smooth against a yellow-olive face; step at the base of the neck.
- Fail 6: a figure-shaped shadow at the left edge of the front frame; side frame dark and off-centre. Gaze down and to the side.

Decisions:
- Corrections 1 to 9 sent to the editor worker at 18:13; new files `v3b_proof_*.png`; time box 18:40; then stop for my review. No render before my go.
- No answer yet on the Epic sign-in: clip v3 is planned without blinks.

## User messages typed in the editor worker chat (2026-11-23), recorded by the star chat (characters 3) at 2026-11-23 18:20

The user typed these four messages in the worker chat on 2026-11-23. Verbatim:

> Give me an update. How's it going

> I can see her neck and the bones or the muscle structure around her neck to shoulders is just not coming across properly. Make sure you get that right

> Look at references for actual human proportions and how actually well-proportionate humans are at that age and everything, and just make sure you match that

> You can clearly see the hump on her nape and just overall horribly, poorly, disproportionate jaw to neck ratio, and whatever is going on with her muscles from her neck to the shoulder, it just looks horrible. Just make sure you fix all of that

### Star chat decisions after these messages (18:21)

- Order of work: 1 garments, 2 hair, 3 the 9 corrections from 18:13, 4 new proof frames `v3b_proof_*.png`. Clothes and hair cover the nape and the neck-to-shoulder zone, so they come first.
- Garment fault: Leader Pose skins with LeaderCS x inv(FollowerRefCS). The garment meshes came through Blender; their ref-pose bone frames differ from the R3 body. Result: collapsed garment. Fix ordered: a garment-specific bake (G_CS = B_CS x inv(B_refCS) x G_refCS) played on each garment actor, Leader Pose off. Single-frame test first, time box 18:55.
- Hair fault: it is not the Epic sign-in. The documented hair method applies (first groom assembly of an editor session). If hair stays absent, an editor restart is necessary, and that decision is with the user. The worker does not close the editor.
- Neck and nape: bake only, spread the forward angle over spine_04, spine_05, neck_01, neck_02 so that no joint makes a kink at C7. No change of the body mesh. Maximum 10 minutes.
- Hard stop 19:30 for the worker report. No clip render before the star chat approves the proof frames.
- Skin tone step (face olive, body pink) stays open; it needs painted skin overrides, after the deadline.
- Fallback for the deadline: `MariaElder_animtest_v2.mp4` (hair, placeholder top, old posture).

## User message typed in the editor worker chat, relayed by the worker (2026-11-23, about 18:18; recorded 2026-11-23 18:21)

Verbatim as the worker relayed it:

> Compared to her jaw, I feel like her neck is too thin and too wrinkly and whatever that muscle behind your neck is that connects to the shoulders is also feeling a bit of check all of that and fix that

### Star chat decisions (18:28)

- The user's words replace the star chat's own read of the neck. Approved for v3d: thicker neck by bone-scale bake (no mesh change), softer and less steep trapezius line, less neck wrinkle by transient MID if a parameter exists. Limit 15 minutes, then a front and a true side neck capture for the star chat.
- After the neck: garments (measure ref transforms and bounds, then the garment-specific bake, one-frame result by 19:10), then hair, then the `v3b_proof_*.png` frames. Hard stop 19:30.

## Star chat (characters 3) review: v3b proof frames (2026-11-23 18:23)

Verdict: FAIL as proof. Files: `_local/characters/drafts/animtest/v3b_proof_front.png`, `_side.png`, `_medium.png` (18:22).

- Pass: gaze at the camera (medium), narrower stance, head size, face.
- Fail: no clothes, no hair; hands hang in front of the groin; too much crouch; new pale skin patch with sharp edges on shoulders and upper chest; collapsed garment slivers visible behind arms and legs; cast shadow figure on the left wall; side frame background black; iris reads black.
- Sent to the worker with the corrections. Next frames: `v3d_proof_*.png`. Hard stop for the worker report: 19:30.

## Star chat (characters 3) decisions after the worker v3b report (2026-11-23 18:26)

- Neck: the worker reports that bone scale (v3d, neck 1.08 and 1.06) did not fix "too thin and too wrinkly"; the wrinkles are in the texture and the MIDs have no parameter. Decision: no mesh or texture edit today. The collar, cardigan and hair must cover the zone for the team clip. The real neck fix (neck girth on a copy of the character, painted skin override for the wrinkles and the tone seam) is the first task after the deadline. The user must be told.
- Clothes: the worker's cause ("skin or bone-index mismatch") is not accepted without a measure. Lead hypothesis: scale mismatch in the garment ref pose from the Blender export (slivers along the bone lines). Ordered: print ref transforms with scale, then the garment-specific bake or a faster safe fix, one-frame result by 19:10. Blouse 4b material does not compile on M_GarmentTex; use MI_Maria_Blouse or blouse 3f today.
- Hair: run the documented method once, maximum 15 minutes. If it fails, an editor restart is necessary; the user decides that.
- Frame corrections: feet on the floor, remove the body tint and the pale shoulder patch, grey backdrop in the side frame, eyes at the camera, iris dark brown, bruise visible.
- Next files: `v3d_proof_*.png`. Hard stop 19:30.

## Star chat (characters 3) review: v3d proof frames and garment cause (2026-11-23 18:39)

Files: `_local/characters/drafts/animtest/v3d_proof_front.png`, `v3d_proof_side.png`, `v3d_proof_medium.png` (18:34). Verdict: NOT approved, no clip render.

- Pass: hands beside the thighs (front), grey backdrop front and side, no wall shadow, pale shoulder patch gone in front light, iris brown.
- Fail: no clothes; no hair; feet below the floor plane; medium frame cuts the top of the head; head down and aside, lids half closed, gaze low; side view hands forward of the thighs and slight forward lean; small dark dashes on the chest centre; neck still thin and wrinkled (user's words stand; real fix after the deadline).
- Worker result (NOTES.md 18:36): garment bake evaluates exactly but the garments stay broken, also at their own ref pose. Normal-mask change on the neck gave no visible change (wrinkles are in the baked albedo/cavity). Hair not tried.
- Star chat reading of the worker's `stepa.txt` (hypothesis, not proven): the three garment meshes have a ref pose with the arms DOWN (hand_l 17.5, 17.4, 69.0) while the Body ref is the A-pose (hand_l 38.6, 12.1, 82.8) and the cardigan vertices are 81 cm wide (A-pose sleeves). So the FBX files were exported from a posed armature; ref pose and vertices do not agree. Direction: check in Blender, export with the armature at rest, import by the deferred path under new names (`_5a`), then plain Leader Pose.
- Hair: one try allowed (max 12 min) because the R3 assembly of this editor session had no groom; if it fails, hair needs an editor restart, which is the user's decision.
- Time boxes: cardigan one-frame result `g5_test_front.png` by 19:15; if correct, all garments and `v3e_proof_*.png` by 19:40; if not, stop and the star chat decides what goes to the user (fallback: `MariaElder_animtest_v2.mp4` plus the v3 stills as work in progress).

## Star chat (characters 3): garment cause narrowed to skin weights (2026-11-23 18:47)

- Worker reports after the v3d review: feet fixed for the shot (R3 actor raised 6 cm, transient), new hand frame, hair not tried. The worker refused my hair order correctly: the groom step changes the character asset in `Content/MetaHumans/Src`, which is forbidden. My correction: hair only on a duplicate under `/Game/_Local/`, one try, else hair needs an editor restart (the user's decision).
- My posed-armature reading of the garment fault is withdrawn. Evidence (worker scratchpad v3, g5_*): the cardigan asset alone at its ref pose is an intact cardigan; its ref joints equal the Body ref in position and rotation (max 0.14 deg, 342 bones). Under Leader Pose on the animated driver the cardigan alone still collapses to an X shape (`g5_lp_alone.png`), while the Body under the same leader is correct.
- Reading (star chat, not yet proven): same leader, same ref pose, different result, so the difference is the vertex-to-bone binding (skin weights) of the imported garments. No garment from this FBX path has followed a pose correctly yet; the v2 clip used a different placeholder mesh.
- Running now: worker tests in the editor (leader ladder, time box 19:15); a Sonnet helper measures the weights in the three garment FBX files in Blender (read only, output in the star chat scratchpad `fbxcheck`).
- Decision for the deadline: if no correct cardigan frame by 19:15, garments stop for today and the user gets clip v2 plus the best v3 stills as work in progress, stated plainly.

## Star chat (characters 3): garment files are good, fault is in Unreal (2026-11-23 18:58)

Correction of the 18:47 entry: "skin weights wrong in the garment files" is WRONG. Two independent Blender measures (Sonnet helper, results in the star chat scratchpad `fbxcheck\`; worker `g6_bw.txt`) show the three FBX are sound: every vertex weight sum 1.0, 0 vertices without a group, all groups are bone names, left/right clean, rotate upperarm_l moves only the left sleeve, rest joints equal the Body ref. No re-export for weights.

Worker tests since 18:47 (NOTES.md g5/g6):
- Cardigan correct at its own ref pose and with a second cardigan as leader.
- Cardigan collapses with ANY Body-mesh leader (AnimDriver at f150, and a clean Body actor at ref pose), with a new import on the plugin skeleton (5a, not saved), and with its own animation bound in LS_V3Proof without Leader Pose.
- No mesh deformer. Bone index order equal. Only 3 bones were compared in the collapsed states.

Star chat reading (not proven): the renderer gets transforms that are not the garment ref for bones nobody compared, most likely twist and corrective bones that the Body leader does not fill. The cardigan sleeve is 0.74 on lowerarm_twist_01.

Orders sent 18:54 and 18:58: (T1) read all 342 bones on the leader and on the bound garment; (T2) force LOD 0 on the leader, ignore leader LOD on the follower; (T3) one-bone test animation on the cardigan alone to split "Unreal weights wrong" from "transforms wrong"; work-round = bake garment animation with all 342 bones keyed. No new import without the star chat (crash count 1 of 3).

Deadline decision: the garment work goes on to 20:15 at the latest. The user gets clip v2 as the interim result at about 19:15, stated as work in progress with its known faults. Clip v3 follows only if a correct cardigan frame exists.

## Star chat (characters 3): garment root cause found, bone scale 100 (2026-11-23 18:59)

Worker measure (scratchpad v3 `g7_meas.txt`, all 342 bones, component space, cardigan leader against Body leader): location max 0.0001 cm, rotation max 0.14 deg, scale difference 171.5. Every garment bone below the root has local scale 100; the Body bones have scale 1. So the skin matrix under a Body pose has scale 0.01 and the garment shrinks into its bones. This is the "collapse". The earlier "all scales 1.000" read was a read through a Body leader, so it showed the Body values. The star chat readings "unfilled twist bones" and "Unreal weights wrong" are withdrawn.

Fix A (Unreal side, approved 19:01): duplicate under /Game/_Local/Garments, SkeletonModifier, local translation x100 and scale 1 for each bone, vertices unchanged. `Maria_Cardigan_skinned_7b` reads correct joints (pelvis 0/2.0/77.4, upperarm_l 13.0/-2.0/115.0) and scale 1. `_7a` is a failed try and `_5a` a test import; neither is saved.
Fix B (Blender re-export with bone scale 1, new names, deferred import) has the star chat go only if A gives no correct frame by 19:25.

Clip v2 was sent to the user at 18:59 as the interim result, with its known faults named.
Time boxes: correct cardigan frame on the posed body by 19:25, all garments and v3e proofs by 19:55, hard limit 20:15.

## Star chat (characters 3): cardigan fit accepted on the posed body (2026-11-23 19:02)

I looked at `_local\characters\drafts\animtest\g5_test_front.png` and `g5_test_side.png` at full size. Fixed mesh `/Game/_Local/Garments/Maria_Cardigan_skinned_7b` (saved 19:00), Leader Pose to AnimDriver, frame 150. The cardigan follows the body and the arms. Fix A is the method; fix B is not necessary.

Faults that stay: the cardigan renders patchy grey (script: dusty rose; material fault); no trousers, no blouse, no hair; side view has the hands in front of the thighs and the trunk forward; the cardigan back stands off the body (not corrected today).
Orders to the worker (19:04): same scale fix for trousers and blouse; garments must show script colours (plain material permitted, 10 minute box); posture correction only if under 10 minutes; then v3e proofs and wait for my go. Proofs by 19:55, hard limit 20:15.

## Star chat (characters 3): all three garments fit on the posed body (2026-11-23 19:04)

I looked at `_local\characters\drafts\animtest\g7_all_front.png` and `g7_all_side.png` at full size. Blouse and trousers had the same bone scale 100; fixed meshes `Maria_Blouse_skinned_7b` and `Maria_Trousers_skinned_7b` are saved in /Game/_Local/Garments. Cardigan, blouse and trousers follow the body at frame 150.

Faults that stay: all garments read grey with patches (my reading: the material instances show default textures); no hair; side view hands in front of the thighs; cardigan stands off the back and hangs open.
Decisions: go for the _7b meshes in LS_V3Proof; plain material with the base colour textures, or flat script colours as the fallback; then v3e proofs. Note: the clock times in my 19:04 and 19:05 entries were estimates and ran about 3 minutes fast; this heading is from `date`.

## Star chat (characters 3): script colours on the garments (2026-11-23 19:05)

I looked at `_local\characters\drafts\animtest\g8_plain_front.png` at full size and sent it to the user as work in progress. The fault was the parent material `M_GarmentTex`; the textures are sound. New plain material `M_GarmentPlain` with `MI_Cardigan_Plain`, `MI_Blouse4b_Plain`, `MI_Trousers_Plain` (saved, /Game/_Local/Garments/Mat). The outfit reads as the script clothes: rose cardigan, cream blouse, dark trousers.

Faults that stay (not for today): the cardigan reads a little mauve; lumps on the cardigan shoulders and a wavy left front edge; a skin gap below the blouse collar; no hair; bare feet. Next: posture (10 minute box), v3e proofs, my go, clip v3.

## Star chat (characters 3): v3e proofs approved as work in progress, go for clip v3 (2026-11-23 19:08)

I looked at `v3e_proof_front/side/medium/hand.png` in `_local\characters\drafts\animtest\` at full size.
- Whole figure, front: believable elderly stance, feet on the floor, script clothes in script colours. Medium: whole head with headroom, face believable, gaze down with low lids (reads withdrawn; kept).
- Faults that stay: no hair (largest fault; needs an editor restart, the user's decision, not answered); side view has a forward trunk, hands in front of the thighs and a dark hole in the cardigan back near the elbow; lumps on the cardigan shoulders and sleeves; ripples on the left cardigan front; skin gap below the blouse collar; sleeves end above the wrist; no bruise; a white strip at the cardigan hem corner; bare feet.
- Decision: render clip v3 now from front, medium and hand shots, no pure side shot. After the clip: bruise (10 minute box, no risky import), hem strip. Hard limit 20:15.

## Star chat (characters 3): clip v3 as it is, posture re-bake after the clip (2026-11-23 19:11)

The worker reported: the posture is not fixed in the v3e proofs (the v3d bake data is not on disk; a safe re-bake takes 20 to 30 minutes). Hands are in front of the thighs, palms forward, fingers spread; the trunk leans forward in the side view. The worker also warned that hand_r at frame 30 equals frame 150, so the idle motion must be checked in the clip.
- Decision: render clip v3 as it is, now (front, medium, hands; no side shot), with a motion check on two frames 3 s apart.
- After the clip is on disk: posture re-bake as v3e (30 minute box, pose only, no body mesh change), then proof frames. The posture goes before the bruise, because the user's feedback is about the whole figure. A second clip only after I look at the new proofs. Hard limit 20:15.

## Star chat (characters 3): clip v3 looked at and sent to the user as work in progress (2026-11-23 19:16)

The worker rendered `MariaElder_animtest_v3.mp4` (12 s, 1920x1080, 30 fps, 360 frames) and its contact sheet at 19:15. I looked at the sheet and at frame 200 at full size.
- Motion check (SSIM between frames about 3 s apart): front 0.9916, medium 0.9918, hands 0.99994. The body moves a little in the front and medium shots. The hand shot is almost still.
- Decision: I cut the hand shot (hands in front of the thighs, palms forward, spread fingers; it reads wrong). The cut is `MariaElder_animtest_v3_team.mp4` (9 s, frames 0 to 269, made with ffmpeg from `frames_v3`). No black or frozen frames. Sent to the user with `SendUserFile` as work in progress.
- Faults at full size in the medium shot: no hair; lumpy cardigan sleeves (the upper arm reads too thick); a ragged ridge on the left cardigan front; the blouse collar stands like a cup with a skin gap below it; the cardigan colour is a little mauve. The face reads well.
- The worker now does the posture re-bake (v3e, stop at 19:50). A second clip only after I look at the new proofs.

## Star chat (characters 3): motion in clip v3 is too small, re-bake with head keys ordered (2026-11-23 19:17)

The worker reported: the motion in clip v3 is about 4 % of the motion in v2; only breathing shows. Cause: `LS_V3Proof` plays the v3d bake, and v3d was baked with head=False, so there are no head keys.
- Decision: the re-bake (new name v3e, pose only) is the main job now: head keys back, hands beside the thigh seam with relaxed fingers, trunk upright if it fits in the same bake. Proof frames at two times 3 s apart. Stop at 19:50. The bruise comes after that, if time is left.
- The user has the 9 s cut of v3. The user does not know yet that v2 has more motion than v3; I tell the user in this turn.

## Star chat (characters 3): bruise and hem stopped, re-bake order received by the worker (2026-11-23 19:20)

Worker report 19:20 (not verified by me; I did not look at the bruise or hem frames):
- Bruise: `T_BodyBC_WristR_S` is already on the R3 Body material, but no mark shows on the right wrist, with or without the sleeves. Probable cause: the painted UV spot (0.266, 0.385) is not on the visible wrist, or the mark is too faint. `T_BodyBC_WristR_H` makes the whole body dark brown; set back to S. Next step for later: a diagnostic map on the right forearm UV, then paint the bruise again. Frames: `v3e_bruise_*.png`.
- Hem strip: not a material slot fault. It is a texture or UV-seam patch in the cardigan base colour. Frames: `v3e_hem_a/b.png`. Not for today.
- The worker's transcript shows that my two later messages arrived at 19:20 (clip as it is; re-bake with head keys first). The re-bake starts now; stop at 19:50.

## User feedback on clip v3, verbatim (2026-11-23 19:31)

> Her body proportions are completely shit. What is that between her neck and shoulders? Her fingers arms etc are so off. Did you even compare it with a realistic human body? Clothing is all off and clipping. What about the hair?

Star chat note (my reading, not the user's words): the user rejects clip v3. I passed it as work in progress and sent it; that was a wrong call. The faults the user names are the ones I listed as "faults that stay" (shoulder and neck area, thick lumpy arms, spread fingers, clipping clothes, no hair). The real neck fix, the body review against real proportions and the garment refit were set for after the deadline. That priority was wrong: the user's earlier feedback (neck, shoulders, proportions against real humans of that age) came first.

## User feedback on the clips, verbatim (2026-11-23 19:32)

> Also the clips have to be animated, not just stills compiled

Star chat note (my reading): clip v3 shows only breathing, because the v3d bake has no head keys. The user reads it as stills. A clip for the user must show clear body motion (head, weight shift, arms, hands), played from a real animation.

## Star notes after the rejection (2026-11-23 19:35)

- 19:32 order to the worker: clip path stopped. No new clip and no posture bake until the figure passes a measure check against real proportions (woman of 80+). Steps: REBUILD.md complete; measures in cm; diagnostic frames (body with blouse and trousers only, then all garments; front and side); cause for each fault; no fix before the star chat decides.
- Star look at `v3e_v3f_t085_front.png` and `v3e_v3f_t085_side.png` (bake v3f, head level): NOT acceptable. Side: the trunk leans forward about 20 degrees with the bottom out; the cardigan back stands off like a bag; a white hole shows in the cardigan below the arm; the arms hang behind the trunk and the hands come forward. Front: cardigan lumps on both shoulders, a ragged left front edge, the blouse collar stands away from the neck and makes the wrong shape between neck and shoulders; arms hang away from the body with the palms back; fingers spread; bald; bare feet. Pixel reading of this frame: about 7.1 head heights tall and about 2.0 head heights across the shoulders with the cardigan, so the main faults are probably posture, arm pose and garment fit, not the skeleton lengths. Not verified; the worker's measures decide.
- The worker also reported a Sequencer fault: `set_frame` in a later call changes the time but not the pose, so clip v3 can be a static pose. This agrees with the user's words "stills compiled".
- Handoff: `start_session` for "characters 4" was refused (the user works over Remote Control). Not tried again another way. Characters 3 stays the live chat. Handoff text saved: `_local\characters\drafts\animtest\HANDOFF_characters4.md`.
- 19:36 star: worker reports REBUILD.md complete ("CURRENT STATE 19:45" part; I read it; the editor level is `/Temp/Untitled_1`, not the user level). Scripts saved in `_local/characters/scripts/v3_scratch/`. The worker now measures (step 2). TMP_G7 garment actors were gone at 19:40; no other session drives the editor (checked the session list); the worker spawns them again. An Unreal close for the hair comes only after the measure report.

## Diagnosis of the rejected figure and the fix order (2026-11-23 19:50)

Worker measures (frame 150, bake v3f; report `_local\characters\drafts\animtest\maria_v3_diagnosis.md`; frames `diag_v3f_upper.png`, `diag_v3f_full.png`; star looked at both):
- Stature 153.6 cm, head 21.8 cm, 7.05 heads tall. My 8.5-heads reading was wrong (lens and bald head).
- Shoulders: skin 39.8 cm at the top (target 34-35). Cause: the bake moves each upper arm out by 2.7 cm (translation x1.2).
- Neck: no neck column shows. Causes: head 19 deg forward on the neck, bake neck scale x1.145, then the blouse collar (17 cm wide ring) and the cardigan neckline (25 cm wide).
- Posture: trunk 7.5 deg forward, knees 23 and 18 deg, wrists 14-15 cm in front of the hip line.
- Garments: built on a stand-in body (`Body_Standin_154`), not on the R3 body. The blouse shows only the collar and a flat front panel; the rest is inside the skin. The cardigan has a back hump, lumps and holes; its sleeve is inside the skin at the rest pose. The trouser waist sits near the bust.
- The body mesh at its rest pose is near the real values. The faults come from the bake, the pose and the garments.

Star decision (fix order):
1. Pose: new bake v3g from the unmodified source idle, with no shoulder and no neck scale, trunk 2-4 deg, head max 8 deg forward with a level face, knees about 5 deg, arms along the trunk, feet flat. Proof with body and trousers only. (Ordered from the worker 19:52.)
2. Garments: reject all three meshes. Rebuild from the true R3 body surface in Blender (a helper), with skin weights from the body. The worker checks and exports the R3 body first. The worker also lists stock MetaHuman clothing in UE 5.7 (read only).
3. Hair: needs an Unreal restart (the user decides). After the measures and exports that need the open editor.
4. Animation: only after 1-3; the clip method must prove motion with bone probes before a render.
- 19:55 star: worker addendum. Clip v3 was STATIC (frame difference is render noise only); the user was right ("stills compiled"). Proven capture method: `use_seq` + `set_frame` in one call, shoot in the next. The idle itself moves little (head 2 cm, hands up to 4.9 cm in 13 s), so a clip needs a source with more motion; the worker lists the animations on disk (item D). Cardigan side hole = skin weights; shoulder lumps and bag back = garment mesh (present at rest). v3g targets corrected (head angle relative to the ref pose; arm 6-10 deg from the trunk). The editor stays open until A, B, C, D are done.

## User order, verbatim (2026-11-23 19:59)

"Fix it all"

Star reading: the user wants every named fault fixed: body proportions, neck to shoulders, arms and fingers, clothing fit and clipping, hair, and real animation. The fix order of the diagnosis entry stands. Closing Unreal (hair) and the Epic sign-in (blinks) stay the user's own acts; the star chat tells the user when.

## Star notes (2026-11-23 20:04)

- `start_session` for characters 4 was refused again (the user works over Remote Control). Not retried. Characters 3 stays the live chat. The handoff text is current in `_local\characters\drafts\animtest\HANDOFF_characters4.md` (rewritten about 20:05).
- Started two helpers (Opus, medium): (1) garment rebuild in Blender on Maria's true body, output under `_local\characters\garments\v8\`, `_local\characters\scripts\garments\v8\`, FBX under `_local\characters\export\garments\v8\`; (2) anthropometry and posture values for women of 80+ to `_local\characters\targets\anthropometry_female_80plus.md`.
- Star decision: all three old garment meshes are rejected. The cardigan is on in every current shot, so the blouse is built only as the visible under-cardigan part (collar, front in the V, cuffs if they look right). A full blouse is a later job.

## Pass limits for the figure (2026-11-23 20:17)

Source: `_local\characters\targets\anthropometry_female_80plus.md` (reference helper; 45 values read in sources, 38 are estimates: head, neck, hand, bideltoid and most posture values have no 80+ source that could be reached; PMC, Springer, PubMed were blocked). Star decision: these are the pass limits for elderly Maria (stature 153 to 155 cm).
- Heads tall 7.0 to 7.4; head height 20.5 to 22.0 cm (estimate).
- Skin width at the shoulder top 34 to 37; over the deltoids 37 to 41; widest clothed width max 2.0 head heights. Biacromial bone breadth 34.8 (31.5 to 37.9, NHANES III, read).
- Neck: skin width 10 to 13 at mid neck; a neck column must show below the jaw in the front view (min about 4 cm).
- Upper arm 32 to 38; hand 16.5 to 17.5 (estimate; the body has 16.2: accepted, no change of the body mesh for 0.3 cm).
- Posture: knees 0 to 10 deg; elbows 10 to 20 deg; wrists 0 to 5 cm in front of the hip line; trunk lean 2 to 8 deg (order to the worker: not more than the source, 4.4); forward head is real at this age (craniovertebral angle 36 to 46 deg, read in an abstract), so the head stays a little forward but the neck must show.
- Italian women of 80 to 84 have a mean stature of 149.3 cm (ILSA, p5 138, p95 160): Maria at 154 is inside the range.
Outside the limits now: frame 150 of v3f (shoulders 39.8 / 42.0, neck 19.6 to 27, knees 22.7 / 18.1, elbows 33, wrists 14 to 15 forward); ref pose head height 22.9 (the bake head x0.94 corrects it).

## Star judgement of pose v3g (2026-11-23 20:21)

Worker reported item A done: `/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3g` (391 frames, 13 s). Numbers at frame 150: skin width at the shoulder top 34.1 to 35.8 (was 39.8), deltoids 37.1 (was 42.0), trunk 3.5 deg, head on neck 5.3 deg, knees 5.0 / 5.0, elbow 12, wrist 3.0 cm in front of the hip line, stature 153.3, head about 21. Motion probe: head 9.6 and 18.6 deg between 2, 6 and 11 s. Frames copied to `_local\characters\drafts\animtest\v3g_sheet_full.png` and `v3g_sheet_upper.png`.
Star look at full size: a real step (neck column shows, shoulders and head size are right), but NOT passed by eye. Faults: (1) stance too wide, ankle centres about 38 cm apart (target 18 to 22); (2) the hands are hidden behind the hips and inside the old trousers, forearms go inward (target: palms at the side of the thighs, visible from the front, min 1 cm skin clearance in all frames); (3) a sharp corner at the nape in the side view (cause to find: pose or face/body seam); (4) skin tone step between the pale head and the orange-pink body at the neck base. Ordered: after item B, bake `..._v3h` with 1 to 3 corrected and proofs with Body + Face only (front, side, back, three-quarter, hands close, nape close); item E = tune the transient Body MID so that no tone step shows. Nothing sent to the user as a result; the rule stands.

## Worker items B and C done (2026-11-23 20:24)

Worker report (data, not checked by the star chat in the editor):
- B: the R3 body is the same mesh as `_local\characters\export\MariaElder_body.fbx` (vertex difference max 0.009 mm, all 342 bones match). No `MariaElder_R3_body.fbx` was written. The garment helper's input is thus final.
- C: UE 5.7 has no stock cardigan, blouse, shirt or trousers. The only stock garment is the T-shirt and shorts set `OA_DefaultGarment`. The engine has Outfit Asset templates (`MakeResizableOutfitTemplate`) that can resize a custom garment to a MetaHuman body. The project has plain skeletal meshes under `Characters/Outfit` and `MetaHumans/Maria/Clothing/Maria_Outfits`.
Star decision: stay on the skinned garments built on Maria's true body (v8). The resizable Outfit Asset route stays on the later list (it helps when the same garments must fit David, Enzo or Maria at 40; Chaos cloth cost on PICO must be checked first).
Open with the worker: v3h (stance, hands, nape), D (animation list), E (skin tone step). The 20:21 order was queued; no confirmation yet.

## Star look at garments v8, first sheet (2026-11-23 20:48)

Helper's interim sheet `_local\characters\garments\v8\contact_sheet.png` (20:47), not a final report. Star look at full size: NOT passed.
- Trousers: on the right way (natural waist, straight leg). Faults: body shape shows at the front crotch, legs cross (23 / 16 verts), 134 to 183 verts inside the body, a dark band from the calf down, hem on the floor.
- Cardigan: reads as a tight stretch top. Crease under the bust, hem at the waist with steps and ragged parts, boat neckline from shoulder tip to shoulder tip, wavy cuff edge, 655 to 707 verts inside the body with the arms down, 672 verts through the trousers.
- Blouse part: torn edges, a slit, surface fight. Rejected as built.
Star decisions sent to the helper: add a cloth simulation drape step (fallback: convex-fill shell after 2 failed tries); cardigan hem level at hip height with a rib band; neckline at the neck base with a clean V band; sleeve ease and clean rib cuff; blouse part rebuilt as a clean front panel with round neck, placket and two flat collar leaves; matte render material. No FBX export of the 20:47 state.

## Star look at pose v3h and decisions (2026-11-23 20:58)

Looked at full size: `_local\characters\drafts\animtest\v3h_f150_sheet4.png`, `v3h_f150_nape.png`, `v3h_f150_hands.png`, `E_skin_neck_front_before_after.jpg`. Numbers: `v3h_metrics.txt`.

- PASS (my look): stance and feet (ankles 20.0 cm, toe-out 8/8 deg), knees, trunk, nape (smooth curve, the cause was the pose), skin tone at the neck base (item E, transient Body MID, values in REBUILD.md step 3), hands and fingers. Worker items A, B, C, D, E accepted.
- FAULT: the arms look held out in the front view (hands 11-14 cm out from the thighs, upper arm 17.5/15.8 deg to the trunk).
- Decision, conflict 1: a natural hang has priority over skin clearance. New bake `RT_AS_RelaxedIdle_R3_v3i` = v3h with only the arms changed: upper arm to trunk 11-13 deg, arm a little forward so that the forearm passes in front of the widest hip point, wrist 4-7 cm in front of the hip line (limit relaxed from 0-5 to 7), hand max 8 cm out from the thigh, hand skin to thigh skin 2-3 cm, forearm clearance min 1.0 cm (0.5 in single frames), no intersection in any frame.
- Decision, conflict 2: the 2 cm gap target between upper arm and trunk is dropped (a real arm touches the trunk; mesh continuous at the armpit).
- Mid-neck width 9.1-9.5 cm: accepted for now (limit is an estimate; body mesh; later list). Bust shape: no body mesh change; the cardigan must hide it; judge again on clothed proofs.
- Still not good: bald (hair needs the editor restart by the user), small dash artefact at the chest centre and a dotted seam line on the shoulder (geometry gap; check with the collar on).
- Animation source (item D list in the shared notes `D_body_anims.md`): candidate `mhc_mh001_fmn_b_idle` (45.3 s, most motion, no retarget). The v3i posture corrections must be applied to it and proven by bone probes. Second choice for a sad mood: `mhc_mh002_fmn_b_facialloop_sad_f`. No seated idle, no slow walk and no gestures exist in the project; a new source would be spend or hand-keyed work (later, user decision if spend).
- Order sent to the worker at 20:57 (message id 3d52f85f). Garments v8: the Blender helper still works on the corrections; no FBX yet.

## User answer on the hair restart (2026-11-23 21:10)

User, verbatim: "Yes, after your go"

Meaning: the user will close Unreal for the hair when the star chat says so. The star chat gives the go only after the pose bake v3i is saved and REBUILD.md is complete.

## User message (2026-11-23 21:11)

User, verbatim: "Fix that neck. The neck is clearly such a big issue. I can't believe we still haven't sorted it out. Can you please just do that? Where are things at? What's going on? How come we still haven't figured out one character? We've been working all day"

## User message with a picture (2026-11-23 21:14)

User, verbatim: "You see that sharp hump thing in the back? It's just crazy. That's not normal. Can you just make her neck and back align and just overall her shoulders and everything properly"

The picture is a crop of `_local\characters\drafts\animtest\v3h_f150_nape.png`: the sharp shelf at the back of the neck base, where the top rim of the body mesh stands out behind the face-mesh neck.

Star correction (self-critical): at 20:57 I passed the nape as "smooth" and accepted the mid-neck width of 9.1-9.5 cm. Both were wrong. The shelf is a clear fault, and the neck is a thin, long stalk with the head far in front of the trunk (v3h_f150_front.png, _side.png). Both acceptances are withdrawn.

Orders to the worker (21:15, message id d3b52294, and the addendum at 21:20):
- Target 1: the nape shelf. Diagnosis by measure first (seam vertex pair distance in the reference pose and at f150; skin weights; helper joints that plain Leader Pose does not drive). Fix order: standard MetaHuman drive (body post-process AnimBP, face by its own AnimBP) -> move the bend away from the seam -> bake the helper joints. Pass: seam distance under 1 mm in all frames, no step in the side-view line, C7 max 1 cm out of the nape-T4 line, shoulders level within 0.5 cm, slope 18-25 deg.
- Target 2: neck girth and length by measure: mid-neck circumference 32-34 cm (width 10.5-11.3, depth 9.8-10.8), chin to pit of throat 6.5-8.5 cm (ESTIMATE), craniovertebral angle 44-50 deg, tragus max 6 cm in front of the acromion, head size unchanged. Pose-level tools only (bone scale with head compensation, max 1.5 cm shorter, less flexion). New bake `RT_AS_RelaxedIdle_R3_v3j`; proofs `v3j_neck_*.png`, `v3j_nape_before_after.jpg`, `v3j_neck_metrics.txt`.
- A body mesh or constraint change stays a star decision; the worker reports cost and risk first.
- v3i (arms): the worker's best trade is accepted (upper arm about 16-17 deg, hand 7-8 cm out, clearance about 1 cm); 11-13 deg makes the forearm touch the waist.
- Sent to the user at 21:16 as "present state, NOT approved": `v3h_f150_sheet4.png`.
- Garments v8: a new contact sheet came at 21:08; NOT yet looked at by the star chat. A thicker neck changes the collar fit: tell the helper when the neck numbers are final.

## Handoff to characters 4 (2026-11-23 21:22)

Characters 3 auto-compacted and handed off under the standing rule. New live chat: "★ Wattleview Grove (characters 4) — talk to me here", session id `local_a6ed6c9f-fed2-4896-9964-6485efca2ad4`. State: `_local\characters\drafts\animtest\HANDOFF_characters4.md`, part "UPDATE 2026-11-23 21:22".
- v3i (arms) is on disk (21:13): upper arm 17.0/16.8 deg, hand out 8.0/6.4 cm, hand to thigh gap 3.7/1.9 cm. The frames are NOT yet looked at by a star chat.
- The neck order and the nape addendum are with the worker (queued, not confirmed read).
- Garments v8: second sheet (21:11) NOT yet looked at. The garment helper (Agent id `a56058819ce03453f`) reports to characters 3; characters 3 passes its result on to characters 4.
- Hair: the user said "Yes, after your go". The go is not given.

## Star chat (characters 4): first look and orders (2026-11-23 21:24)

Characters 4 (`local_a6ed6c9f-fed2-4896-9964-6485efca2ad4`) is the live chat. Remote Control is on. Characters 3 still runs (it holds the garment helper); it is not archived yet.

Looked at full size: `v3h_f150_nape.png`, `v3i_f150_sheet4.png`, `v3i_f150_front.png`, `v3i_f150_side.png`, `v3i_f150_hands.png`, `v3i_metrics.txt`, `garments\v8\contact_sheet.png` (21:11).

- Nape and neck: FAIL (same as v3h). The body rim stands 1.5-2 cm out behind the face-mesh neck with a sharp crease; the neck is a thin stalk; the head is in front of a straight trunk. Texture step at the seam (wrinkled neck, smooth body). Star hypothesis (not proven): the fault is in the asset, not only in the pose: (a) the seam does not match in the reference pose, (b) the Face skeleton bind pose differs from the Body skeleton (vfit alignment / target shift), so Leader Pose moves the face-mesh neck, (c) the head bone scale x0.94 thins the upper neck. Order to the worker (message ids 1f9326a5 and the addendum, both queued): checks A1 (reference pose seam + render `v3j_nape_refpose.png`), A2 (skeleton match), A3 (head scale 1.0 against 0.94) BEFORE the v3j bake; report first. If the asset is the cause: report cost and risk of the asset route under `/Game/_Local` and wait for the star chat. Pose rule added: T4 to occiput is one smooth curve, no joint more than 4 deg over its parent.
- Arms v3i: NOT passed, better than v3h. Fingers and hands are natural. The arms still bow out in the front view (upper arm 17 deg, hands 6-8 cm out). The upper arm already touches the trunk skin (clearance 0.09 cm). Decision: no more arm work on the bare body; judge again with the cardigan on, where the upper arm may press up to 1.5 cm into the cardigan side. v3j keeps the v3i arms.
- Skin tone: a step between the pale yellow head and neck and the pink-orange body still shows in the side and back views. Face and hands must match in the clothed figure. Ordered after the neck.
- Bust: high and round like a young body. No body mesh change now; judge under the cardigan.
- Garments v8, sheet of 21:11: NOT passed. Trousers are close. Cardigan: ragged borders, boat neckline, reads as a stretch top. Blouse part: torn scrap. Corrections sent to characters 3 for relay to the helper (clean edge loops, rib bands, neckline at the neck base, ease 3-4 cm at the waist, blouse panel rebuilt, neck opening as a parameter). No FBX export.
- Nothing was sent to the user as a result. The hair go is not given.
- Garments v8, sheet of 21:26 (looked at full size, 21:26): still NOT passed, same faults (ragged hem and cuffs, boat neckline to the shoulder tips, crease under the bust, blouse scrap). The helper made this sheet before the corrections reached it. The verdict was delivered to characters 3 at 21:24 for relay; the relay is not confirmed yet.
- Worker v3i report arrived through characters 3 (21:27): only the arms changed in v3i; upper arm 17 deg is the best trade on the bare body (11-13 deg puts the forearm on the waist flank). `REBUILD.md` has the part "FULL REBUILD FROM ZERO". `mhc_mh001_fmn_b_idle` needs the R3 retarget first; about 35 min for solve, bake and proof. The worker chat has auto-compacted and asks for a fresh worker. Star decision: NO fresh worker now. The worker transcript shows that it is in the neck diagnosis (Face AnimBP test, nape views), so it holds the neck order; a restart in the middle of the diagnosis loses more than it saves, and one editor driver only. A fresh worker follows at the next milestone (after the Step A report), started in a turn that the user types.
- Characters 3 at 21:28: the garment verdict is sent to the helper (queued for its next tool round, not confirmed read). The helper still works. No second helper starts; two helpers on one blend file overwrite each other.

## Neck v3j: FAIL; star decision on the asset route (2026-11-23 21:52)

Worker report (21:50, `side-session-notes\local_43c8b05b...\HANDOFF_neck_v3j.md`, `drafts\animtest\v3j_neck_metrics.txt`). Looked at full size: `v3j_nape_before_after.jpg`, `v3j_profile_splits.png`.

- v3j (`/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3j`, spine_04 +6 / neck_01 -6): the nape shelf is a little smaller, still clearly there. FAIL. A small sharp notch also shows at the front neck base. Stronger splits are worse.
- Cause found by the worker: the shelf is a skin fold in the Face-mesh nape, made by 17.5 deg extension at spine_05 -> neck_01 (the pose flexes the upper back 12.4 deg and lifts the head again in one joint). The Face/Body seam is clean (0.05 cm); the dotted line is a shading line. The star hypothesis "seam mismatch in the asset" is WRONG.
- Worker proposal: new asset `/Game/_Local/MariaElder_R3N`, Neck Length 5.0 -> 8.0, Neck 33.0 active, Neck Base 41.0 active (now 47.2 inactive).
- Star decision: R3N is NOT approved yet. (1) The worker's own measures say the neck length is right now (C7 85.4 % and acromion 82.3 % of stature); +3 cm of neck at stature 154 moves both about 2 % down. (2) The pose without the stoop is not tested; every v3j split kept the forward head. The user asks that neck and back align. The star chat relaxes its own stoop targets: CVA 44-58 is OK, upper-back flex and trunk lean may go down to near the reference. A clean nape wins over a posture number.
- Order V3K-T sent to the worker (transient, no bake): T2 = reference pose views and measures; T1 = v3j f150 with spine_04, spine_05, neck_01, neck_02 at the reference, face level by equal steps of max 4 deg on neck_01, neck_02, head. Six pictures `v3k_T2_ref_*` and `v3k_T1_*`. Three questions: what Neck Length measures and its preset value; R3N steps, minutes and any cloud / sign-in / auto-rig step; what R3N changes below the neck base (the garments v8 sit on the R3 body).
- Then the star chat chooses: pose v3k (if T1 is clean) or the asset route (if the reference pose itself shows the shelf, or the neck base girth of 47 cm is the visible fault).
- Measure doubt to clear: mid-neck numbers disagree (vmid width 13.21, slice at chin 9.58); the star look said "thin neck" in the front view. Judge from the T2 front view.
- The worker chat has auto-compacted. A fresh worker starts in the next turn that the user types, if the worker stops.
- Worker A1-A3 result (arrived after the V3K-T order): the asset is clean. Reference pose: seam 0.000 cm, bind transforms of Face and Body equal (0.00 mm, 0.00 deg), nape profile one smooth curve. Head scale 0.94 thins the upper neck by 1.2 cm circumference only and does not open the seam (upper slice 9.58/11.53/32.93; lower slice 13.21/10.63/35.56). So the pose is the cause. STAR DECISION: route (a). Bake `RT_AS_RelaxedIdle_R3_v3k`: max 4 deg per joint step against the reference from spine_03 to head at f150 (max 5 in any frame), upper-back hunch down from 12.4 to about 4-5 deg, face level, head scale 0.94 kept. Gate: one transient nape picture `v3k_gate_nape.png` first; the worker bakes only if no shelf shows. R3N is NOT approved. CVA 44-58 and trunk lean 1-8 are free values now. Proof files `v3k_neck_*`, `v3k_T2_ref_*`, `v3k_neck_metrics.txt`.

## User message (2026-11-23 21:54), verbatim

"This has to look like a real person, cinematic realism kind of vibe"

Star reading (my interpretation, not the user's words): this is the pass bar for every look check. The figure must read as a real person in a film still at 0.5-1 m: natural neck and posture, one skin tone on face, neck and hands, cloth with real folds, weight and fabric texture (not a smooth shell), real hair, film-like light. "Good for a game" is a FAIL.

State at 21:54: the old worker (`local_1e2c58be`) stopped (chat full, nothing baked after v3j, state in `HANDOFF_neck_v3j.md`). A helper under the star chat (opus, medium) is the one editor driver now and has the order v3k (gate picture first, then the bake and proofs).

## Garments v8 final: FAIL; star decision on the cloth method (2026-11-23 21:58)

- Helper a56058819ce03453f stopped with its final report (relayed by characters 3). No FBX export. Blend file is free.
- STAR LOOK at `_local\characters\garments\v8\contact_sheet.png` (21:56 version, full size): FAIL against "a real person, cinematic realism".
  - The cardigan is a tight skin shell. The bust apex points and the under-bust crease print through. A real knit hangs from the bust and the shoulders.
  - No cloth thickness, no folds, no rib bands, no seams. Shoulder caps are puffed and square. Cuffs are ruffled. The collar is two small leaves.
  - Trousers: straight leg and hem are close. They have no folds and no crease, and the waist reads as a shell.
  - Posed: 890 to 953 cardigan verts inside the body (arm to torso contact).
- STAR DECISION (method): stop the offset-shell method. Next method = real drape in Blender (free, approved tool):
  1. Collision body = the R3 body plus a foundation proxy (a smooth bra-like bridge over the bust, no apex points). Elderly women wear a foundation garment; the cloth must not show the bare bust.
  2. Garments as pattern-like meshes with real ease (bust +8 to 10 cm, waist +10 to 14 cm for the cardigan), dropped and simulated with the Blender cloth solver, then frozen as the rest shape; thickness by a rim; separate rib bands; folds stay.
  3. Body skin under the clothes will be hidden in Unreal (a `_Local` copy with masked sections), so arm to torso skin contact under cloth does not show. Posed check = garment against visible skin only (hands, neck, face, feet).
  4. Marvelous Designer is a purchase and a download: not approved, a user decision. Offer it to the user only if the Blender drape fails.
- Body: the pose route (v3k) keeps the R3 body, so the drape work starts now on `MariaElder_body.fbx`. The pipeline stays a re-run from `--body` in case the body changes.
- State (21:59): a Blender helper under the star chat builds garments v9 with the drape method (output `_local\characters\garments\v9`, scripts `_local\characters\scripts\garments\v9`). It does not touch Unreal. The neck helper (v3k) is still the one editor driver. The star chat looks at the v9 sheet itself before any FBX import.

## Neck v3k gate: FAIL; star decision: isolate the cause before any more pose work (2026-11-23 22:04)

- Helper report: v3k steps at f150 are -3.0 / -2.0 / +3.6 / +3.2 / +3.2 deg (v3i: -12.4 / -0.9 / +17.5 / -5.1 / +2.0); max step in 391 frames 4.85; hunch 5.0; CVA 44.3; trunk lean 1.7; C7 off line 1.3 cm (the reference pose gives 1.05 with the same method). Gate failed, so no bake to disk. `RT_AS_RelaxedIdle_R3_v3k` is in memory only, unsaved. Do not use Save All.
- STAR LOOK at `v3k_gate_nape.png` and `v3k_gate_vs_v3j_crop.png` (full size): FAIL. The knob at the nape is a little rounder than v3j, but it is the same fault: a clear lip that stands out behind the neck base, with a crease under it. Under the knob the back line drops straight down. On a real woman the nape runs in one slope into the upper back. The notch at the front neck base is also still there.
- WHAT THIS PROVES: the joint steps went from 17.5 to under 4 deg and the lip stayed almost the same. So the spine and neck pitch is NOT the main cause. My pose route (a) as ordered was wrong in its premise, as the asset-seam idea was before it. Two guesses failed; no third guess.
- STAR DECISION: no more pose trials until the cause is isolated. Order N1 to the helper (diagnosis only, no bake to disk, no save):
  1. State how the test actor drives the Face mesh (leader pose, copy pose, or the MetaHuman Face AnimBP with its post-process) and if the Body post-process AnimBP runs. Suspect: the nape helper bones (NeckBack..., clavicle_scap...) are not driven in this set-up, so the nape skin folds when the neck moves.
  2. For the verts of the lip: list the bones with weight, and for each bone its local transform at f150 against the reference pose, in the Body component and in the Face component. Mark the bones that stay at reference values while their neighbours move.
  3. Isolation in the offline model: start from the reference pose (smooth nape) and add the v3k bone groups one at a time (spine; neck and head; head scale 0.94; clavicles; arms; helper bones as the editor has them). One bump number in cm for each case, and a profile plot.
  4. Confirm the winning case in the editor with one in-memory test and the same nape camera. Also shoot the reference pose with the same camera (`v3k_T2_ref_nape.png`), so that I can judge if the reference nape itself passes.
  5. Then a fix proposal with a gate picture; stop for my look.

## Neck N1 result: the lip is in the rest mesh; star decision: body shape scan R3N (2026-11-23 22:14)

- Helper N1 (files `_local\characters\drafts\animtest\v3k_N1_findings.txt`, `v3k_N1_profiles.png`, `v3k_T2_ref_side.png`, `v3k_T2_ref_nape.png`): bump number (profile behind the chord, lip +-6 cm) is 1.30 cm in the plain reference pose and 1.31 cm in v3k. No bone group removes it (best case 1.00). Lip verts: spine_04 0.52, FACIAL_C_12IPV_NeckBackB2 0.37, clavicle_scap 0.04 each.
- STAR LOOK at `v3k_T2_ref_side.png` (full size): the plain reference pose has the same corner at the neck base. The neck back runs down and back to a knob, then the upper back drops. FAIL in the rest mesh itself.
- CORRECTION OF THE RECORD: the old worker's line "the reference nape profile is one smooth C-curve" was wrong, and I took it as fact without my own look. All pose work v3d to v3k could not fix this fault. Lesson: look at the reference pose first.
- SIDE FACT: the Face mesh on the test actor has no post-process AnimBP, so the 843 FACIAL_* bones (with the neck correctives) do not follow the pose. This does not make the lip, but it must be fixed in the set-up before the final proofs.
- LIKELY SOURCE (to prove by the scan, not a fact yet): the body constraints of `MariaElder_R3F`: Neck 32.82, Neck Base 47.16, Neck Length 5.0 (range 4 to 18). A base of 47 cm under a neck of 33 cm over 5 cm of length makes a step of about 2.3 cm in radius. The face target scripts (`elder_targets_r3.py`) change only the face and the skin under the chin, not the nape.
- STAR DECISION (this reverses my decision of 21:52): I approve a duplicate `MariaElder_R3F` -> `/Game/_Local/MariaElder_R3N` and a scan of body constraints on the duplicate only (Neck Base, Neck Length, Neck girth; shoulders stay level; Height 154 stays). No assembly, no build of meshes, no cloud step, no sign-in, no auto-rig in this order. Gate: profile plots, bump numbers, C7 and acromion height in percent of stature, and pictures of the best two shapes for my look. The build of R3N meshes is a later decision after my look.
- Target for the nape: one slope from the occiput into the upper back; bump at most 0.5 cm and smallest radius at least 4 cm on the same measure; neck girth at mid-neck 32 to 34 cm; C7 at 84 to 86 percent of stature; acromion at 80.5 to 83 percent. The eye decides, not the numbers.
- Garments: v9 drape work continues on the R3 body as method work. The final fit runs again on the new body (`--body`).

## Garments v9 round 1: FAIL; star order for round 2 (2026-11-23 22:23)

Star look at `_local\characters\garments\v9\contact_sheet.png` at full size: FAIL. No FBX was exported.

- Cardigan: holes and tears (white patches at the lower front, the back and the armpit); lumpy, dented surface; a web between sleeve and torso in the rest pose; the blouse shows through; the collar is a wide ring that floats off the neck and the neck band is torn.
- Trousers: far too wide; a satin-like bag that pools in a heap on the feet; webbed crotch (hip and leg tubes are one bag).
- Progress against v8: real folds exist; the rib bands (hem, cuffs, front band) and the buttons read.

Helper numbers (round 1, `numbers.json`): verts inside the collision body at rest: trousers 1, blouse 37, cardigan 10; cardigan through blouse 1538; blouse through trousers 19; cardigan through trousers 66; visible-skin intrusions armsdown 117, rforearm90 53; trouser hem 1.82 cm; collar gap 0.2-1.98 cm; 80.9k tris (budget 60k); hip ease 4.5 cm; upper-arm ease 22 cm (target 5-7); the bust and waist ease measure was wrong (the slice included the sleeves). The helper stopped after 1 round with a wrong time claim ("about 90 minutes"; real time about 22 minutes).

Star decision: the drape method stays (it gives real folds). Round 2 = output `_local\characters\garments\v10`, scripts `_local\characters\scripts\garments\v10`, Blender only, one helper (opus, medium). Must-fix list:

1. Trousers: two separate leg tubes below a crotch plane; straight leg; hip ease 4-6 cm, thigh ease 6-8 cm, knee and hem girth about 40-44 cm; hem 1.5-2.5 cm above the floor, no pooling; matte woven look, not satin.
2. Cardigan: 0 holes, 0 torn faces; a real armhole and set-in sleeve (no web); upper-arm ease 5-7 cm; smooth settled knit surface, no dents; front open below the V or closed with a clean overlap, one choice, clean.
3. Blouse: simulate against body + foundation proxy only; then keep it under the cardigan (cardigan through blouse = 0 visible).
4. Collar: build from the measured neck ring; gap to the neck 0.8-1.0 cm; it lies on the cardigan neckline; the front band stays visible.
5. Total tris under 60k (coarser rib bands).
6. Correct ease measure: torso slices without the arms.
7. Fit from landmarks, so the pipeline runs again on a new body FBX (the body will probably change to R3N).
8. Pass bar: "a real person, cinematic realism"; a fault that the eye can see is a FAIL, whatever the numbers say. Time by `date`; work to the real stop time.

State (22:24): the v10 Blender helper runs (budget 90 minutes by the real clock). The N2 body shape scan (R3N, editor helper) still runs. Nothing is passed. The go for the hair is not given.

## Neck N2 result: the lip is gone in the rest shape (R3N case D); star verdict and order N3 (2026-11-23 22:32)

Helper facts (`_local\characters\drafts\animtest\N2_scan.txt`, `N2_scan_profiles.png`, `N2_state.md`): 29 cases on `/Game/_Local/MariaElder_R3N`. Read method without assembly: `set_body_constraints` + `commit_body_state` in one call, then read the transient actor meshes in the next call. Baseline bump/rmin 1.30/1.95 (repeat 1.48/1.67; solver noise about +-0.25). Neck Base is the control: 44 -> 1.25/2.01; 39.5 -> 0.56/4.07; 38 -> 0.15-0.60/3.9-5.3. Neck Length 8 alone 0.93/2.75. Neck girth alone and Shoulder Height: no gain. Case B (Neck Base 38 + Neck Length 6.5): 0.06-0.46/4.16-4.40. Case D (Neck Base 38 + Neck Length 8 + Neck 31, all active): 0.25/4.22, 0.33/4.51, 0.34/5.10. R3N is saved with case D (22:28). D numbers: acromion 81.27 %, stature 154.85, shoulders level 0.00, shoulder width 33.23, chin to pit 7.23. The skeleton does not change (neck_01 at 82.2 % in all cases).

Star look at full size (baseline, B and D: side, nape, front, back):

- Baseline: the shelf at the nape is plain to see (a ledge behind the neck base). FAIL, as before.
- D: the shelf is gone. The back line is one concave slope from the occiput into the upper back. The back view has no trapezius ledge. The front view has a more natural shoulder slope from the neck. This is the first real gain on the neck. B is close to D; D is a little cleaner at the neck base. D stays.
- NOT a pass yet. These pictures show the reference pose, with no hair, in dim red light. The verdict on the neck needs the posed figure in neutral light, and then the clothed figure.
- Open points: (1) the neck is slim and reads a little long in side view (Neck 31, Neck Length 8); judge it in pose with the collar and the hair; B is the fallback. (2) A thin dark line on each shoulder top (the border of the Face mesh and the Body mesh) shows in the baseline and in D; check it on the placed actor; the blouse covers this area. (3) The C7 target of 84-86 % can not be met by constraints (the skeleton does not move); the eye decides. (4) The girth slice of the helper includes trapezius skin (36.7); the measure is wrong, not the neck.

Star decision: R3N case D is the body for the next proofs. Order N3 (same editor helper): place R3N as a test actor (local preview, no assembly, no cloud, no sign-in), drive it from AnimDriver, shoot the poses v3j and v3k at f150 in neutral light next to R3 in the same pose, measure the bump in pose, try the Face post-process AnimBP on the test component only, export the R3N body FBX for the garment fit only with the recorded method, and complete `REBUILD.md` for R3N. Stop for my look.

State (22:32): order N3 was sent to the editor helper (R3N in pose, neutral light, sheets `N3_<pose>_sheet.png`). The v10 Blender helper runs. Nothing is passed. The go for the hair is not given.

## Neck N3 result: the nape lip is gone in pose on R3N (case D); star verdict and order N4 (2026-11-23 22:46)

Helper facts (N3, frame 150, `_local/characters/drafts/animtest/N3_pose.txt`):

| pose | actor | bump cm | rmin cm | chin to pit | mid half width | CVA deg | seam gap max cm |
|---|---|---|---|---|---|---|---|
| v3j | R3 (old) | 0.98 | 1.32 | 6.93 | 9.58 | 46 | 0.05 |
| v3j | R3N (D) | 0.04 | 3.17 | 7.53 | 8.64 | 60 | 0.09 |
| v3k | R3 (old) | 1.31 | 1.79 | 6.32 | 9.59 | 44 | 0.05 |
| v3k | R3N (D) | 0.26 | 5.06 | 6.85 | 8.65 | 48 | 0.09 |
| v3k | R3N_B (B) | 0.04 | 1.31 | 7.28 | 8.44 | 57 | 0.22 |

Stature about 154, shoulders level within 0.03 cm, acromion 82.3 % for all. The R3N skeleton equals R3, so the anims apply with no re-bake.

My look at full size (`N3_v3k_R3_nape.png`, `N3_v3k_R3N_nape.png`, `N3_v3k_R3N_side.png`, `N3_v3k_sheet.png`, `N3_line_test.png`):
- R3 (old): a clear shelf behind the neck base. This is the "sharp hump" of the user.
- R3N (case D), pose v3k: one smooth slope from the occiput to the upper back. No shelf, no step. Front and back views: neck sits on level shoulders, no trapezius ledge. Neutral light, skin tone reads true.
- Pose: v3k is the pose to keep. v3j (head upright) makes the neck read long and thin.
- Case B is not better (narrower, longer, seam gap 4 times larger). Case D stays.

Verdict: the nape SHAPE passes on the bare body in pose (numbers and my eye agree). The neck and shoulder area as a whole is NOT passed. Visible faults that stay open:
1. A thin dark line on each shoulder top, from the back of the neck base to the front. `N3_line_test.png` proves that it is geometry: a hairline crack between the Face mesh and the Body mesh (gap 0.05 to 0.09 cm in pose, 0 at rest). The small dark marks on the chest at the tank top edge are probably the same crack at the front.
2. The body skin at the shoulder top is smoother than the neck skin (detail and tone step at the same border).
3. No hair (grooms None; needs a fresh editor = the hair go).
4. Side view of the full figure: the neck reads a little slim under the head for this trunk. Judge again with hair, collar and cardigan before any change.
5. The final verdict needs the clothed figure with hair at 0.5 to 1 m.

Decision: `/Game/_Local/MariaElder_R3N` (case D) is the body. Pose v3k is the neck pose. Garments must be fitted to `_local/characters/export/MariaElder_R3N_body.fbx`.

Order N4 (editor helper, one driver): save the v3k anim under `/Game/_Local` (single asset save); find the cause of the Face/Body crack and prove a fix on `_Local` copies only, or prove that it is a fault of the preview set-up; make `REBUILD.md` complete for a restart of the editor (scene, lights, leader pose, Face post-process override, v3k). No map save, no Save All. The go for the hair follows only after this report.

State 22:46: N3 judged by the star chat; order N4 started; garments v10 still runs on the old body FBX; hair go NOT given.

## User message (2026-11-23 22:53)

"How's it going.? Shouldn't you be starting a new chat?"

Star note: yes. The chat has auto-compacted, so the handoff to `★ Wattleview Grove (characters 5)` is due in this turn. State is in the section "Neck N3 result" above and in `_local/characters/drafts/animtest/HANDOFF_characters5.md`.

State 22:54: the app refused `start_session` for characters 5 (the user works over Remote Control; a session start is possible only from a turn typed in the desktop app). Not retried. Characters 4 stays the live chat and keeps the work. The handoff file `_local/characters/drafts/animtest/HANDOFF_characters5.md` is ready; start the successor in the next turn that the user types in the desktop app. Helpers N4 (editor) and v10 (garments) still run.

## Neck N4 result: seam crack cause proven and fixed in a test; new fault = skin tone step; star verdict, hair go, order N5 (2026-11-23 23:09)

Helper N4 (opus, medium) handed back at 23:06. Facts from its report and from my own look:

- **v3k pose saved**: `/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3k` (22:48, 390 frames). I confirmed the file on disk.
- **Seam crack cause (proven)**: 86 of the 92 Face/Body border vertex pairs have different skin weights (sum|dw| mean 0.055, max 0.12; bones clavicle, upperarm_out, spine_04). Bone poses are equal (one leader). The Face post-process ABP has no effect. The chest marks are the same crack. Gap at v3k f150: R3 0.038 cm max, R3N 0.070 cm max.
- **Fix (proven in render)**: the Face weights copied onto the 92 Body border vertices -> gap 0. Test asset `/Game/_Local/N4/SKM_R3N_Body_SeamFixW` is IN MEMORY ONLY (it holds a transient MID; not saved). Rebuild: `REBUILD.md` part N4-2 step 11. The fix must be made again on the body mesh that ships (after assembly or in the DCC).
- **My look** (`N4_seam_before.png`, `N4_seam_after.png`, `N4_seam_after_chest.png`, full size): the dark crack line is gone after the fix. PASS for the crack in the test.
- **NEW visible fault (FAIL)**: a hard step in skin tone and skin detail between the Face mesh skin (pinker, smooth) and the Body mesh skin (paler, with pores). It shows as a diagonal patch edge on the shoulder top and as a band across the upper chest. It is a material mismatch, not a crack. Skin shows there (neck base, chest V of the blouse), so it must be fixed or proven to be a fault of the preview materials only (transient MIDs, Body tint (0.955,1.055,1.15)).
- **`REBUILD.md`**: parts N4-1 to N4-5 give assets, 14 steps, light values, actors, and the list of what a close loses. I read them. Weak point: some scripts under `scripts\v3_scratch\` have paths into session scratchpads (a reboot can clear those). Order N5 part 3 removes that weak point.

**Star verdict**: nape shape PASS (bare body), seam crack PASS in the test (fix not yet on a saved mesh), skin tone step FAIL, hair FAIL (none), neck and shoulder area as a whole NOT passed.

**Decision: the hair go is given (to the user, in the closing message of this turn).** Conditions met: v3k saved on disk; `REBUILD.md` complete enough for a restart; everything that a close loses can be rebuilt (N4-5). The user closes Unreal; no session does. Words: "When Unreal asks to save, do not save." After the user opens the project again, a helper rebuilds the scene (R3 first, for the scalp hair) and the hair work starts.

**Order N5** (one editor driver, opus, medium; runs until the user closes Unreal, then stops clean):
1. Find the cause of the Face/Body skin tone and detail step on R3N (read the Face and Body MID values and textures; test without the Body tint; patch colours on each side of the border as numbers).
2. Fix it in the preview (values only, no saved change to a committed asset) with before and after close views of the shoulder top and the chest; or prove that it is a preview fault that an assembled character does not have.
3. Make the rebuild scripts free of scratchpad paths (copy the data they need under `_local\characters\scripts\v3_scratch\`).

State 23:10: helper N5 started (subagent of characters 4). The hair go is given to the user in the closing message of this turn. The v10 garment helper still runs; its contact sheet is not judged yet. `HANDOFF_characters5.md` is updated.

## Neck N5 result: skin colour step solved in the preview; star verdict (2026-11-23 23:20)

Helper N5 (opus, medium) handed back at 23:19. Facts from its report:

- **Cause of the colour step**: the hand-set Body tint (0.955,1.055,1.15). With the tint at (1,1,1): shoulder dE2000 3.43 -> 1.20, chest 2.44 -> 0.51. The tint is on the Body MID only, so the step sat exactly on the mesh border.
- **Cause of the detail step**: different textures. Body = stock 2048 VT `Chr0021` set (crepe, pores). Face = 1024 preview textures `T_Face_Editable_*` (smooth). MID values cannot close it fully.
- **Values adopted (R3N transient MIDs; code in `REBUILD.md` part "N5")**: Body `Basecolor Global Multiply` (1,1,1,1); Body `Normal Global Strength` 0.6; Body `Micro Skin Normal Strength` 1.5; Face `Micro Skin Normal Strength` 1.35.
- Numbers after: shoulder dE 1.20, detail ratio Body/Face 0.92; chest dE 0.49, detail ratio 1.32 (target 1.15 not met).
- Part 3: 44 scripts now read from `_local\characters\scripts\v3_scratch\data\` (162 MB copied, nothing deleted). `REBUILD.md` has the parts "N5" and "N5-P3". No asset and no map saved. Git status clean (the two known lines).
- Not known: whether an assembled character has the detail step (not tested; needs a decision and possibly the Epic sign-in).

**My look** (`N5_tone_after_chest.png`, `N5_tone_after_shoulder.png`, `N5_tone_after_bust.png`, full size):
- Shoulder: no step. PASS.
- Chest: the colour band is gone. A soft change from smooth skin (above) to fine crepe skin (below) stays; no line. Borderline at this very close view; I do not see it in the bust view. Judge again clothed (the blouse neckline sits near it). Not a blocker now.
- Bust view, self-critical: (1) no hair: FAIL (the hair go is given); (2) age mismatch: face and neck read 80+, the shoulders and chest read young and smooth. Clothes cover most of it; the chest V must be judged clothed; (3) the neck folds are dark, hard vertical bands: check in the clothed proof with hair and collar whether they read as real skin or as a printed pattern; (4) the grey vest of the preview body shows: it is hidden later (masked body sections under the clothes).

**Star verdict**: colour step PASS in the preview; detail step open (soft, judge clothed); the neck and shoulder area as a whole is NOT passed until hair and clothes are on. The N5 values are the standard for every later proof. The old Body tint is dropped.

**Next editor work**: none until (a) the v10 garment report arrives (then deferred import and clothed proofs), or (b) the user restarts Unreal (then scene rebuild with R3 first, hair). One editor driver at a time.

## User message (2026-11-23 23:27)

> "I saved the file and closed Unreal Engine. I think it should be restarting on its own"

(With a screenshot: the dialog "Save Level As", path `/All/Content`, name `Maria`, and the notice "Restarting..." in the editor.)

State 23:27: the user restarted Unreal (fresh process since 23:26:31) and saved at the close: `Content/Maria.umap` (new; the user's file; no session overwrites, renames or deletes it) and the in-memory `_Local` assets (N4 seam fix meshes, RT_N1 anims, old cardigans 5a/7a). `git status --short` now has a third line `?? Content/Maria.umap`. `HANDOFF_characters5.md` is updated; the start of characters 5 is tried now.

## User message (2026-11-23 23:28)

> "Working I'm going to sleep now so I will trust you to continue working and get this right. I want an animated video, maybe like 10 to 15 seconds showcasing Maria. So yeah, once you're done with that, just do that. Make it cinematic, make it nice. Definitely get the character, clothing and everything else right. keep Starting new chats, do whatever you need to do, continue working"

Star note: the user sleeps and gives the go to work through the night and to start new chats. New deliverable at the end: an animated video of 10 to 15 seconds that shows Maria, cinematic. Order stays: character, hair and clothes right first (pass bar: a real person, cinematic realism), then the clip. The standing rules stay (no commit, no spend, no purchase, no download, no close of the editor by a session, no map save, the user's maps untouched).

State 23:31: the new live chat `★ Wattleview Grove (characters 5) — talk to me here` (session `local_ddadada8-120c-4089-b05a-ccc6216ac567`) is started with the handoff file `_local/characters/drafts/animtest/HANDOFF_characters5.md`. Characters 4 is retitled "(old) ... handed off 2026-11-23" and stays only as relay for the garment v10 report (helper `a6b21f356fe2ee1ae`). The scene rebuild, hair, clothes, animation and the clip are the work of characters 5.

State 23:32: garment v10 helper reported at 23:32: NOT PASSED, no FBX. Faults (helper list): trouser hem on the feet and too narrow (34.8 cm; target 40-44), knee crumple and low seat, collar left point rolled, hands into the trousers in arm poses, bust ease 7.4 cm (low). Outputs in `_local/characters/garments/v10/` (`contact_sheet.png`, `numbers.json`, `NOTES.md`, `v10_final.blend`). The report is relayed to characters 5, which judges the contact sheet and orders the next round.

## Star chat (characters 5): start, decisions, first look at garments v10 (2026-11-23 23:36)

- Characters 5 is the live chat from 23:31. Remote Control is on. `git status --short` shows the three known lines only.
- **Decision (hair): R3N is placed FIRST in the fresh editor, and R3 is not placed.** Reason: the observed rule is that only the first MetaHuman of an editor session gets the scalp groom; R3N is the character that ships; its skeleton equals R3, so the AnimDriver uses the R3N Body mesh. This overrides `REBUILD.md` N4-2 steps 4-5. Editor helper H1 (opus, medium) started 23:33: new blank transient map, studio, R3N with hair, seam fix, N5 skin values, pose v3k f150, proof pictures `H1_*.png`.
- **My look at the v10 garment sheet (state 23:31, full-size tiles; the Blender helper of characters 4 still runs, so this is not the final sheet):**
  - Good: the cardigan reads as a real cardigan (closed front, placket, 5 buttons, rib hem and cuffs, no web under the arms). The collar front is plausible.
  - FAIL 1, trousers: the hip part hangs like a short skirt with a hard horizontal step at crotch level (front, side and back views). It must be one garment with a smooth line from hip to thigh.
  - FAIL 2, back neckline: the cardigan back neck is too wide and too low; a cream band of blouse shows from shoulder to shoulder, with ragged collar edges on the shoulder tips. A real cardigan sits at the base of the neck at the back.
  - Minor: her left collar point is crumpled; a grey sliver in the armpit and specks on the sleeve; ragged lower cuff edge; two dents under the bust; knee crumple at the back of the legs.
  - Numbers: visible skin intrusions trousers 109 (arms down) and 53 (forearm 90): not zero.
  - **Verdict: v10 at 23:31 FAIL (two visible faults), but much nearer than v9.** No import of this state. I wait for the helper's final report (relay by characters 4) and judge the final sheet; if the two faults stay, I order round v11 with these corrections.

## Star chat (characters 5): v10 final is FAIL, round v11 ordered (23:36)

- The v10 Blender helper ended at 23:31 with its own verdict NOT PASSED and no FBX. No relay from characters 4 came; I judged the final sheet (23:31) myself at full size. My verdict of the entry above stands for the final: FAIL (trousers shelf at the crotch, baggy legs, hem on the feet; cardigan back neckline is a wide boat neck).
- **Round v11 ordered** (Blender helper, opus, medium, 75 minutes, folder `_local\characters\garments\v11\`): 1. cardigan neckline at the neck base plus a normal shirt collar that lies on the neckband; 2. trousers built as geometry, not cloth simulation, smooth line from seat to hem; 3. minor faults.
- **Star decision (trouser hem):** horizontal hem at ankle level, 6 cm over the floor, clear of the foot. Reason: the hem on the bare foot failed in rounds v9 to v11t; an ankle hem is plausible for this character.
- FBX export is ordered in every case; I decide the import after my own look at the v11 sheet.
- 23:37: the relay of the v10 helper report came from characters 4 (NOT PASSED, no FBX; same numbers and faults as in `v10\NOTES.md`). It changes nothing in the v11 order. Housekeeping: the worker chat "character build in the editor" is archived. The archive of characters 3 and of characters 4 was refused by the app ("live work": Remote Control is on there); not tried again. The user can archive them from the sidebar.

## Star verdict on the H1 proofs: R3N with hair, no clothes (2026-11-23 23:42)

Pictures: `_local\characters\drafts\animtest\H1_bust_front.png`, `H1_bust_q34.png`, `H1_bust_side.png`, `H1_nape_back.png`, `H1_head_close.png`, `H1_full_front.png`. Scene: `/Temp/Untitled_1`, not saved; steps in `REBUILD.md` part "# H1". Helper H1 found the hair method: `assemble_for_preview(R3N)` (no save), then wake.

- PASS: the white bob hair renders in all views and reads as real hair. No seam line at the neck or nape. The face reads as a real woman of 80 plus.
- FAIL 1, eyes: the irises are dark red-brown with no visible iris detail and no catchlight. The eyes look dead. Must be corrected before a close shot.
- FAIL 2, eyebrows: white and thin; in the bust views she looks browless. Wanted: a light grey that reads at 1 m.
- Open 3: a dark brown patch on her left jaw (close view). Cause not known (hair shadow or texture). Diagnosis ordered.
- Open 4: the face is yellow-tan, the neck base, chest and arms are pink and smooth (young). The clothes cover chest and arms; I judge this again clothed. The grey vest and briefs must not show.
- Open 5: the neck folds are deep and dark. They read as an old neck, but hard. I judge them again with the collar.
- Minor: some dark strands at the hair silhouette in the back view; bare feet (the clip frames above the feet).
- **Verdict: the unclothed figure is near, but not passed (eyes, eyebrows).** Helper H2 gets: eyes, eyebrows, jaw patch diagnosis, bone probe of the 390-frame idle `RT_AS_RelaxedIdle_R3_v3k`.

## Star verdict on the H2 results: eyes, eyebrows, jaw patch, motion (2026-11-23 23:58)
I looked at `H2_eyes_ABC.png` and `H2_brow_2.png` at full size (pictures in `_local\characters\drafts\animtest\`).
- Eyes: PASS with variant A (medium brown, visible pupil, one catchlight from Studio_Key). B is too green-gold. C is dull. The cause of the dead eyes was a red hue, Cloudy Eye 2.0 and a low Pupil Dilation value.
- Eyebrows: PASS with brow_2 (neutral grey, thin, darker than the hair). They are thin but they read in the bust view. This agrees with her age.
- Jaw patch: it is in the skin texture, not a hair shadow. Star decision: no texture change tonight. Test N3_FillR 50 -> 75 cd for the clip and judge the picture.
- Motion: star decision: the clip uses `RT_AS_RelaxedIdle_R3_v3k` played one time, 0 to 13.0 s, no loop (head 2.26 cm, chest 1.48 cm, left hand 5.10 cm, head turn 19 deg at f240-300). `mhc_mh001_fmn_b_idle` has more motion but not Maria's posture; not used.
- Face rig facts: 843 FACIAL bones, 40 eyelid bones, a DNA asset, 0 morph targets. Star decision: one bounded test (helper H3) of a blink through the face rig without the auto-rig and without a sign-in. If it fails, the clip has no blinks and the report says so.
- Still open, to judge clothed: face tone against chest tone, neck folds with the collar.

## Star verdict on garments v11 (2026-11-24 00:06)
I looked at the rest views (front, 3/4, left, back) and the crops (collar front, back neck, trouser hem, cuff) of round r15 at full size (`_local\characters\garments\v11\renders\`).
- Verdict: USABLE for a waist-up clip, not a full pass. Go for the Unreal import.
- Pass: trousers (straight leg, clean horizontal hem, no shelf, no skin), collar front (flat, symmetric), cardigan shape with rib hem and 5 buttons, no skin through the cardigan.
- Faults that I see: (1) serrated edge and cream specks along the cardigan front band at the V (3/4 and left views); (2) a sharp knit shard under the rib cuff; (3) lumps at the back neck corners and a wavy cardigan back neckline; (4) two small dents at the waist front and a dent row on the upper back; (5) hands go into the trousers in the Blender armsdown pose (100 verts): check in Unreal with pose v3k; (6) the cloth is smooth, with few folds: it reads as clean CG cloth; the Unreal material must carry the knit and the weave.
- Star decision: one short repair round r16 in Blender for faults 1 to 3 (25 minutes, the r15 FBX files are kept), in parallel with the editor work. The clip frames the figure from the waist up, so the hem length and the bare feet do not show.
- 00:11 (2026-11-24): repair round r16 done; I looked at `_local\characters\garments\v11\renders_r16\compare_r15_r16.png`. The cuff shard is gone, the back neckline is smoother, the back dent row is gone. Small teeth stay on the front band at the V; two waist dents stay. Star decision: the Unreal import uses the r16 files in `_local\characters\garments\v11\export_r16\`; r15 stays as a fallback in `export_r15\`.

## Star verdict on the H3 results: clip pipeline, fill light, blink (2026-11-24 00:17)
Looked at `H3_clip_contact.png`, `H3_fill50_vs_75.png`, `H3_spread_f299_face.png` at full size (unclothed figure, camera test only).
- Clip pipeline: PASS as a method (SceneCapture driver, about 1 s per frame, 24 fps sequence `LS_Clip24`, ffmpeg mux). The move is smooth; the head turn reads; hair is in every frame; the eyes have a catchlight.
- Depth of field: NOT available in this capture method (3 tries gave tiled garbage). Decision: no depth of field; the backdrop is a plain wall, so the loss is small. Report it as a limit. A light vignette and fine grain go on in ffmpeg only if they look right in a test frame.
- Faults to fix before the final render: (1) her shadow from the key light shows on the back wall at frame left in frames 0 to 65: try the key light on lighting channel 1 with the figure on channels 0+1, so the key does not light the wall; if hair does not obey the channel, move the start azimuth or accept and report; (2) headroom at the end is too tight (hair top near the frame edge): end aim lower / distance about 230; (3) the start frames chest-up; with clothes the start goes to waist-up if the hands and the trousers pass, else chest-up stays.
- Fill light: 75 cd makes the olive jaw patch softer but the face flat; 50 cd has more shape. Decision: N3_FillR 65 cd, checked in the clothed spread test. The olive patch on her left jaw is a texture fault and stays (no texture change tonight); report it.
- Blink: FAIL in H3 (leader curves do not reach the Face RigLogic). Decision: clip v1 renders WITHOUT blinks first and is saved; only after that, one bounded second try (Face without leader pose + Face AnimBP with copy pose, or baked face track). If it works, clip v2 with blinks at 2.6, 5.9, 8.3, 12.2 s. If not, "no blinks" goes in the report.
- Hair strand shimmer between frames: watch in the final; no fix planned.

## Star verdict on the clothed proofs H4, v11 r16 in Unreal (2026-11-24 00:28)
Looked at `H4_bust_front.png`, `H4_waist_q34.png`, `H4_collar_close.png`, `H4_nape_back.png`, `H4_full_front.png` at full size. Verdict: FAIL against the bar ("real person, cinematic realism"). The face and the hair hold; the clothes read as a game character in a plastic top.
Faults, worst first:
1. The cardigan wraps each breast like a second skin (two points show); a real knit bridges the bust and hangs from it.
2. A grey band shows between the blouse collar and the cardigan neckline on both shoulders and at the nape (looks like the vest strap of the body; H4 says garment geometry; to be checked with a hide test). The cardigan neckline is too wide.
3. The knit pattern is stretched into zigzag patches on the side panels (UV distortion); the cloth has no fuzz and no thickness; the colour is a pale pink, not dusty rose.
4. The collar is a flat card with a jagged edge and a slit at the centre front; the blouse front has no placket and no buttons.
5. The sleeves are smooth tubes with no folds; the cuffs are wide rings with a dark inside.
6. The front hem rib is crumpled; the rib bands are coarse steps.
7. Trousers: dark dents at the upper thighs. Bare feet (no shoes exist).
Good: no skin through the cloth at f0/f150/f300; hair clears the collar; hands clear at f150 and f300 (left index tip touches the thigh at f0).
Decisions: (a) a safety clip v1 with the v11 clothes, framed chest-up, renders first, with a triplanar knit material that does not use the UVs; (b) in parallel a Blender round v12 repairs faults 1, 2, 4, 5, 6, 7 in that order; (c) if v12 is better in Unreal, clip v2 replaces v1. The report to the user states the clothes verdict plainly.

## Star verdict on H5 phase 1: knit material, wall shadow, grey band (2026-11-24 00:39)

Looked at full size: `H5_mat_bust_front.png`, `H5_mat_collar_close.png`, `H5_wall_after3.png` (in `_local\characters\drafts\animtest\`).

- Knit material `M_H5_ClothTri` (triplanar): PASS as a material. Even fine knit, no zigzag, no UV stretch.
- Cardigan colour: FAIL. It reads bubble-gum pink. Order: dusty rose, less saturation, a little darker (about .46/.27/.28).
- Wall shadow: PASS. Key and N3_FillR on lighting channel 1 only; the backdrop is dark grey. New light `H5_Backdrop` needs a small re-aim.
- Grey band at the neckline: cause found. It is the skirt of the Face mesh at the base of the neck (hide test: omit Face, the band goes). The blouse is only a partial shell. Repair = higher cardigan neckline and a real blouse yoke in v12.
- Still FAIL (geometry, v12 round): cardigan wraps each breast; faceted buttons; flat collar.
- Decision, clip v1 framing: tight portrait. Start head and shoulders, frame bottom above the bust apex, 3/4 from her right front. End near-frontal close-up with collar. Reason: the bust is the worst area of the v11 clothes.
- Helpers misjudge the time limit (H4: 11 min, H5: 8 min of real time). Orders now state the real clock.

## Star verdict on H5 phase 2: spread test of 9 frames (2026-11-24 00:44)

Looked at full size: `H5_spread_f000.png`, `H5_spread_f311.png`, `H5_spread_contact.png`.

- Face, hair, head turn, backdrop: PASS. The face reads as a real old woman in the close-up.
- Clothes in frame: FAIL. Cardigan reads pale lilac plastic, no knit shows at clip distance. Blouse is near white and flat as paper. Grey band at both shoulders. Torn collar tip at her left. Seam on the front band.
- Framing: start is too wide (bust curve in frame). End framing is correct.
- Orders (phase 3): find the Face slot of the grey skirt and cover it with the blouse material if it is its own slot; darker and more saturated cardigan with bigger stitches; tighter start (dist about 212); contrast test with the fills at half.
- Clip v1 does not render before these repairs show in test frames.

## Star verdict on H5 phase 3: colour, camera, contrast (2026-11-24 00:49)

Looked at full size: `H5_s2_f000.png`, `H5_s2_f311.png`, `H5_contrast_B.png`.

- Cardigan colour and knit: PASS. It reads as a dusty rose knit at clip distance. Values: Color .34/.155/.16, Fuzz .18/.10/.11, Tile 30, NormalStrength 2.5.
- Camera table: PASS. Start az -38, dist 212, aim_dz -4.5, cam_dz -4.0, side 2. End az -8, dist 180, aim_dz -3.0, cam_dz -3.0. HFOV 19.
- Grey band: it is part of the head skin slot (Face slot 0). No material repair is possible. It stays in clip v1. Repair = v12 geometry.
- Blouse collar: FAIL. Flat as paper, torn tip at her left. Stays in clip v1.
- Contrast: A is flat, B makes the neck creases near black. Decision: middle value, Studio_Fill 44, N3_FillR 48.
- Decision: render safety clip v1 now (312 frames), neutral and graded mux. Clip v2 follows if the v12 clothes pass.

## Star verdict on the v12 garments in Blender (2026-11-24 00:52)

Looked at full size: `garments\v12\contact_sheet.png`, `renders\bust_front.png`, `collar_close.png`, `collar_tq_left.png`, `above_front30.png`.

- Verdict: PASS for the Unreal import. It is clearly better than v11 r16 in the area that the clip shows.
- Repaired: collar has a stand, a roll and clean leaves; placket with 2 buttons; the cardigan neckline sits at the collar (it must cover the grey Face skirt); the bust is one soft mound; the cardigan has thickness.
- Faults that stay (Blender): wavy edge on her left collar leaf; crumpled blouse edge behind the V band; batwing fold at the armpits; small notches on the hem rib; sleeves still smooth tubes; wrist ease 3.9 cm.
- The Unreal judgement at 0.5 to 1 m decides. Order: import v12 after the v1 render ends, swap the meshes, shoot proofs, then clip v2.

## Star verdict on clip v1, the safety copy (2026-11-24 01:01)
- Files: `_local\characters\clips\Maria_clip_v1.mp4` (neutral, 25 MB) and `Maria_clip_v1_grade.mp4` (graded, 149 MB: too large, the noise filter does it). 312 frames, 24 fps, 13.0 s, 1920x1080, h264 yuv420p.
- `video-qc`: PASS with 1 warning (no audio stream; this is by design). Report: `_local\characters\clips\qc\Maria_clip_v1.qc.md`.
- I looked at f0, f156 (graded), f311 at full size, the H5 contact sheet and the QC sheet.
- Good: face, skin detail, white hair, eyebrows, the slow head turn, the camera move, the dark backdrop, the knit of the cardigan.
- FAIL against the realism bar, clothes: the blouse collar is flat like paper, the tip at her left is torn, the grey band of head skin shows at both shoulders, a dark seam line is on the front band.
- Other faults: no blink in 13 s (she stares), olive patch on her left jaw, red mottled neck skin in the side view, eyes are dark with a small catchlight only, no depth of field.
- Verdict: v1 is a usable safety copy only. It is not the clip to show first if v2 with the v12 clothes is better.
- Next: H6 imports v12 (started 01:01). Graded mux gets less noise and a higher crf to stay below about 40 MB.

## Star verdict on the v12 clothes in Unreal (2026-11-24 01:10)
- Helper H6 imported v12 (01:01 to 01:09): counts match, same normals choice as v11, new `MI_H6_BlouseButton`. Assets in `/Game/_Local/Garments/v12/`. v12 is on Maria now. Go back to v11: `G_VER='v11'` + `h6/swap.py`.
- I looked at `H6_start_f000`, `H6_end_f311`, `H6_collar_close`, `H6_nape_back`, `H6_bust_side`, `H6_wide_f000` at full size.
- Clip frames: v12 is clearly better than v11. The collar has a stand and two clean leaves with a shadow. No torn tip. No skin poke-through. The knit is the same.
- FAIL, still: a thin grey band of head skin at both shoulder tops (small in the clip frames, clear in the close view). At the back the collar is a flat cream patch and the grey band goes all round (the clip camera does not see the back). The lower blouse button is half sunk. The blouse cloth is smooth like card.
- Decision 1: render clip v2 now with v12 and the same camera. It replaces v1 as the best copy.
- Decision 2: a Blender helper (G13) repairs the neckline as v13: collar stand all round, cardigan neckline under the collar leaf at the shoulders and the back, lower button lifted. The Face mesh goes to Blender as FBX so that the helper can see the grey band.
- Decision 3: tests in Unreal after the v2 render: a small eye light for a catchlight, and blink feasibility test T1 (Face plays its own animation with blink curves).
- Decision 4: the wide start (dist 300) shows the bust curve at the frame edge. Keep the close camera table.

## Star verdict on clip v2, v12 clothes (2026-11-24 01:24)
- Files: `_local\characters\clips\Maria_clip_v2.mp4` (neutral, 25 MB), `Maria_clip_v2_grade.mp4` (graded, 14 MB), frames in `v2_frames\`, QC in `clips\qc\Maria_clip_v2.qc.md`. Render 01:15 to 01:23, 312 frames, no error.
- QC: PASS, 1 warning (no audio; the clip is silent by design).
- I looked at f000 and f311 at full size and at the 12-frame sheet `H7_v2_contact.png`.
- Better than v1: the collar has a stand, two clean leaves and a shadow. No torn tip. No dark seam. Motion and hair are stable in all 12 frames.
- FAIL, still: grey slivers at the shoulder tops next to the collar (her left in the start, both sides in the end). The collar is wide and smooth like card. The eyes are dark. No blink. An olive patch shows on the cheek in shadow in the middle of the clip (f112 to f196). The lower lip is pale lilac. Red mottled neck skin.
- Verdict: v2 replaces v1 as the best copy. It is not the final clip. Next: v13 neckline, eye light, blink test, an olive patch test (light colour against texture), a fine weave on the blouse.

## Star verdict on the eye light (2026-11-24 01:29)
- Helper H7 made `H7_EyeLight` (spot, near the camera axis, lighting channel 1, diffuse scale 0.05). I looked at `H7_eye_crops_f000.png` and `H7_eye_crops_f311.png` at full size.
- Decision: variant B (11 cd). The irises read warm brown and the lids get a wet line. The eye sockets keep their shadow. Variant C makes the face flat.
- The Face mesh is exported: `_local\characters\export\MariaElder_R3N_face.fbx` (for the Blender helper G13).
- Next in Unreal (helper H8): olive patch test, blouse weave variants, then the bounded blink test.

## Star verdict on the H8 tests (2026-11-24 01:41)
- Helper H8 worked 01:30 to 01:39. I looked at `H8_weave_compare.png` and `H8_olive_compare.png`.
- Blouse weave: decision A (`MI_H8_Blouse_A`, Tile 80, normal 1.2, roughness 0.86). It reads as cotton poplin. Variant 0 is card. Variant B is canvas. Watch for shimmer in motion in the next render.
- Olive patch: it is in the skin texture (hue 27 deg against 19 deg; a warm fill and a stronger fill do not remove it). No repair tonight. It goes in the report as a texture fault.
- Blink: two tries failed. In try 1 the Face did not evaluate its pose at all in the editor (sockets at the origin). So the test did not answer the real question. One more bounded try (helper H9): single node with `set_update_animation_in_editor(True)`, then a Sequencer binding of the Face component if necessary.
- Decision: before the blink try, render clip v2b (v12 clothes + eye light B + weave A) as the new safe copy.

## Star verdict on clip v2b (2026-11-24 01:50)
- Helper H9 rendered clip v2b 01:41 to 01:49: v12 clothes + eye light B + blouse weave A. Files: `_local\characters\clips\Maria_clip_v2b.mp4` (25.2 MB), `Maria_clip_v2b_grade.mp4` (14.0 MB). QC: PASS, 1 warning (no audio, by design).
- I looked at `v2b_frames\f_0000.png`, `f_0311.png`, the QC sheet and `H9_weave_shimmer.png` at full size.
- Better than v2: the blouse reads as woven cloth; the weave is stable between frames (no shimmer, no moire); the eyes have a small catchlight. v2b replaces v2 as the best copy.
- FAIL still: grey slivers at both shoulder tops next to the collar; the collar is wide and stiff; the blouse colour is a yellow beige, not cream; no blink; olive patch on her right cheek and jaw; pale lilac lower lip; red mottled neck skin; no depth of field.
- Decision: with the v13 import, make the blouse colour lighter and less yellow (a copy of `MI_H8_Blouse_A`; do not change the original).

## Star verdict on blink test 3 (2026-11-24 01:54)
- Helper H9 reported at 01:53. I looked at `H9_blink_2b.png` and `H9_blink_2c_compare.png` at full size.
- A Sequencer binding of the Face component works: RigLogic reads the blink curves and both lids close cleanly, lashes follow.
- In this mode the open-eye face is a little different from leader mode (deeper under-eye bags, lids a little higher). H9 called that a FAIL by my rule. My decision: the rule was too strict. The whole clip will run with the Face in this mode, so there is no pop. The face is good on its own.
- New rules for the blink clip: no neck seam, head follows the body, hair and lashes follow, face stable. H9 continues: `AS_H9_FaceClip`, `LS_Clip24_Blink`, seam proof, blink test video, then the full clip v2c (v12 + blinks) if its proofs are clean.

## Star verdict on clip v2c (2026-11-24 02:07)
Looked at full size: v2c f_0066, f_0296, f_0311 and the 0.5 s frame sheet (27 frames). video-qc: PASS, 1 warning (no audio, by design), for the neutral and the graded file.
- PASS for the blinks: four blinks, both lids close fully, the lashes follow, no face jump, no neck seam, the hair does not move at the blink.
- Clip v2c is the best clip so far (v12 clothes + eye light B + weave A + blinks). It replaces v2b as the clip to send if v13 does not pass.
- FAIL still (same as v2b): grey slivers at both shoulder tops next to the collar; collar wide and stiff, it stands off the neck; blouse colour is a yellow beige, not cream; olive patch on her right cheek and jaw (skin texture); pale lilac lower lip; red mottled neck skin; no depth of field; the face in anim mode has deeper under-eye bags than in leader mode.
- Helper H9 handed back at 02:06 with the end state restored (Face in leader mode, v12, weave A, eye light B, dirty only M_H4_Cloth).
- Next: judge the G13 v13 neckline repair. If it passes my look: import v13, lighter blouse colour copy, last clip v3 with blinks.

## Star verdict on the v13 garments in Blender (2026-11-24 02:11)
Looked at: `_local\characters\garments\v13\contact_sheet.png` (marker), `contact_sheet_real.png`, `contact_sheet_pose.png`, and at full size `renders\real\01_front_bust.png`, `03_q34_right.png`, `renders\marker\07_top_shoulders.png`. Helper G13 handed back at 02:11.
- PASS for import: the collar leaf now lies on the cardigan at the sides and the back, the stand follows the neck, the collar is smaller and softer than v12, no marker shows in the 12 standard views and the 6 pose views.
- Open (from G13, and seen): hairline marker at the stand base from very high cameras only (not a clip view); a 3.2 cm stand bump at az 110; a leaf dimple at az 125; small pose gaps in the head turn (0.08 cm at turnL20), no poke; a darker band at the throat above the top blouse button in the front view (cause not known; check in Unreal); a small step in the hem rib.
- Decision: import v13 into `/Game/_Local/Garments/v13/` and judge it in Unreal. The v12 meshes stay as the fallback. Helper H10 does the import after its blouse colour test.

## Star verdict on the blouse colour test (2026-11-24 02:12)
Looked at full size: `_local\characters\drafts\animtest\H10_blouse_colour.png` (A, C1, C2, C3 at clip f0 and f311).
- Decision: C1 (`/Game/_Local/Garments/v12/Mat/MI_H10_Blouse_C1`, Color sRGB (220,208,186)). It reads as cream: a warm off-white with about half the yellow of A. C2 and C3 read as a cool grey-white, too near to the hair colour. `MI_H8_Blouse_A` is not changed.
- Helper H10 now imports the v13 garments into `/Game/_Local/Garments/v13/` and makes proof pictures with v13 + C1. No full clip render until I have looked at the proofs.

## Star verdict on the v13 garments in Unreal (2026-11-24 ~02:20)

Looked at full size: `_local\characters\drafts\animtest\H10_v13_compare.png`, `_local\characters\clips\h10_v13\f_0000.png`, `f_0216.png`, `f_0240.png`, `f_0311.png`, `c311_shoulder_left.png`, `c311_collar_front.png`, `c216_shoulder_left.png`.

- Better than v12: the grey slivers at both shoulder tops are gone; blouse colour C1 reads as cream; the collar leaf lies on the cardigan; no dark throat band.
- FAIL: at f311 (the last hold frame of the clip) the pink cardigan comes through her left collar leaf near the shoulder (two pink blots, clear at clip distance). f0, f216 and f240 are clean there. The Blender pose test did not predict it (gap there was only 0.08 cm), so a larger clearance is not a safe repair.
- Small faults: a grey-blue bit in the V behind the placket top (also in v12); rough dark edge at the inner collar edge near her left neck side at f240; collar still wide and stiff.
- Decision: no clip with v13 as it is. Repair v13b: remove the cardigan faces that the collar leaf covers (hidden band stays under the leaf edge), both sides, cardigan only, new file and asset names. In parallel the editor helper finds which surface makes the grey-blue bit. Fallback stays clip v2c (finished, QC PASS) or v12 + C1 + blinks.

## Star note: cause of the grey bits at the collar (2026-11-24 ~02:23)

Helper H10 found the cause; I looked at `_local\characters\clips\h10_v13\diag\v_diag_sheet.png` and `v_face_only_front.png` myself.

- The grey bits are NOT a garment fault. The MetaHuman Face mesh (head + chest part) has two grey undergarment STRAPS in its skin texture, about 4 cm wide, from each shoulder top down the chest. The v12 "grey slivers at the shoulder tops" were the same straps. v13 covers them at the shoulder tops; a small strap edge still shows in the gap behind the placket top and under the collar tip at some angles.
- Decision for tonight: no texture repair before the clip is safe. A repair needs the head base-colour texture out of the editor (the PNG export crashed the editor before; the "show top underwear" switch of the character can lose the skin textures). First the v13b cardigan repair and the clip. After that I decide if a careful texture repair is worth the crash risk. If not, it goes to the user as an open fault with the proof picture.

## Star verdict on the v13b cardigan in Blender (2026-11-24 ~02:40)

Looked at full size: `garments\v13\renders\v13b\marker_hole_top.png`, `turnL20_01_front_bust.png`, `turnL20_shrug8_03_q34_right.png`.

- Rest, turnL20, turnR20: PASS. No cardigan shows through the collar leaf. The cut under the leaf shows only when the blouse is hidden (as intended).
- turnL20_shrug8: FAIL in Blender (two very small pink slits on her left leaf near the stand fold). Accepted for the clip only, because the clip has no shrug. It stays an open fault for the VR use.
- Decision: import v13b as a NEW asset (`SKM_Maria_Cardigan_v13b`), make Unreal proofs at f0, f156, f216, f240, f264, f288, f311 plus close shots. My look at those proofs decides. Fallback: v12 + C1 + blinks, or the finished clip v2c.

## Star verdict on the v13b cardigan in Unreal (2026-11-24 ~02:45)

Looked at full size: `clips\h10_v13b\f_0311.png`, `f_0240.png`, `c311_shoulder_left.png`.

- f0 to f288: PASS for the cardigan poke.
- f311: FAIL, but small. Two pink specks (2 to 4 px in the clip frame) show through her left collar leaf, about 1 cm inside the leaf edge. v13 had two blots there. The specks are in the band that v13b kept (not cut).
- Decision: (1) render clip v3 now with v13 trousers + blouse (C1) + v13b cardigan + blinks, so that a better clip than v2c is safe. (2) In parallel, one more Blender repair (v13c) for the band near the leaf edge. If v13c passes in Unreal, render again as v3b. This is the last cardigan repair round tonight.

## Star verdict on the v13c cardigan in Blender (2026-11-24 ~02:53)

Looked at full size: `garments\v13\renders\v13c\turnL20_clavL3f_13_leaf_left_close.png`, `turnR20_01_front_bust.png`, `rest_02_q34_left.png`.

- PASS in Blender: no pink through the leaf, no cut edge in the open V. Covered band gap p5 0.081 → 0.302 cm; her left front-shoulder has 0 verts under 0.35 cm. Her right side keeps 36 low verts (numbers only).
- FBX: `garments\v13\export\MariaElder_Cardigan_v13c.fbx` (52,337 tris).
- Next: after the v3 render ends, import as `SKM_Maria_Cardigan_v13c`, Unreal proofs at f240 to f311. If the proofs pass, render v3b. This was the last cardigan repair round tonight.

## Star verdict on clip v3 (2026-11-24 ~02:55)

Looked at: `drafts\animtest\H10_v3_contact.png`, `clips\v3_frames\f_0000.png`, `f_0203.png` (full size). video-qc: PASS, 1 warning (no audio stream; silent by design). Reports in `clips\qc\Maria_clip_v3*.qc.md`.

- Clip v3 = v13 trousers + v13 blouse (colour C1) + v13b cardigan + four blinks + eye light B. Files: `clips\Maria_clip_v3.mp4`, `clips\Maria_clip_v3_grade.mp4`.
- Better than v2c: cream blouse colour, cleaner collar and neckline, no grey sliver on the shoulder top.
- Open fault in v3: two small pink specks on her left collar leaf from f295 to f311 (the last 0.7 s). A small grey bit shows in the V at f0 (skin texture strap).
- v3 is the safe result. v13c proofs decide if a v3b render replaces it.

## Star verdict on the v13c cardigan in Unreal, and the final clip decision (2026-11-24 ~03:01)

Looked at 3x crops myself (`_local\characters\clips\h10_v13c\zoom_f0_hole.png`, `zoom_f0_v13b.png`, `zoom_f311.png`).

- v13c f0: FAIL. A skin-colour hole (about 10x6 px) at the collar edge on her left shoulder. v13b is clean at the same place.
- v13c f311: PASS. No pink specks. v13b has two specks there (f295 to f311).
- Decision: no more Blender round. Make a hybrid clip `Maria_clip_v3b`: v13b frames for the start, v13c frames for the end, joined by a cross-dissolve of the two renders in a window where both are clean (planned f256 to f280). Same camera and same animation, so the dissolve must not show. H10 renders v13c for f240 to f311 only.
- Check before use: per-frame difference of v13b against v13c in f240 to f311, and my own look at the join. If the join shows, v3 (v13b, specks in the last 0.7 s) stays final.

## Star verdict on clip v3b = FINAL for tonight (2026-11-24 ~03:08)

- H10 Part F: v13c frames f240 to f311 rendered (`_local\characters\clips\v3c_frames\`). Camera, pose, face and blinks match clip v3. The hair strands differ (sub-range render = different groom history), so a full-frame dissolve was not possible.
- Fix, done by me: `scripts\v3_scratch\h10\hybrid_v3b.py`. Clip v3 frames are the base. The v13c frames are used only in a soft box on her left collar and shoulder (right of x 1080, below y 820, 40 px feather), faded in from f270 to f290. The box is below the hair.
- Checks: patch sheet `_local\characters\clips\h10_v13c\v3b_patch_sheet.png` looked at: no specks f295 to f311, no visible seam. Frame-to-frame change in the box is the same as in v3 (no pop). video-qc: PASS, 1 warning (no audio, by design). Sheet `clips\qc\v3b_sheets\` and graded f0 and f311 looked at at full size.
- Result: `_local\characters\clips\Maria_clip_v3b_grade.mp4` (send this) and `Maria_clip_v3b.mp4` (neutral). v3 and v2c stay as fallbacks.
- Honest note: v3b is a 2D patch of two renders. No single cardigan asset is clean for the full clip: v13b has specks at f295 to f311, v13c has a hole at f0. Editor now has v13c on the actor. A real fix needs one more cardigan round.
- Strap texture repair: not done tonight (crash risk, `TextureExporterPNG` is forbidden). Open fault.

## User message (2026-11-24 03:26)

Answer to the star chat question "Which fault do I repair first?" (choices: "Skin texture" / "Cardigan and collar"). The user's words, verbatim:

> Cardigan and collar

Meaning (star chat reading): the next round repairs the cardigan (one asset that is clean for the full clip) and the blouse collar (wide, stiff, stands off the neck). The skin texture faults come after that.

## Star plan for the cardigan and collar round, and handoff to characters 6 (2026-11-24 ~03:28)

The user chose "Cardigan and collar" (03:26). Plan that the star chat (characters 5) hands to characters 6:

1. Cardigan v14 (Blender, headless; method in `_local\characters\garments\v13\NOTES.md`, parts v13b and v13c).
   Target: ONE asset that is clean for the full clip, frames 0 to 311. Keep the v13c repair of her left
   collar-leaf band (no pink specks at f295 to f311). Close the skin-colour hole at f0 at her left shoulder
   near the collar edge (about 10x6 px at x 1365-1375, y 812-820 in the 1920x1080 frame).
2. Blouse collar v14 (Blender): narrower, softer, closer to the neck; smooth inner leaf edge (small step now);
   check the size of the lower blouse button.
3. Blender proofs first. The star chat looks at each proof at full size. A fault that you can see is a FAIL.
4. Deferred import as NEW asset names under `/Game/_Local/Garments/v14/`. Unreal proofs for both shoulders
   at f0, f156, f216, f240, f288, f296 to f311.
5. One full render 0 to 311 with the single cardigan asset (clip v4; no 2D patch), mux, video-qc, own look, send.
6. After that: the skin texture faults (strap bands in the V, olive patch, red neck, lilac lip, under-eye bags).

State at the handoff: clip v3b sent (`_local\characters\clips\Maria_clip_v3b_grade.mp4`). Editor open, transient
scene, cardigan v13c on the actor, sequence `LS_V3Proof` at f150, Face and Body in leader mode. Crash count 1 of 3.
No helper runs. `git status --short` shows the three expected lines only.

## Star plan, characters 6: round v14 start (2026-11-24 ~03:31)

Characters 6 is the live star chat now. Remote Control is on. Archive of characters 5 was refused one time (it has live work); no retry.

Looked at full size: `clips\h10_v13c\zoom_f0_hole.png`, `f_0311.png`, `c0_collar_front.png`.

- Why the last three cardigan rounds failed: the Blender test poses were not the Unreal clip poses. Decision: an editor helper (P14) writes the real bone poses and the clip camera for 12 clip frames to `_local\characters\garments\v14\ue_poses\`. The Blender helper (G14) tests v14 in those poses, from the clip camera.
- Collar fault, my reading of `c0_collar_front.png`: the fold line is far from the neck, the inner stand shows as a wide funnel, the leaves are flat like card with large round lobes, and the placket top makes a square notch in the V.
- Collar target v14: fold line about 1 cm or less from the neck at the sides and the back; leaf fall 3.5 to 4 cm at the back and sides, 5.5 to 6 cm at the points; soft rolled fold; small soft points, not round lobes; clean V at the placket top, no step; lower button the same size as the top button.
- The leaf stays over the cardigan neck edge (collar worn out). The cardigan neckline goes nearer to the neck if the narrower leaf needs that. No skin and no grey strap band between the collar and the cardigan.
- Cardigan target v14: ONE mesh, clean for frames 0 to 311 from the clip camera, tested in the real Unreal poses.
- New files only: `_local\characters\garments\v14\`, `_local\characters\scripts\garments\v14\`, assets later under `/Game/_Local/Garments/v14/`. The v13 files do not change.

## User message (2026-11-24 03:33)

The user's words, verbatim:

> Once that is fixed, give me a cinematic video of her, but this time I need to see her from top to bottom, so you could either show her whole or change camera angles to show 2-3 shots of her so that we get an idea.

Star chat reading and decision:
- Clip v4 shows Maria from head to feet. The user left the form to the star chat ("either ... or").
- Decision: 3 shots with cuts, about 14 s in total. Shot 1: full figure, head to feet, slow move. Shot 2: middle shot, waist up, hands and cardigan in view. Shot 3: the close portrait (the v3b camera move, shorter).
- New risk: hands, feet, trouser hems, the floor and the garment lower parts were never shown or judged. Before the clip: full-body proof shots in Unreal with the current garments (after helper P14 ends; one editor driver at a time). Faults found there get a repair or go in the fault list.
- Order stays: cardigan and collar v14 first ("Once that is fixed"), then the clip.

## Star note: Unreal clip poses are on file (2026-11-24 ~03:36)

Helper P14 worked 03:32 to 03:36. No crash (count stays 1 of 3). End state restored; git status has the 3 expected lines.
- `_local\characters\garments\v14\ue_poses\`: `pose_f0000.json` to `pose_f0311.json` (12 clip frames; cardigan, blouse, Body, Face bones in component space; clip camera), `pose_ref.json` (bind pose), `README.md`, `shots\`.
- Head turn from f0: 10.0 deg at f216, 20.7 at f240, 19.1 at f311. Garment bones equal the Body bones in all frames.
- Open point from P14: neck_01 bind z is 121.8 and the posed z is about 127.6; cause not checked. The Blender helper must use `pose_ref.json` for its conversion.
- Driver script: `_local\characters\scripts\v3_scratch\h11\pose11.py`. Log: `_local\characters\drafts\animtest\H11_state.md`.
- Next editor job (helper F14): full-body proof pictures with the current garments (hands, feet, hems, floor, back) and wide camera tests for the head-to-feet clip.

## Star verdict on the full-body proofs, F14 (2026-11-24 ~03:49)

Pictures: `_local\characters\clips\f14_fullbody\` (42 PNG, `F14_notes.md`). The star chat looked at 8 at full size: `wide_az-25_hfov30`, `feet_floor_az-90`, `cardigan_hem_front`, `waistup_az-15`, `full_az+180_in`, `cuff_l`, `feet_front`, `hand_l_3q`.

Verdict: FAIL for a head-to-feet clip as it is. Faults, worst first:

1. Feet float. The sole is at z 6.4 and the floor at z 0. The shadow is detached. Every wide view shows it.
2. No footwear. The feet are bare, smooth and young. The script target (`targets\Maria_Elderly.md` line 41) is "mauve-brown closed slippers with light socks".
3. Cardigan hem: a double layer with an offset edge. The button line stops above the hem band, so the garment reads as a pullover. Cuffs: flared rings with a stepped edge and a second layer that shows.
4. Hands: smooth young skin with pale streaks and red blotches; fingers open and stiff.
5. Trousers: dark hole at the right rear hip, bands at the back of the knees, small notch at one front hem, stiff tube legs.
6. Hair clips to white in the key light.
7. A hard floor/wall line shows in wide views.

Good: waist-up framing at az -15 holds. Proportions and posture read as an elderly woman. Knit texture reads well up close. Motion check is clean (feet locked, no intersections).

Decisions (star chat):

- Fault 1: repair in Unreal. Move the studio floor up to the lowest sole point (transient scene, no save). No change to the body or the actor height.
- Fault 2: repair. New Blender helper L14 builds closed mauve-brown slippers and light socks, skinned to the foot bones, as a new asset (`MariaElder_Footwear_v14`). No purchase, no download. If the result does not pass the star chat's look, clip v4 shows bare feet and the fault list says so.
- Fault 3: repair in G14 as a second pass after the collar and shoulder targets: one clean hem band, placket and button line continue through the hem band, snug cuffs without a step.
- Fault 4: no repair in this round. Hand skin goes to the skin texture round. Shot design keeps the hands small or at the frame edge. Fault list.
- Fault 5: no repair in this round. All three shots are front or front three-quarter views, so the rear faults are not in frame. Fault list. Trousers v14 is a later round.
- Fault 6 and 7: no repair in this round. Fault list.

Shot design for clip v4 (one continuous 0 to 311 render, straight cuts, real time, no 2D patch):

- Shot 1, f0 to f95 (4.0 s): full figure, head to feet, HFOV 30, az -25, slow push-in.
- Shot 2, f96 to f183 (3.7 s): waist up from her other side (az about +15), slow drift. Cardigan, collar and hands.
- Shot 3, f184 to f311 (5.3 s): close portrait, the v3b side and move, shorter arc. The head turn (f192 to f240) and the blinks at f203 and f297 are in this shot.
- The editor helper makes stills at the first and last frame of each shot. The star chat approves them before the full render.

## Star note: three helpers run (2026-11-24 ~03:51)

- G14 (Blender, started 03:31): collar v14 and cardigan v14. Second pass added at ~03:50: one clean hem band, placket through the hem band, snug cuffs. Outputs: `_local\characters\garments\v14\`.
- L14 (Blender): closed mauve-brown slippers and light socks, one FBX `MariaElder_Footwear_v14.fbx`, slots `M_slipper`, `M_sole`, `M_sock`. Outputs: `_local\characters\garments\v14\footwear\`. Time box 60 min.
- C14 (the one editor driver): floor up to the sole, script `scripts\v3_scratch\h14\clip14.py` with a 3-shot table, 7 stills in `_local\characters\clips\c14_shots\`. Log: `drafts\animtest\H14_state.md`. Time box 40 min. No save, no import in this task.
- Next for the star chat: look at each result at full size, then one editor task: deferred import of v14 garments and footwear under `/Game/_Local/Garments/v14/`, materials, floor to the slipper sole, Unreal proofs (both shoulders at f0, f156, f216, f240, f288, f296 to f311; feet; hem; cuffs), then the full 0 to 311 render of clip v4.
- This chat auto-compacted at ~03:47. The handoff to a new live chat waits for a turn that the user types.

## Star verdict on the 3-shot stills, C14 (2026-11-24 ~04:02)

Looked at all 7 stills at full size (`_local\characters\clips\c14_shots\`).

- Floor repair: PASS. Feet touch the floor at f0 and f95; the shadow is attached. Floor z 6.055.
- Shot 1 (f0, f95, full figure, HFOV 30): framing PASS. Head and feet have margin. Open faults in view: bare feet (L14 in work), hem and cuffs (G14 in work), young hands, hard floor/wall line.
- Shot 2 (f96, f183, three-quarter figure, az +20 to +12): framing PASS, background FAIL. The background is almost black. Shots 1 and 3 have a grey gradient. The cut will look like a different room. The light on her is also flat from this side.
- Shot 3 (f184, f240, f311, close portrait): PASS as a camera. Known faults stay: wide collar (G14 in work), hair clipped to white, skin faults.

Decision (star chat): keep shot 2 on her other side. Repair the background with one new backdrop light in the transient scene (`H14_Backdrop2`), aimed at the wall behind her as seen from the shot 2 camera. The light must not change the light on Maria or the look of shots 1 and 3. Fallback: put shot 2 on the same side as shots 1 and 3 (az about -14 to -8) as an axial cut. Helper B14 does the test now, while G14 and L14 work in Blender.

Open point for after the v14 proofs: if the hands or the hem still look bad at the size of shot 2, change shot 2 to a waist-up frame.

## Star verdict on the shot 2 background, B14 (2026-11-24 ~04:08)

Looked at `_local\characters\clips\b14_bg\f_0096.png` and `f_0183.png` at full size.

- Option A (new backdrop light `H14_Backdrop2`): FAIL. It made a second light pool at the right side of shot 1. The helper removed the light. Only `H5_Backdrop` is in the scene.
- Option B (shot 2 on the same side as shots 1 and 3, az -14 to -8, side 6): PASS. The background is the same grey gradient as shot 3 (light at the left, dark at the right). No hot spot, no wall end, no floor edge. Shots 1 and 3 did not change.
- Decision (star chat): option B is the shot 2 camera for clip v4. The default table in `scripts\v3_scratch\h14\clip14.py` now has these values, so the render does not depend on the editor global `G_SHOTS14`.
- Cost of the decision: all 3 shots show her from her left side. The view of her right side is lost. This goes on the fault list for the user.
- The editor ended in the C14 end state. No crash (count 1 of 3). B14 ran 04:03 to 04:07.

## Star verdict on the G14 Blender proofs (2026-11-24 ~04:18)

Looked at full size: cmp_v13c_v14_collar, zoom_f0000_farleaf, sheet_hemcuff_real, sheet_c_real (12 clip poses), sheet_collar_real, crop_f0000_c_real, crop_f0311_c_real.

- Collar v14: PASS as an improvement. Narrower, softer, closer to the neck than v13c. Nape neat, small scallops on the fold (small fault).
- Open V with neck skin: this is the open top button, a natural look. Not a fault.
- Far collar leaf end at the V (her right): FAIL, small. Saw-tooth edge and a thin slit, worst f0 to f156. In clip v4 these frames are shots 1 and 2 (full body, three-quarter), so the fault is a few pixels there. In shot 3 (f184 to f311) the edge is almost smooth with one small step.
- Cardigan v14: hem = one rib band with button line: PASS (small ridge at band top). Cuffs: acceptable, a little bulky. No cardigan through the leaf in 12 poses.
- Decision (star chat): import v14 as it is. No second Blender round now: G14 already tried a smooth pass and it did not repair the edge, and the fault is small in the 3 shots. Judge it again in the Unreal proofs. It goes on the fault list.
- Stray folder C:\garments (PNG files, G14 quoting fault): deny list refused removal. Not retried. Told to the user; removal is the user's action.

## Star look at the L14 slipper proofs, first look (2026-11-24 ~04:19)

Looked at: footwear contact_sheet, f0000_q34_left, rest_back at full size. L14 had not reported yet (NOTES.md still a draft).

- Closed mauve-brown slippers, dark sole, light sock at the heel: matches the script target. PASS for a first version in Blender.
- Small points: plain surface (no seam, no trim), sole edge a little thick. Judge again in Unreal with the cloth material.
- Helper E14 (opus, medium) started ~04:20: deferred import of blouse v14, cardigan v14, footwear v14 under /Game/_Local/Garments/v14/, swap, floor to the sole, Unreal proofs in _local\characters\clips\e14_v14\. It does the footwear part only when the L14 files are final. No full render before the star chat looks at the proofs.

## L14 report and star verdict, slippers (2026-11-24 ~04:22)

L14 finished 04:22. FBX footwear\export\MariaElder_Footwear_v14.fbx, 13048 tris, slots M_slipper / M_sole / M_sock, 341 bones, 0 green px in 18 marker views. Lowest sole point (bind pose, armature space) z -6.58 cm.

- Verdict: PASS for import. Faults for the list: toe box and heel a little square (like a clog), sole shelf at the inner arch, plain vamp without seam, small crinkles at the toe, v13 trouser hem 0.2 cm into the slipper at the front (not visible).
- Colour decision (star chat): L14 made the slipper #5E4E4A (less pink). The script says "mauve-brown". Unreal colour = sRGB (104,82,82): mauve-brown, darker and less pink than the cardigan. Sole (60,48,46), sock (222,214,198).
- L14 had one refused Bash call ("sleep 100; cat"); not retried.

## E14 report and star verdict on the Unreal proofs (2026-11-24 ~04:32)

E14 (04:20 to 04:31): imported and saved /Game/_Local/Garments/v14/SKM_Maria_Blouse_v14 (19003 tris), SKM_Maria_Cardigan_v14 (49994), SKM_Maria_Footwear_v14 (13048), Mat/MI_V14_Slipper, MI_V14_Sole, MI_V14_Sock. New actor H4_Footwear. Floor z 6.055 -> 4.907 (lowest slipper z 4.957). No crash (count 1 of 3). Log: _local\characters\drafts\animtest\E14_state.md. Proofs: _local\characters\clips\e14_v14\.

Looked at full size: e14_contact, e14_farleaf_shot3, shots\f_0000, shots\f_0311.

- v13 faults gone: pink specks at f296 to f311 PASS; skin hole at left shoulder back at f0 PASS.
- Collar v14 in Unreal: reads as a real soft collar in shot 3. Improved.
- FAIL, small: saw-tooth on the far stand end at the V (her right), all frames, about 30 px in shot 3.
- FAIL, small: dark jagged line along the cardigan neck edge under the leaf, worst at her left shoulder.
- Known small: nape scallops, hem band ledge, cuff step and ragged cuff edge.
- Slippers: FAIL on colour. They read pale dusty pink in shot 1, lighter than the cardigan. Repair now: E14 tunes MI_V14_Slipper to a lit patch of about sRGB (105,80,80) in f0. Shape: square toe and heel (fault list).
- Decision (star chat): no second Blender round before the clip. Render clip v4 now with v14 + slippers; the 2 collar faults go on the fault list and into the next garment round.
- E14 next step sent 04:3x: slipper colour tune, then full render 0 to 311 to _local\characters\clips\v4_frames\, restore. Mux and QC by the star chat.

## Star look at the slipper colour repair (2026-11-24 ~04:34)

Looked at full size: e14_v14\slip\t3\f_0000.png and slip\t3_feetzoom.png. PASS: the slippers read mauve-brown and are darker than the cardigan (lit patch (107.5,83.0,81.8) against the cardigan (151.7,92.2,96.5)). MI_V14_Slipper final Color lin (0.0233,0.0143,0.0192), Sheen 0, saved. Stays on the list: square toe and heel, no soft contact shadow, plain vamp.
Render of clip v4 started 04:33 (e14/clip14e.py = clip14.py + H4_Footwear) -> _local\characters\clips\v4_frames\. Mux script: scripts\v3_scratch\e14\mux_v4.sh.

## User message (2026-11-24 ~04:37), verbatim

"Make sure her posture, proportions etc are all accurate and realistic. The whole point of this is to get a character that looks photoreal and accurate."

Star reading (mine, not the user's words): posture and body proportions are now a gate, the same as face and clothes. Start an audit of posture and proportions against data for women of 80 and more, then a repair round.

## Clip v4 done, star look, posture and proportion verdict (2026-11-24 ~04:42)

E14 follow-up report (04:41): slipper colour PASS on try 3; one full run 0 to 311 with e14\clip14e.py (= h14\clip14.py + H4_Footwear in the show-only list; plain clip14.py hides the footwear), 443.7 s, 312 frames, no error. Editor restored (LS_V3Proof, v3k f150, Face leader, floor z 4.907, lights standard, dirty only M_H4_Cloth + /Temp/Untitled_1). No crash (1 of 3), no refused call, git status 3 lines.

Star: mux with scripts\v3_scratch\e14\mux_v4.sh -> clips\Maria_clip_v4.mp4 (13.9 MB) and clips\Maria_clip_v4_grade.mp4 (8.6 MB), 312 frames, 13.0 s, 24 fps. video-qc PASS with the expected warning (no audio). Contact sheet clips\qc\v4_frames_sheet\. Looked at full size: v4_frames f_0140, f_0240, the sheet, slip\t3\f_0000.

Star verdict on posture and proportions (own look at f0 and f140; a fault that I can see is a FAIL, whatever the numbers say). The F14 verdict "proportions and posture read as an elderly woman" was too kind; I withdraw it.
- FAIL: the arms hang away from the body (hands about 10 cm off the hips), fingers open and stiff. It reads as a game idle pose.
- FAIL: chest forward, shoulders back and square. No round upper back and no forward head shows in the wide shots. Too upright and athletic for 82.
- FAIL: the bust is high, round and pointed under the cardigan. It reads young.
- FAIL: shoulders and upper arms read thick and padded in the cardigan (balloon sleeves).
- FAIL: the trousers fit like leggings; the legs read slim, long and young. No soft abdomen or hip.
- FAIL: hands large, smooth and young (known).
- Earlier measures (v3g, body + trousers only): stature 153.3, 7.05 heads, knees 5, elbows 12, wrists 3 cm forward: inside the limits of targets\anthropometry_female_80plus.md. So the faults are in the clothed silhouette, the arm and hand pose and the upper-back posture, not in the bone lengths. Not verified on the v14 figure: no side view and no measure exist with all garments on.

Decision (star chat): clip v4 goes to the user now as a status clip, marked NOT PASSED, with this list. Next round = posture and proportion round, before skin: (1) audit helper (one editor driver, opus): front, side, back and three-quarter full-body stills at f0, f150, f240, with all garments and with trousers + blouse only; bone and silhouette measures against the anthropometry file; a cause for each FAIL; no fix. (2) Star decides the repairs: pose bake (arms to the thigh, soft fingers, rounder upper back within the nape limits of the R3N decision), garment shape (lower soft bust, slimmer sleeve, looser straight trouser leg), body shape only by a new asset under _Local with a star decision.

## Handoff: characters 6 -> characters 7 (2026-11-24 ~04:45)

Characters 6 handed off to the new live chat "★ Wattleview Grove (characters 7) — talk to me here" (local_748997f2-e4fc-4a6b-91c9-bc20c5d0dd61). Handoff text: _local\characters\drafts\animtest\HANDOFF_characters7.md. Task of characters 7: posture and proportion round (audit first, then repairs, then new proofs and one full clip), before the skin round.

## Characters 7 start: audit helpers run (2026-11-24 ~04:47)

- Archive of characters 6: the app refused (the chat was still in a turn). Not retried.
- Remote Control: on for characters 7.
- A15 (opus, medium, the one editor driver): audit of the clothed v14 figure in Unreal. Orthographic front, left, right, back stills and one three-quarter at f0, f150, f240; all garments, and cardigan hidden at f150; bone and silhouette measures against targets\anthropometry_female_80plus.md; a cause for each of the 6 star faults; no fix; editor restored. Outputs: _local\characters\clips\a15_audit\, log drafts\animtest\A15_audit.md.
- B15 (opus, medium, Blender only): measures of the bare R3N body (circumferences, heights, bust, abdomen, hip, thigh, hand) against the same file, to show if the body mesh is a cause. Outputs: _local\characters\clips\b15_body\, log drafts\animtest\B15_body_measures.md.
- Next for the star chat: look at the stills at full size, decide the repairs (pose bake, garment shape, body shape only as a new asset under _Local).

## Characters 7: audit verdict and repair decisions (2026-11-24 ~05:01)

Star chat looked at the A15 stills (clothed, f150: contact sheet, left profile, front, config b left) and the B15 sheet (bare body, rest pose) at full size. Logs: `_local\characters\drafts\animtest\A15_audit.md`, `B15_body_measures.md`.

Star verdict on the audit: FAIL for posture and for clothed proportions. She reads as an upright, fit, younger woman in a game idle.

Causes (star reading of A15 + B15):
- POSE (largest cause): back is a straight vertical line (surface kyphosis 7 deg, target 40-55; occiput to wall 13 cm; lean 1.4 deg), no shoulder protraction, left wrist 12.7 cm in front of the hip line, abduction 15 deg, fingers static in all frames, body yaw 22 deg.
- GARMENT SHAPE: blouse and cardigan follow the body like a shell, so the high close-set bust (107 cm, 0.69 stature, spacing 14 cm) shows as a pointed shelf with two points. Cardigan sleeve adds 3 cm (max width 42.2 = 2.07 head heights). Trousers: hip ease only +2.8 girth, thigh 56 girth, legs follow the leg contour, so they read as leggings.
- BODY MESH: bust is high, round, close-set, no sag (young shape). Rest upper back is flat (24 deg). Upper arm is about 5 cm short (27 vs 32-38), total arm 65 vs 72. Shoulders narrow (32.5). Waist/hip a little hourglass. Abdomen, hip, thigh, calf, hand size: in band, not a cause.
- REFUTED: long legs (crotch ratio 0.45), large hands (16.2-17.4 x 7.1-7.7), thick body arms.
- OPEN: head height. Three methods gave 20.4 (A15), 21.8 (v3g), 25.6 (B15). Star reading from the B15 side view: jaw line near 132 cm, so about 22.9 cm and 6.8 heads. No head change now; P15 reports the method.

Star decisions (repair round 15):
1. Pose first. Helper P15 (opus, medium, the only editor driver) bakes a NEW animation `/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3m`: elderly S-curve (thoracic flexion, small posterior pelvic tilt), rounded dropped shoulders, arms close (abduction 6-9 deg, wrists 0-5 cm in front of the hip line), relaxed finger cascade with slow finger life. Nape rule stays: a clean nape wins over a posture number. v3k is not changed.
2. Garment shape second, in Blender, in parallel. Helper G15 makes v15 source garments: blouse and cardigan front hang from the bust apex (no underbust recess, no valley between two points, one soft low front), slimmer cardigan sleeve and soft dropped shoulder (max width 40 cm or less), relaxed straight trousers (hip +6 to +8 girth, thigh about 62, knee about 50, hem about 45, straight fall from buttock and thigh). No editor work by G15; the import comes after P15.
3. Body mesh: NO change in this round (star decision). Reason: she is always clothed, a garment that hangs like cloth hides the young bust, and a body re-import is the highest crash risk (crash count 1 of 3). Decide again after the new proofs. If the bust still reads young, the next step is a new body asset under `_Local` with a lower, wider, softer bust.
4. Short arms: noted as an open fault. No bone or scale change now.
5. Then: import v15 garments, new proofs on v3m, own look, one full clip, send to the user with the fault list. Skin round stays after this.

## Characters 7: star verdict on pose v3m (2026-11-24 ~05:16)

Looked at `_local\characters\clips\p15_pose\p15_before_after_left.png` and `p15_contact.png` myself. Log: `_local\characters\drafts\animtest\P15_pose.md`. Assets saved by P15: `RT_AS_RelaxedIdle_R3_v3m`, `LS_Clip24_v3m`, `LS_Clip24_Blink_v3m`. No crash (1 of 3), no refused call.

Star verdict v3m: PART. Better: arms closer (left wrist 12.7 to 5.6 cm in front of the hip), shoulders rounder (protraction 4.5 / 3.0), fingers relaxed and alive, breathing 18.5 per minute, nape clean. FAIL: the trunk is still one straight line, now tilted 5 deg forward; head pushed forward (CVA 35.5, occiput to wall 14); buttock still the rearmost point (3.2 cm); surface kyphosis 10.9 (bones bend 23). New fault: grey patch at the left armpit through the cardigan. Old faults stay: trousers read as leggings, dark specks on the trousers, shade line under the bust.

Head size closed: the bake has head scale 0.94 (older star decision; reference head 22.9, baked 21.8 by the vertex-to-chin method, about 7.1 heads). The 7.58 of A15 came from a different method (head axis). No head change.

Star decisions:
- Pose pass 2: helper P16 (opus, medium, only editor driver) bakes NEW `RT_AS_RelaxedIdle_R3_v3n`: sway-back kyphotic stance (pelvis tucked 8-10 deg and 2-4 cm forward, lumbar back, thoracic flexion 30-34 deg), upper back the rearmost point, lean 0-4 deg, CVA 38-46. Nape rule stays first. It also finds the cause of the armpit patch.
- Garment addition sent to G15: a soft round upper-back dome in the v15 cardigan back (max +2.0 to +2.5 cm at z 114-120, no change at the collar or nape), back falls straight to the hem.

## Characters 7: star verdict on garments v15 (2026-11-24 ~05:23)

Own look at full size (g15_cmp_test_torso_left, after_test_back, g15_cmp_rest_torso_tq, g15_cmp_test_legs_back, g15_cmp_rest_legs_left).

- Cardigan v15: FAIL. Good: softer low front, less bust shelf, slimmer sleeve, rounder back. Faults: horizontal ridge band on the upper back; a step where the back dome starts near the shoulder blade (side view); jagged silhouette at both armpit sides (back view, test pose); grey gap between sleeve and trunk at the armpit (side view, test pose); crease under the bust in the test pose (old); small dent at the shoulder cap.
- Trousers v15: PART. Good: straight leg, more ease, reads as trousers and not leggings. Faults: bulge at the front of the upper thigh; break at the back of the knee; twist folds below the buttock on one leg; poke-through in the test pose worse than v13 (-1.29 cm, 168 verts).
- Blouse v15: PART. Front targets not met (2.62-2.98 vs 2.5). It is mostly under the cardigan. No more work this round, unless G16 has time.

Decision: do not import v15. One Blender repair pass G16 makes v16 (new folder, v13/v14/v15 stay). Priority: (1) cardigan back = one smooth surface, no ridge, no step, no jag at the armpit; if the dome cannot be smooth, make it lower and wider; (2) trousers: no poke-through, no thigh bulge, clean knee back, no twist folds; (3) shoulder cap dent; (4) crease under the bust. G16 runs in parallel with P16 (Blender only, no editor call). Import waits for P16 to finish. If v16 still shows a fault, the import uses the best garment of each kind (v14, v15 or v16) and the fault goes in the list.

## Characters 7: star verdict on pose v3n (2026-11-24 ~05:33)

Own look at full size (p16_before_after_left.png, nape_r6_f150.png). P16 log: `_local\characters\drafts\animtest\P16_pose.md`.

- v3n is the pose for the proofs. Verdict PART, clearly better than v3k and v3m. The trunk is upright, the upper back is round and is the rearmost point, the buttock is not prominent, the belly is forward, the head is forward of the trunk. It reads as an old woman.
- Numbers f150 (v3k / v3m / v3n): lean 1.4 / 5.0 / -0.1; kyphosis 7.0 / 10.9 / 18.9; occiput to wall 13 / 14.0 / 10.7; buttock behind upper back 4.9 / 3.2 / 0.7; CVA 41.2 / 35.5 / 37.2; wrist forward of hip 7.4 / 5.6 / 3.6.
- Not at target, accepted for this round: kyphosis 18.9 (target 40-55; the nape rule stops more bend; the cardigan back shape adds the rest), CVA 37.2 (inside the anthropometry band 36-46), right knee 7.0, protraction by the A15 method went down to 0.5 / -1.0 (the pelvis moved forward, so the method reads low; the shoulders look rounded in the picture).
- Open faults: grey patch at the left armpit = the BODY shows through the cardigan (P16 test: cardigan only clean, cardigan + blouse clean, cardigan + body grey patch). Repair goes to the garment (more armpit clearance in v16) and, if still visible, a small pose change. Collar edge saw-tooth and hair cards at close range: deferred, as before.
- No third pose pass now. Next: v16 garments, import, proofs on v3n.

## Characters 7: star verdict on garments v16 (2026-11-24 ~05:54)

Own look at full size (g16_cmp_test2_back, g16_cmp_test2_torso_left, g16_cmp_test2_legs_left; test pose 2 = v3n offsets). Log: `_local\characters\drafts\animtest\G16_garments.md`.

- Cardigan v16: PART, good for import. The back is one smooth round surface; ridge, step and shoulder dent are gone; no gap at the armpit in Blender. Stays: hard crease line under the bust (old), small notch at one armpit silhouette, red specks at the back collar (old).
- Trousers v16: PART, good for import. Smooth front thigh, no twist, no trunk/leg poke-through; a soft break stays behind the knee.
- Blouse v16: armpit clearance better on the left (-0.44 to +0.09 cm).
- Armpit: the cardigan is 0.7-1.0 cm inside the body at the armpit in the v3n pose. G16: not repairable in the garment (the arm-trunk skin gap is 0.01-0.22 cm). Star decision: the torso and upper arms of the body are always under cloth, so the first repair is to hide that body zone (mask on a per-actor material instance under `_Local`, no change of a saved body asset). Second choice: a small arm pose change in a new bake. More abduction is the last choice (the user disliked arms off the body).

Decision: import v16 (cardigan, trousers, blouse) to `/Game/_Local/Garments/v16/`, proofs on v3n, then one full clip.

## Characters 7: star verdict on proofs E16 (v3n + v16) (2026-11-24 ~06:08)

Own look at full size (e16_before_after_left, e16_contact, a_f150_front, e16_underbust_f150). Log: `_local\characters\drafts\animtest\E16_import.md`. Assets: `/Game/_Local/Garments/v16/SKM_Maria_{Cardigan,Trousers,Blouse}_v16` (on the actors now). A transient armpit hide mask is ON on the Body MID (not saved; `e16_settex(None)` removes it).

- Posture and silhouette from the side and the back: PART, clear progress. Round upper back, upright trunk, belly forward, straight trousers.
- Cardigan front: FAIL, and it is the area that the clip shows most. A hard crease under the bust, and below it a flat box-shaped plateau with hard edges (front view: a rectangle from the underbust line to above the hem). The bust still reads as two round, high domes with a hard shade line below. This is not cloth.
- Small: armpit slivers at f150 (close views only), spiky knit normals at the right armpit, notch at the back left armpit seam, cream band at both heels, dark speck on the trousers (old), red specks at the back collar (old).
- An interim picture (e16_before_after_left.png) went to the user with an honest note. No clip yet: a clip with this cardigan front is not good to send as a result.

Decision: one more Blender pass G17 for the cardigan only (v17). Method: edit the shape in the v3n pose (pose-space) and bring it back to rest with inverse skinning, so the front panel is a smooth drape from the bust to the hem in the pose that the clip shows: no crease, no plateau, one low soft bust mass. Then a short editor step: import cardigan v17, proofs, full clip.

## Characters 7: star verdict on cardigan v17 (G17) (2026-11-24 ~06:18)

Own look at full size (g17_cmp_q3, g17_cmp_front, g17_cmp_left, g17_flexp4_q3). Verdict: PART, no import yet.
- Box plateau: FIXED. The belly is one smooth round surface.
- Underbust crease: PART. At v3n a soft pinch line stays, it runs to the placket. At thoracic +4 deg it is a hard crease again. Cause (G17): a skinning fold between spine bones, not a shape fault. G17 did not change the weights.
- Bust: PART. Side view: a firm round dome, then a hollow, then the belly. Cloth does not hang like that; it bridges the hollow.
- Hem lip: PART, small.
Decision: one more Blender pass (same helper, output v18, v17 kept): (1) smooth the front-panel skin weights along the trunk so the fold cannot form; (2) bridge the hollow between bust and belly and between the two bust sides in pose space (convex profile per column), then inverse LBS with the new weights. Import to the editor only after my look at v18.

## Characters 7: star verdict on cardigan v18 (G17 second pass) (2026-11-24 ~06:46)

Own look at full size (g18_cmp_q3, g18_cmp_front, g18_cmp_left, g18_flex_q3). Verdict: good for an editor import; not final.
- Wide underbust fold: gone at v3n. A short pinch stays at the placket below the bust (small; visible at -4, +4, +8 too).
- Side view: the hollow between bust and belly is soft now; one continuous front line. The bust is still firm and high (body mesh, open fault).
- Plateau: stays fixed. Hem lip: small, stays.
- Risk to check in the editor: more blouse pokes at the V-neck (h 102-107) by numbers; not visible in Blender.
Decision: import cardigan v18 (editor helper E18), proofs on v3n, own look. If the front passes at clip distance, render the full clip. No more Blender pass before the clip unless the editor shows a clear fault.

## Characters 7: star verdict on proofs E18 (cardigan v18 in the editor) (2026-11-24 ~06:50)

Own look at full size (e18_cmp_front, e18_cmp_underbust, e18_clipcam_f150). Verdict: FAIL. v18 is not used.
- Plateau and hard crease of v16: gone. But two large cream patches show at the lower bust (blouse through the cardigan), a ledge on her left upper bust, white specks at her left side, ripples on the belly.
- Blender did not show the patches. Probable cause (my reading): the Blender test pose is not the true editor pose, and the v18 weight change makes the cardigan move differently from the blouse. Blender numbers did warn (blouse pokes up; body poke -1.9 cm).
- Lesson: no garment weight change without the true editor bone transforms; a poke count that goes up is a FAIL before import.
Decision: (1) import cardigan v17 now (v16 weights, shape change only) and make the same proofs; (2) dump the true component-space bone transforms of v3n at f0/150/240 for a later Blender pass. The clip camera is a head-and-shoulders frame: the front fault does not show there, but full-body stills must show the posture to the user.

## star verdict on cardigan v17 in the editor (E18 second step) (2026-11-24 ~06:56)

Own look at full size: `v17_cmp_front.png`, `v17_cmp_underbust.png`, `v17_full_q3_f150.png` (all in `_local\characters\clips\e18_proofs\`).

- PART. v17 is better than v16 and has no new fault. It stays on the actor.
- SOLVED: the box plateau on the belly is gone. No blouse show-through. The front panel is one smooth surface.
- FAIL (still open): a hard horizontal crease below the bust, on each side of the placket, at f0, f150 and f240. From 3 m it shows as a shade line. A knit cardigan hangs from the bust; it does not fold in below it.
- Still open, same as v16: bust high and round with two domes (body mesh), a small ledge above the hem band, the hem band reads as a ring, dark knit stripes at the top button.
- Posture in the full-body 3/4 still: a plausible elderly stance (slight round upper back, arms near the body, straight trousers). Hands look large and smooth. Slippers look flat-lit.

Decision (star):
1. Render the full clip 0-311 now on pose v3n with cardigan v17 (one editor driver). The clip camera is head-and-shoulders; the crease is below the frame.
2. In parallel, Blender only: cardigan v19, SHAPE ONLY, v16 weights, built against the TRUE editor pose (`_local\characters\export\garments\v17\ue_pose_v3n_f{0,150,240}.json`, `ue_refpose.json`). Target: no crease below the bust at the true f0/f150/f240 poses, cardigan at least 0.3 cm outside the v16 blouse in the true posed state, no poke count goes up. No weight change. If the numbers or the renders are not better than v17, no import.
3. The user gets the clip and full-body posture stills with the full fault list. The crease is on that list unless v19 passes in the editor.

## star verdict on clip v5 (E19: pose v3n, cardigan v17, garments v16) (2026-11-24 ~07:07)

Own look: QC sheet `_local\characters\clips\qc\Maria_clip_v5.sheet.jpg`, frames `clip_v5\frames\f_0100.png` and `f_0240.png` at full size, posture sheet `clip_v5\posture_sheet_v3n.png`, compare `clip_v5\collar_v4_v5.png` (v4 | v5, frame 240). Files: `_local\characters\clips\Maria_clip_v5.mp4`, `Maria_clip_v5_grade.mp4` (13.0 s, 312 frames, QC PASS, no audio). Log `E19_clip.md`. No refusal, no crash, end state verified.

- Correction: the clip is NOT only head-and-shoulders. It has a full-body shot (0-3.5 s), a mid shot (3.5-7.3 s) and a close shot (7.3-13 s). The crease below the bust shows in the mid shot.
- Posture (wide and mid shot, posture sheet): PART, better than v4. Head a little forward, soft round upper back, belly forward, arms near the body. Upper back still straighter than the target.
- FAIL, and WORSE than v4 in the close shot: the blouse collar. The neck opening is wider; a flat pale pink patch of body skin shows below the neck (the body-mesh chest skin does not match the neck skin of the head mesh); the inner collar edge on her right is ragged (the forward neck of v3n cuts the collar); her left collar wing has a jagged edge. Cause (my reading): pose v3n moved the neck forward; the blouse collar was not refitted to the true pose.
- Other faults seen: crease below the bust (mid shot), hem band as a ring, armpit patch on her right side view, dark blotch on the trousers at her right hip (back view), horizontal bands on the trouser thighs, red specks at the back collar, large smooth hands, flat slippers, hair cards at the crown.

Decision (star):
1. Blouse v19 in Blender, SHAPE ONLY (v16 weights), against the true editor pose: collar clear of the neck at f0/f150/f240, and the neckline closed higher (as with the top button closed) so that no body-mesh chest skin shows. Change only above the cardigan V (collar, collar stand, top of the placket). This is a costume choice inside the script target (cream blouse); it also hides the neck seam.
2. Cardigan v19 continues (G19).
3. The user gets clip v5 and the posture sheet NOW as a progress report with this fault list. A v6 clip follows after the two repairs pass in the editor.

## star verdict on cardigan v19 (G19, Blender, true pose) (2026-11-24 ~07:09)

Own look: `_local\characters\clips\g19_garments\g19_cmp_q3.png`, `g19_proof_pose.png`.

- GAIN: the Blender rig now uses the true editor pose and reproduces the editor (v17 crease and v18 blouse patches both show in Blender). From now on a Blender proof at true f0/f150/f240 is a valid gate before an import. Loader: `_local\characters\scripts\v3_scratch\g19\g19lib.py`.
- v19: FAIL, no import. No count went up, but the sharp fold line below the bust stays on both sides of the placket. An outward smooth does not remove a fold line.
- Note: about 12 %% of the blouse v16 front normals point inward; poke counts against the blouse by normal sign are not reliable. Use a signed distance from the body core.
- Decision (star): cardigan v20, shape only, v16 weights. Rebuild the band from the bust apex row to the belly row as a new smooth surface (loft per column in true f150 space, C1 at both ends, soft taper to the side seams), then inverse skinning. Gate: no fold line at true f0/f150/f240 in Blender renders, then editor import.

## star verdict on cardigan v20 (G21, Blender, true pose) (2026-11-24 ~07:15)

- v20: FAIL, no export, no import. Helper report only; no render exists.
- Cause found (gain): at true f150 the v17 cloth on one front side folds over itself at the crease. Two layers (rest height about 99-101 and 105-106) land on the same posed place. The forward spine bend of pose v3n compresses the front cloth and the skin fold shows as the crease. A posed-space height field mixes the two layers and makes crossings.
- Second cause of the failure: the multi-pose least-squares inverse left 3-4 cm residual.
- Decision (star): one more pass, cardigan v21. Targets per VERTEX with the rest-space parameter (column, rest height), not a posed height field. Exact single-pose inverse at f150 (residual 0), then check f0 and f240. If v21 fails, v17 stays for clip v6 and the crease goes on the fault list for the user.

## User instruction, verbatim (typed to characters 7, 2026-11-24 ~07:17)

> After v6 is finished, stop I will get some feedback on it and then get back to you.

Star reading: finish the repairs in work and clip v6, send v6 with the honest fault list, then STOP. Start no new round (no skin round, no more repair passes) until the user gives the feedback.

## blouse v19 collar (G20) and the bound for clip v6 (2026-11-24 ~07:19)

- Blouse v19 (G20, Blender, true pose): FAIL by the helper's own look; the star did not look yet. Neckline closed and symmetric, collar pokes down from about 1500 to 20, but new blouse fragments come through the cardigan on the upper chest, and the f240 close view shows a flap, a floating piece and a bumpy wing edge. Cause per helper: the angle remap also moved the blouse body. No import. Log: `_local\characters\drafts\animtest\G20_blouse.md`.
- Bound (star decision, the user waits for v6): one more collar pass (G23: collar island only, cardigan in the push pass) and the cardigan v21 pass that runs now. Then clip v6 with the garments that passed. A failed repair stays on the fault list. If no repair passes, no copy of v5 is rendered: the user gets that fact and the fault list.
- Handoff: characters 7 -> characters 8, file `_local\characters\drafts\animtest\HANDOFF_characters8.md`. Helper G22 still runs inside characters 7; characters 7 forwards its report.

## Characters 8: star verdict on cardigan v21 (G22, Blender, true pose) (2026-11-24 ~07:21)

Own look at full size: `_local\characters\clips\g22_garments\g22_cmp_front.png`, `g22_cmp_q3l.png` (v17 | v21, true f150). Log: `G17_garments.md`, section v21.

- v21: FAIL, no export, no import. The long crease line below the bust is mostly gone, but new faults are worse than the crease: broken lumps at both side seams (they cut the silhouette), a short pucker at each side of the placket at the old crease row, a vertical hollow below her left bust, 151 new self-crossings at rest.
- Gain: the per-vertex loft with the rest-space parameter opens the fold (self-crossing pairs at f150 352 -> 65). A later pass can build on it (narrow side taper, wider placket taper).
- Decision (star, inside the bound): no more cardigan pass before clip v6. Cardigan v17 stays on the actor. The crease below the bust stays on the fault list.
- Characters 8 took over from characters 7 at ~07:19. Collar helper G23 (blouse v20, collar island only) runs in Blender.

## Characters 8: star verdict on blouse v20 collar (G23, Blender, true pose) (2026-11-24 ~07:28)

Own look at full size: `_local\characters\clips\g23_garments\g23_cmp_f240_close.png`, `g23_cmp_f240_close_q3.png`, `g23_cmp_f150_front.png`, `g23_cmp_back.png`, `g23_collar_macro.png` (v16 | v20 try 2). Log: `_local\characters\drafts\animtest\G23_blouse.md`. Also the G22 relay from characters 7 arrived (~07:25; same result as my look). One try to archive characters 7 was refused by the app (live work); no retry.

- Helper verdict: FAIL at its gate, no FBX. Star verdict by own look: PART, good for an EDITOR PROOF, not final.
- Better than v16, clearly, in the views that the clip shows (front and 3/4, close and mid): the neckline is closed and symmetric, the neck does not cut the collar, the large skin patch below the neck is closed to a narrow slit, the wing edges are clean. Only the collar island moved (7912 vertices); all other blouse vertices moved 0.0 cm; no weight change.
- Still wrong: a narrow skin V with white placket fragments below the collar closure; her right inner collar stand is crumpled (same as v16); surface ripples on her left wing (same as v16); the top edge of the stand at the BACK stands up and is lumpy (worse than v16; clip v5 has no back view and no shot of the nape).
- The count card_in_blouse went up (721 -> 887 at f150). Star reading: the count is not valid here. Only the collar island moved, the collar wings lie on top of the cardigan by design, collar_in_card went down (222 -> 107), and no blouse fragment shows through the cardigan in f150 front or 3/4. The rule "a count that goes up is a FAIL before import" was made for a weight change of a whole panel (v18).
- Decision (star, inside the bound; no new repair pass): export v20 from the saved rest shape, deferred import as a NEW asset `/Game/_Local/Garments/v20b/SKM_Maria_Blouse_v20`, proofs at the clip camera against the v5 frames. Gate = my look at the editor proofs: if the close shot is not clearly better than v5 with no new visible fault, blouse v16 goes back on the actor and v5 stands (no clip v6). If it passes, render clip v6 (pose v3n, cardigan v17, trousers v16, blouse v20, footwear v14).

## Characters 8: star verdict on blouse v20 in the editor (E20 proofs) (2026-11-24 ~07:36)

- Looked at myself, full size: `e20_cmp_collar_f0240.png`, `e20_cmp_collar_f0290.png`, `e20_cmp_f0240.png`, `e20_cmp_f0130.png`, `e20_cmp_f0040.png`, `e20_collar_q3r.png` (all in `_local\characters\clips\e20_proofs\`).
- Verdict: PART, gate PASSED. Blouse v20 stays on the actor. Clip v6 is ordered: pose v3n, cardigan v17, trousers v16, blouse v20, footwear v14.
- Better than v5 in the clip views: the collar closes at the front; the large pink skin patch below the neck is gone (close shot f240, f290; mid shot f130). Full body f40: no visible change, nothing worse.
- Faults that stay (fault list, not repaired): a small ragged pink slit with white fragments below the collar closure, above the top button; saw-tooth inner collar stand on her right with skin in the notches (v5 had it too, larger); cardigan shows a stepped block artefact on her right shoulder in the macro still (not a clip view; not new).
- Nothing new that is worse than v5. No blouse through the cardigan in the clip views.
- Editor end state after step A verified by helper E20; no crash (count stays 1 of 3); `git status --short` = the three known lines.

## User message to characters 8 (2026-11-24 ~07:42), verbatim

> I need you to give me that final clip once this is finished and then stop working. I have to go take it to my team and then get some feedback

- Star reading: send clip v6 when the render is done and I have looked at it, with the fault list. Then stop. No new round until the user comes back with the team feedback.

## User message to characters 8 (2026-11-24 ~07:43), verbatim

> Also, if you think Marvelous will help, then I'm happy to look into getting a subscription for that. Will you be able to run it

- Note: this is an offer to look at a purchase, not an approval. Marvelous Designer stays not approved until the user says that it is bought and installed.

## Characters 8: star verdict on clip v6 (2026-11-24 ~07:49)

- Clip v6 = pose v3n, cardigan v17, trousers v16, blouse v20, footwear v14. Files: `_local\characters\clips\Maria_clip_v6_grade.mp4` (sent to the user), `Maria_clip_v6.mp4`, frames in `clip_v6\frames\` (312), QC sheet `clips\qc\Maria_clip_v6_grade.sheet.jpg`. QC: PASS, only the expected "no audio stream" warning.
- Looked at myself, full size: QC sheet, `f_0050`, `f_0170`, `f_0240`, `f_0305`.
- Verdict: PART. Better than v5 only at the collar (closed at the front, the large skin patch is gone). All other faults of v5 stay. Not photoreal yet.
- Fault list given to the user: small ragged pink slit below the collar closure; ragged inner collar edge on her right; crease below the bust (cardigan v21 FAILED, v17 stays); bust high and round; upper back straighter than the target; hem ring; large smooth hands; flat slippers; small mark on the trousers at her right hip; trouser bands; hair cards at the crown; skin patch with a hard edge on her left cheek; no back view (back of the collar not shown).
- Editor end state verified by helper E20 after the render; no crash (count stays 1 of 3); nothing saved; `git status --short` = the three known lines.
- STOP per the user's words. No new round until the user comes back with the team feedback. Open offer from the user: Marvelous Designer subscription (not approved, not bought; star advice: start with the 14-day trial; a person makes the patterns, the star chat does fit, export and Unreal work).

## User message to characters 8 (2026-11-24 ~08:02), verbatim

> Can the entire thing not be done in Blender from scratch by you? Also, I thought you installed Blender, but I don't see it on the computer

- Star answer: Blender is on the computer as a portable copy (`C:\Users\homie\Tools\Blender\blender-4.5.16-windows-x64\blender.exe`, checked, version 4.5.16 LTS); it has no Start menu entry because no installer ran. Garments: yes, a full rebuild in Blender with pattern panels and the Blender cloth simulation is possible and not yet tried (all passes so far changed the shape of hand-made meshes). Whole character: no; face, skin, hair and rig stay MetaHuman in Unreal. Star advice: test the Blender cloth method on the cardigan first, before a Marvelous Designer purchase.
- OPEN QUESTION for the user: start the Blender cloth test for the cardigan now, or wait for the team feedback? No work starts before the answer (the user's stop stays).

## User message to characters 8 (2026-11-24 ~08:05), verbatim

> I saved the level as maria clothing test. Turning off, we will continue later

## Characters 8: state at the stop (2026-11-24 ~08:05)

- The user saved the work scene (was the transient map `/Temp/Untitled_1`) as `Content/Maria_clothingtest.umap`. It is the user's file: no overwrite, rename, delete or save by a session without the user's word. Ask the user at the next start if the star chat may open it and work in it.
- `git status --short` now has FOUR expected lines: ` M Config/DefaultEngine.ini`, `?? Content/Characters.umap`, `?? Content/Maria.umap`, `?? Content/Maria_clothingtest.umap`.
- The user turns the computer off (the user's own close of the editor; not a crash; crash count stays 1 of 3).
- CHECK AT THE NEXT START, read-only, before any editor work: (1) is the editor open and which map is loaded; (2) all `G_*` Python globals are lost after a restart; (3) the armpit mask r13e was a transient texture (Texture2D_14): it must be set again with `e16_settex`; (4) the face mode and the sequence `LS_V3Proof` state (frame 150) must be set again; (5) `/Game/_Local/Garments/v11/Mat/M_H4_Cloth` was dirty and must never be saved by a session: check its file time to see if the close dialog saved it, and report it; (6) garments on the actors should be blouse v20, cardigan v17, trousers v16, footwear v14.
- Open and NOT answered: start the Blender cloth test on the cardigan (star advice: yes, before a Marvelous Designer trial). The user said "we will continue later": no work until the user types.
- Delivered: clip v6 (`_local\characters\clips\Maria_clip_v6_grade.mp4`) with the fault list. The user takes it to the team for feedback. Append the feedback verbatim here first.

### User, 2026-12-10 (GitHub for the MacBook)
> "So I took this to the MacBook and just migrating the whole project there by asking it to look at this chat but it didn't quite come through properly are you able to create a repo or a branch or something on my GitHub so that I can ask my MacBook to refer to that and then build everything based on that?"

### User, 2026-12-10 (branch on the org repo)
> "Create a branch on this one that'll be even better
> https://github.com/RMIT-VE-LearningExperience/wattleview-grove-dementia-vr
> To access it via different GitHub accounts, so ask me for credentials or whatever you need"

Star note: the org repo is PUBLIC. Homie-7 has READ only. A push needs the user's other account (the user signs in; no session types a credential). Everything on the branch becomes public, so the star asks for a go-ahead before the push. Branch built locally in a separate worktree: `macbook-handoff` (main checkout unchanged).
