#!/usr/bin/env bash
# Regenerates public/characters/** from the approved sheets in assets-src/.
set -euo pipefail
cd "$(dirname "$0")/.."
C=public/characters
T=$(mktemp -d)
rm -rf "$C"
cut() { python3 -I scripts/cut_poses.py "$@" > /dev/null; }
cut assets-src/bento-sheet.webp $C/bento welcome,proud,fake-faint,thinking,cheering,missed-you,laughing,wink
cut assets-src/kennedy-sheet.webp $C/kennedy curious,confused,mind-blown,laughing,impressed,skeptical,phone,hyped
cut assets-src/brothers-lineup.webp "$T/lineup" paulo,mario,gustavo
cut assets-src/brothers-reactions.webp "$T/react" p-telling,p-so-sure,p-caught-wrong,p-right,m-telling,m-so-sure,m-caught-wrong,m-right,g-telling,g-so-sure,g-caught-wrong,g-right
# Roxanne's sheet: the 3/4 and side views touch, so they come out as one shape; only front and close-up are used.
cut assets-src/roxanne-sheet.png "$T/rox" front,side-merged,back,close
mkdir -p $C/roxanne && cp "$T/rox/front.webp" "$T/rox/close.webp" $C/roxanne/
for pair in p:paulo m:mario g:gustavo; do
  k=${pair%%:*}; n=${pair##*:}
  mkdir -p $C/$n
  cp "$T/lineup/$n.webp" $C/$n/standing.webp
  for r in telling so-sure caught-wrong right; do cp "$T/react/$k-$r.webp" $C/$n/$r.webp; done
done
rm -rf "$T"
echo "$(find $C -name '*.webp' | wc -l) poses in $C"
