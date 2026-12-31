#!/bin/bash
# Kör hela H-LAR-2 på riktiga data, bara om koden är den låsta. bash kor2.sh <panel.pkl> <pylib> <h_lar_1> <h_lar_2> <yahoo_extra> <utmapp H-LAR-1> <utmapp>
set -e
P=$1; L=$2; K1=$3; K2=$4; X=$5; U1=$6; U2=$7
(cd "$K2" && sed -n '/# Regler och kod/,/# Från H-LAR-1/p' MANIFEST_SHA256.txt | grep -v '^#' | sha256sum -c --quiet -)
mkdir -p "$U2"
for d in motor fall kontroll-motor kontroll-fall grupper; do python3 -I "$K2/ny.py" "$P" "$L" "$K1" "$X" "$U2" $d; done
python3 -I "$K2/doma2.py" "$L" "$K1" "$U1" "$U2"
python3 -I "$K2/kontroll2.py" "$P" "$L" "$K1" "$K2" "$X" "$U1" "$U2"
echo KLART
