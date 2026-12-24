#!/bin/zsh
# kullanim: bl.sh betik.py [argumanlar]
cd "$(dirname "$0")/blender" && /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python "$1" -- "${@:2}" 2>&1 | grep -vE "^Fra:|^Saved|^$|Blender quit|^Time:|^Blender 5|Dependency cycle"
