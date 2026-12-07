#!/bin/bash
cd ~/agony/data/meta
curl -sL -A 'agony-cipher-research/0.1' https://chroniclingamerica.loc.gov/data/ocr/metadata/ | grep -oE 'href="[^"]+\.json"' | sed 's/href="//;s/"//' > list.txt
while read f; do [ -s "$f" ] || { curl -sfL -A 'agony-cipher-research/0.1' -o "$f" "https://chroniclingamerica.loc.gov/data/ocr/metadata/$f"; sleep 0.15; }; done < list.txt
echo DONE
