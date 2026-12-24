#!/bin/bash
# usage: hamta.sh URL FILNAMN   -> laddar ned till raw/ och loggar i RAW.csv
D=/tmp/claude-0/s/484125296427/scratchpad/tolv/G_GFIN
URL="$1"; F="$2"; UA="$3"
if [ -n "$UA" ]; then
 code=$(curl -sS -L -A "$UA" -o "$D/raw/$F.part" -w "%{http_code}" --max-time 180 "$URL" 2>/tmp/claude-0/s/484125296427/scratchpad/curlerr.txt)
else
 code=$(curl -sS -L -o "$D/raw/$F.part" -w "%{http_code}" --max-time 180 "$URL" 2>/tmp/claude-0/s/484125296427/scratchpad/curlerr.txt)
fi
if [ "$code" = "200" ] && [[ "$F" == *.pdf ]] && ! head -c 5 "$D/raw/$F.part" | grep -q "%PDF"; then code="200-men-inte-pdf"; fi
if [ "$code" = "200" ]; then
 mv "$D/raw/$F.part" "$D/raw/$F"
 sha=$(sha256sum "$D/raw/$F" | cut -d' ' -f1)
 ts=$(date -u +%Y-%m-%dT%H:%M:%SZ)
 [ -f "$D/RAW.csv" ] || echo "fil,webbadress,hamtad,sha256" > "$D/RAW.csv"
 grep -v "^raw/$F," "$D/RAW.csv" > "$D/RAW.tmp"; mv "$D/RAW.tmp" "$D/RAW.csv"
 echo "raw/$F,\"$URL\",$ts,$sha" >> "$D/RAW.csv"
 [[ "$F" == *.pdf ]] && pdftotext -layout "$D/raw/$F" "$D/txt/${F%.pdf}.txt" 2>/dev/null
 echo "OK $F $(stat -c %s "$D/raw/$F") bytes $(file -b --mime-type "$D/raw/$F")"
else
 rm -f "$D/raw/$F.part"
 echo "FEL $code $URL :: $(cat /tmp/claude-0/s/484125296427/scratchpad/curlerr.txt | head -2)"
fi
