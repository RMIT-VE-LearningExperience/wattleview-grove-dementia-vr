#!/bin/zsh
# wait.sh [seconds] : waits for the end of a motion.py job
S=/path/to/CharacterDesign/Saved/motion.status; for i in {1..${1:-100}}; do grep -qE "DONE|FAIL" $S && break; sleep 1; done; cat $S; echo
