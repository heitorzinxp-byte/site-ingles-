#!/usr/bin/env bash
# Regenerates public/characters/** from the approved sheets in assets-src/.
set -euo pipefail
cd "$(dirname "$0")/.."
C=public/characters
T=$(mktemp -d)
rm -rf "$C"
cut() { python3 -I scripts/cut_poses.py "$@" > /dev/null; }
cut assets-src/bento-sheet.png $C/bento welcome,proud,fake-faint,thinking,cheering,missed-you,laughing,wink
cut assets-src/kennedy-sheet.png $C/kennedy curious,confused,mind-blown,laughing,impressed,skeptical,phone,hyped
cut assets-src/brothers-lineup.webp "$T/lineup" paulo,mario,gustavo
cut assets-src/brothers-reactions.webp "$T/react" p-telling,p-so-sure,p-caught-wrong,p-right,m-telling,m-so-sure,m-caught-wrong,m-right,g-telling,g-so-sure,g-caught-wrong,g-right
# Model sheets (four views + close-up): only the front view and the close-up are used.
for who in roxanne vox maeve juno kai ozzie lola pemberton; do
  python3 -I scripts/cut_poses.py --turnaround assets-src/$who-sheet.png $C/$who > /dev/null
done
for pair in p:paulo m:mario g:gustavo; do
  k=${pair%%:*}; n=${pair##*:}
  mkdir -p $C/$n
  cp "$T/lineup/$n.webp" $C/$n/standing.webp
  for r in telling so-sure caught-wrong right; do cp "$T/react/$k-$r.webp" $C/$n/$r.webp; done
done
rm -rf "$T"
echo "$(find $C -name '*.webp' | wc -l) poses in $C"
