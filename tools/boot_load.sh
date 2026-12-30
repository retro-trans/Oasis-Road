# boot the current build and load the first save: sh tools/boot_load.sh <version> [play tokens]
V=$1; shift
py -3.11 tools/play.py stop >/dev/null 2>&1
py -3.11 tools/play.py "boot:work/output/Oasis Road (English v$V).cue" fast wait:3500 start:80 wait:1500 circle:80 wait:1200 circle:80 wait:1500 circle:80 wait:3000 "$@" | tail -1
