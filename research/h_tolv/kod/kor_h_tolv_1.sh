#!/bin/bash
# H-TOLV-1: den enda körningen efter låsningen. Kontrollerar först alla låsta filer mot LAST.sha256 och stannar vid minsta skillnad.
# bash kor_h_tolv_1.sh <paketmapp> <ny utmapp>
set -euo pipefail
P=$(cd "$1" && pwd); U=$2; K=$P/kod
[ -e "$U" ] && { echo "STOPP: utmappen finns redan. En körning gäller."; exit 1; }
(cd "$P" && sha256sum -c --quiet LAST.sha256) || { echo "STOPP: en låst fil är ändrad."; exit 1; }
mkdir -p "$U/dag" "$U/in" "$U/utan_nya"; U=$(cd "$U" && pwd); PY="python3 -I -W ignore"
# självtesterna, och motorn utan de nya tillstånden (måste ge v1.4 fil för fil), samtidigt
declare -A J
for f in foga_v1 valjare_tolv_v1 prova_tolv_v1 efterkoll_v1 tak_v1; do $PY $K/$f.py selftest > "$U/selftest_$f.txt" & J[$f]=$!; done
$PY $K/valjare_tolv_v1.py dag "$P/in" "$U/utan_nya" --utan-nya > "$U/utan_nya.txt" & J[utan_nya]=$!
for f in "${!J[@]}"; do wait "${J[$f]}" || { echo "STOPP: $f"; exit 1; }; done
for f in foga_v1 valjare_tolv_v1 prova_tolv_v1 efterkoll_v1 tak_v1; do echo "självtest $f: $(tail -1 "$U/selftest_$f.txt")"; done
$PY - "$U/utan_nya/valjare_dag_id.csv.gz" "$P/bas/valjare_dag_id.csv.gz" <<'PYT'
import sys, gzip, hashlib
a, b = (hashlib.sha256(gzip.open(p).read()).hexdigest() for p in sys.argv[1:3]); print('utan de nya: samma dagserie som v1.4', a == b); sys.exit(a != b)
PYT
echo "== F: följer dosen sitt eget fenomen? =="; $PY $K/prova_tolv_v1.py fenomen "$P/in/doser_nya.csv" "$P/prov/fenomen.csv" "$P/prov" "$U/domar.json" | tee "$U/fenomen.txt"
cp "$P"/in/*.csv "$U/in/"; cp "$U/domar.json" "$U/in/"
echo "== dagserien =="; $PY $K/valjare_tolv_v1.py dag "$U/in" "$U/dag" > "$U/dag.txt" || true; cat "$U/dag.txt"
[ -s "$U/dag/valjare_dag_id.csv.gz" ] || { echo "STOPP: ingen dagserie"; exit 1; }
if grep -q '^FEL' "$U/dag.txt"; then echo "OBS: en kontroll i motorn är röd. Regel C2 håller inte."; fi
D=$U/dag/valjare_dag_id.csv.gz; B=$P/bas/valjare_dag_id.csv.gz
$PY $K/prova_tolv_v1.py valjare $K/jamfor_v1.py "$B" "$D" "$P/bas/facit_guardian.csv" "$P/bas/bnp.csv" "$P/bas/larm.csv" "$U/valjarprov.json" > "$U/valjarprov.txt" & V=$!
$PY $K/efterkoll_v1.py kor "$B" "$D" "$U/efterkoll.json" > "$U/efterkoll.txt" & E=$!
$PY $K/tak_v1.py kor "$D" "$P/tak/doser_tak.csv" "$P/tak/tak.csv" $K/valjare_tolv_v1.py "$U/tak.json" "$U/tak_platser.csv.gz" > "$U/tak.txt" & T=$!
for x in $V $E $T; do wait $x || { echo "STOPP: en av de tre sista kontrollerna"; exit 1; }; done
echo "== V: tål väljaren de nya? =="; cat "$U/valjarprov.txt"
echo "== vad ändras? =="; head -c 6000 "$U/efterkoll.txt"; echo
echo "== grov ordinal uppskattning för tillstånden utan rang (bara beskrivning) =="; cat "$U/tak.txt"
(cd "$U" && find . -type f ! -name UT.sha256 ! -path './in/*' | sort | xargs sha256sum > UT.sha256); echo "KLAR $(date -u +%Y-%m-%dT%H:%MZ)"
