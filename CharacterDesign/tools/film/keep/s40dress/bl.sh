#!/bin/zsh
nice /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P "$@" 2>&1 | grep -v -E "^(Fra:|Saved|Time|Blender|Info|$)|Rendering|Sample" 
