cd "$(dirname "$0")"
( sha256sum gen/*.py run.py; cd orig; sha256sum *.nl manifest.json ) > SHA256SUMS
date -u +%FT%TZ > FROZEN_AT
for g in $(python3 -c "import json;print(*dict.fromkeys(e['group'] for e in json.load(open('orig/manifest.json'))))"); do n=$(ls orig/$g*.nl|wc -l); echo "| $g | $n | \`$(grep -E "  $g([-.]|[12][.])" SHA256SUMS|sha256sum|cut -d' ' -f1)\` |"; done
echo manifest $(sha256sum orig/manifest.json); echo all $(sha256sum SHA256SUMS); cat FROZEN_AT
