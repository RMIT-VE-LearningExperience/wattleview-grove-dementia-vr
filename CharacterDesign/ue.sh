#!/bin/zsh
# usage: ue.sh "<python>"  (lib is on sys.path); prints the raw result only
cd /path/to/CharacterDesign
python3 live_unreal_exec.py --timeout 115 --code "import sys
p='$PWD/Content/Python/claude/lib'
if p not in sys.path: sys.path.insert(0,p)
import unreal
$1" | python3 -c "
import sys,json
d=json.load(sys.stdin); r=d.get('result') or d.get('message')
try: r=json.loads(r); r=r.get('raw_result') or r
except Exception: pass
print(r if isinstance(r,str) else json.dumps(r))"
