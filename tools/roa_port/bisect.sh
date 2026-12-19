#!/bin/bash
# usage: bisect.sh off <relpath>...   | bisect.sh restore | bisect.sh list
M="$(cd "$(dirname "$0")/../.." && pwd)"
B="$(cd "$(dirname "$0")" && pwd)/data/bisect_off"  # parked files; the game does not read tools/
cmd=$1; shift
case $cmd in
 off) for p in "$@"; do mkdir -p "$B/$(dirname "$p")"; mv "$M/$p" "$B/$p" && echo "deaktiviert: $p"; done;;
 restore) (cd "$B" && find . -mindepth 1 -type f | while read f; do mkdir -p "$M/$(dirname "$f")"; mv "$f" "$M/$f"; done); find "$B" -mindepth 1 -type d -empty -delete; echo "alles wiederhergestellt";;
 list) (cd "$B" 2>/dev/null && find . -type f | sed 's|^\./||' | cut -d/ -f1-2 | sort | uniq -c);;
esac
