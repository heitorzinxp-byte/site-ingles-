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
# Expression sheets (2 x 4, same order as Bento's). Their poses touch, so they are cut by grid.
for who in maeve vox roxanne juno lola ozzie kai pemberton; do
  python3 -I scripts/cut_poses.py --grid 2x4 assets-src/$who-expressions.png $C/$who welcome,proud,fake-faint,thinking,cheering,missed-you,laughing,wink > /dev/null
done
# Pemberton's sheet has name plates touching the shoes: "thinking" is cut above its plate.
python3 -I -c "import sys; sys.path.insert(0, 'scripts'); from PIL import Image; import cut_poses as c; im = Image.open('assets-src/pemberton-expressions.png').convert('RGBA'); c.cut_region(im, (0.75, 0.0, 1.0, 535 / im.height)).save('$C/pemberton/thinking.webp', 'WEBP', quality=90, method=6)"
# Static: four views and five expressions.
cut assets-src/static-sheet.png $C/static front,side,back,three-quarter,selfie,annoyed,shy,laughing,ring-light
for pair in p:paulo m:mario g:gustavo; do
  k=${pair%%:*}; n=${pair##*:}
  mkdir -p $C/$n
  cp "$T/lineup/$n.webp" $C/$n/standing.webp
  for r in telling so-sure caught-wrong right; do cp "$T/react/$k-$r.webp" $C/$n/$r.webp; done
done
rm -rf "$T"
echo "$(find $C -name '*.webp' | wc -l) poses in $C"
python3 -I scripts/cut_cast_v2.py > /dev/null  # v2 sheets for Bento, Kennedy and the brothers replace their older poses
python3 -I scripts/cut_cast_v3.py > /dev/null  # v3 sheets: Roxanne, Ozzie, Juno, Kai, Pemberton, Lola, Static
