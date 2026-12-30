#!/bin/sh
# boot a build and run to the first story scene:  sh tools/newgame.sh "<cue>" [more play.py tokens]
cue="$1"; shift
py -3.11 tools/play.py stop
py -3.11 tools/play.py "boot:$cue" fast start:200 wait:1500 start:200 wait:1500 down:150 wait:300 circle:150 wait:2500 circle:100 wait:200 up:80 wait:150 9*right:60,wait:60 shot circle:100 wait:1500 circle:100 wait:900 circle:100 wait:900 circle:100 wait:1800 "$@"
