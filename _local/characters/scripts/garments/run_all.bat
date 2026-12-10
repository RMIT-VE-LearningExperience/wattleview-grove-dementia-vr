@echo off
rem Builds every Maria garment, the check renders and the check sheet.
rem Body: the argument if given, else the MetaHuman export ..\..\export\MariaElder_body.fbx if it exists,
rem else the procedural stand-in body (built first).
rem   run_all.bat                          -> MetaHuman body (default) or stand-in
rem   run_all.bat "C:\path\to\Body.fbx"    -> that body
setlocal
set B=C:\Users\homie\Tools\Blender\blender-4.5.16-windows-x64\blender.exe
cd /d "%~dp0"
set BODYFBX=%~1
set BODYNAME=custom body
if "%BODYFBX%"=="" if exist "%~dp0..\..\export\MariaElder_body.fbx" (
    set "BODYFBX=%~dp0..\..\export\MariaElder_body.fbx"
    set "BODYNAME=MetaHuman body MariaElder_body.fbx"
)
set BODYOPT=
if not "%BODYFBX%"=="" set BODYOPT=--body "%BODYFBX%"
if "%BODYFBX%"=="" (
    set "BODYNAME=stand-in body"
    "%B%" -b -P make_body_standin.py || exit /b 1
)
echo Body: %BODYNAME%
"%B%" -b -P make_trousers.py -- %BODYOPT% || exit /b 1
rem the cardigan bakes at 2x (8192) and box-filters to 4096: needs ~13 GB RAM, ~3 min
"%B%" -b -P make_cardigan.py -- %BODYOPT% || exit /b 1
rem round 2: the blouse runs after the cardigan (it fits itself 6 mm inside the cardigan and cuts hidden faces)
"%B%" -b -P make_blouse.py -- %BODYOPT% || exit /b 1
"%B%" -b -P render_check.py -- --tag Maria_outfit_v2 --samples 64 %BODYOPT% || exit /b 1
python compose_sheet.py Maria_outfit_v2 Maria_outfit_check_v2.jpg "%BODYNAME%"
rem Round 3 (experimental, FAILED the stage gate - see drafts\garments\NOTES.md "Round 3"):
rem sewn-pattern cardigan cloth sim, CPU only, ~100 s. Off by default. Run with:  set R3=1 ^&^& run_all.bat
rem The round 2 garments above stay the shipped set. make_cardigan_sewn_finish.py is written but not run.
if "%R3%"=="1" (
    "%B%" -b -P make_cardigan_sewn.py -- %BODYOPT% --frames 120 || exit /b 1
    "%B%" -b -P render_check.py -- %BODYOPT% --order "_work/Cardigan_sim" --tag r3sim --samples 12 --cpu --scale 50 --views front,side,back,threequarter || exit /b 1
)
rem Round 3b: skin the garments above to the MetaHuman body skeleton -> export\garments\*_skinned.fbx (+ PNGs), ~30 s
if not "%BODYFBX%"=="" (
    "%B%" -b -P skin_garments.py -- --body "%BODYFBX%" || exit /b 1
    "%B%" -b -P check_skinned_roundtrip.py || exit /b 1
)
