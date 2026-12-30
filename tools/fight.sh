# finish the current battle with cheats (docs/debug_tools.md): sh tools/fight.sh
for i in 1 2 3 4 5; do
 n=$(py -3.11 tools/mem.py win | grep -c "enemy [1-9]"); [ "$n" = 0 ] && break
 py -3.11 tools/play.py fast "8*circle:80,wait:350" wait:4200 >/dev/null
done
py -3.11 tools/play.py slow "4*shot,wait:700"
