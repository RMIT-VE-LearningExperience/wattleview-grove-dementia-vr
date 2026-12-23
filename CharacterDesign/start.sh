#!/bin/zsh
# Start the Stage 1 editor with nobody at the Mac: no "Restore Packages" dialog,
# no message boxes (-unattended), no crash report sent to Epic
# (Config/DefaultEditorSettings.ini). Ends when the connector answers.
# The restore list is moved aside, not deleted.
cd /path/to/CharacterDesign
L=~/Library/Logs/Unreal\ Engine/WattleviewStage1Editor/WattleviewStage1.log
if pgrep -f "MacOS/UnrealEditor .*WattleviewStage1.uproject" >/dev/null; then echo "ALREADY RUNNING"; exit 1; fi
R=Saved/Autosaves/PackageRestoreData.json
[ -f $R ] && mv $R Saved/Autosaves/PackageRestoreData.$(date +%Y%m%d-%H%M%S).bak
# The connector can not start while the old editor still holds its port.
for i in {1..45}; do netstat -an -p tcp | grep -q '[.]12029 ' || break; sleep 2; done
S=$(date +%s)
open -g -a "/Users/Shared/Epic Games/UE_5.7/Engine/Binaries/Mac/UnrealEditor.app" --args "$PWD/WattleviewStage1.uproject" -unattended
# Do not connect before the editor ticks: an early request stops the connector.
for i in {1..80}; do sleep 3
  [ $(stat -f %m "$L") -ge $S ] && grep -q "Leaving FEngineLoop::Init" "$L" && grep -qE "DerivedDataCache: Maintenance finished|\]\[ *[1-9][0-9]*\]Log" "$L" && break; done
sleep 14; ./ue.sh "print('READY')" 2>&1 | tail -1; echo "$(( $(date +%s) - S )) s"
