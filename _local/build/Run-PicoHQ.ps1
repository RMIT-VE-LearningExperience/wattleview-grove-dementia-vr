# Local wrapper (not in git). Runs the team's Scripts\Build\Build-PicoHQ.ps1
# with the two UAT flags that the repository CLAUDE.md (step 7) requires on a
# PC with no C++ toolchain:
#   -nocompileeditor  -unrealexe="UnrealEditor-Cmd.exe"
# The team script is not changed. A patched copy is made again on each run, so
# it stays in step with the team script.
[CmdletBinding()]
param(
    [ValidateSet("Development", "Shipping")]
    [string]$Configuration = "Development"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$source = (Resolve-Path (Join-Path $PSScriptRoot "..\..\Scripts\Build\Build-PicoHQ.ps1")).Path
$text = Get-Content -LiteralPath $source -Raw
$needle = '"-utf8output"'
$count = [regex]::Matches($text, [regex]::Escape($needle)).Count
if ($count -ne 1) {
    throw "Expected one $needle in $source; found $count. Check the team script."
}

# Third local flag (2026-11-23): give the cook a console variable file that
# sets r.DumpShaderDebugInfo=0. Reason: the engine default (2) makes the cook
# compile a failed shader again to write debug files. For the material
# M_StdTranslucentFrostedGlass (used by HospitalRoom.umap; it cannot compile on
# the mobile forward renderer) that retry never ends on this PC. With 0 the
# cook reports the failure one time, uses the default material and continues.
# The file is copied to a path with no space, because UAT passes the option on.
$cvarSource = Join-Path $PSScriptRoot "cook_cvars.ini"
$cvarDir = Join-Path $env:LOCALAPPDATA "WattleviewGrove"
New-Item -ItemType Directory -Path $cvarDir -Force | Out-Null
$cvarTarget = Join-Path $cvarDir "cook_cvars.ini"
Copy-Item -LiteralPath $cvarSource -Destination $cvarTarget -Force
if ($cvarTarget -match "\s") {
    throw "The path of the cook cvar file has a space: $cvarTarget"
}

$extra = $needle + "`r`n    `"-nocompileeditor`"`r`n    `"-unrealexe=UnrealEditor-Cmd.exe`"`r`n    `"-AdditionalCookerOptions=-cvarsini=$cvarTarget`""
$patched = $text.Replace($needle, $extra)
$target = Join-Path $PSScriptRoot "Build-PicoHQ.local.ps1"
Set-Content -LiteralPath $target -Value $patched -Encoding UTF8

$logDir = Join-Path $PSScriptRoot "logs"
New-Item -ItemType Directory -Path $logDir -Force | Out-Null
$log = Join-Path $logDir ("pico-hq-" + (Get-Date -Format "yyyyMMdd-HHmmss") + ".log")
Write-Output "Log: $log"

& $target -Configuration $Configuration | Tee-Object -FilePath $log
