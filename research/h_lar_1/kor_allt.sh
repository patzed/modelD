#!/bin/bash
# Kör hela H-LAR-1 på riktiga data. bash kor_allt.sh <panel.pkl> <pylib> <kodmapp> <utmapp> <french.csv> <exit_dag.csv.gz>
set -e; P=$1; L=$2; K=$3; U=$4; F=$5; E=$6; mkdir -p "$U"
for d in motor-C motor-H motor-T motor-HV motor-TV fall-HV fall-TV; do python3 -I "$K/kor.py" "$P" "$L" "$K" "$U" $d; done
python3 -I "$K/rivaler.py" "$P" "$L" "$K" "$U"
python3 -I "$K/doma.py" "$P" "$L" "$K" "$U" "$F" "$E"
for d in kurva-ar kurva-antal; do python3 -I "$K/kor.py" "$P" "$L" "$K" "$U" $d; done
echo KLART
