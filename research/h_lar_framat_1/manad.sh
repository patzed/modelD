#!/bin/bash
# Månadskörning av H-LAR-FRAMAT-1. bash manad.sh <tom arbetsmapp> [sista dag ÅÅÅÅ-MM-DD]
# Kräver bara repot och nät mot PyPI och Yahoo. Stannar om någon låst fil har ändrats. Tar några minuter 2027 och upp till en timme i slutet av 2028: kör i bakgrunden.
set -e -o pipefail
HAR=$(cd "$(dirname "$0")" && pwd); K1=$HAR/../h_lar_1; A=$(mkdir -p "$1" && cd "$1" && pwd); SIST=$2; IDAG=$(date -u +%F)
(cd "$HAR/.." && sha256sum -c --quiet h_lar_framat_1/MANIFEST_SHA256.txt) && echo "Hashar: alla låsta filer orörda"
python3 -m pip install -q --target "$A/pylib" -r "$HAR/requirements.txt" > "$A/pip.log" 2>&1 || { tail -5 "$A/pip.log"; exit 1; }
python3 -I "$HAR/hamta_5m.py" "$A/fem" > "$A/fem.log" 2>&1 & FEM=$!
python3 -I "$K1/hamta_yahoo2.py" "$A/data/yahoo" '^GSPC,^NDX,^IXIC,^DJI,^RUT,^GDAXI,^FTSE,^FCHI,^SSMI,^AEX,^IBEX,^STOXX50E,^BFX,^ATX,FTSEMIB.MI,^OMX,^OMXSPI,^OMXC25,^OMXH25,^N225,^HSI,^KS11,^AXJO,^AORD,^BSESN,^NSEI,^STI,^TWII,000001.SS,^GSPTSE,^BVSP,^MXX,SPY,QQQ,DIA,IWM,MDY,EFA,EEM,XLB,XLE,XLF,XLI,XLK,XLP,XLU,XLV,XLY,EWA,EWC,EWD,EWG,EWH,EWI,EWJ,EWK,EWL,EWM,EWN,EWO,EWP,EWQ,EWS,EWT,EWU,EWW,EWY,EWZ,^VIX' > "$A/yahoo.log"
wait $FEM || echo "FEL: femminuterskurserna sparades inte, se fem.log"
echo "Dagskurser: $(awk '$2>0' "$A/yahoo.log" | wc -l) av 69 serier. Femminuterskurser: $(tail -1 "$A/fem.log")"; awk '$2==0' "$A/yahoo.log"; grep SAKNAS "$A/fem.log" || true
python3 -I -W ignore "$HAR/framat.py" "$A/data" "$A/pylib" "$K1" "$A/ut" $SIST | tee "$A/framat.log"
# Domarna: februari 2028 (bara utmanaren) och februari 2029 (F1–F3 och utmanaren)
if [ "${IDAG:0:7}" = 2028-02 ] || [ "${IDAG:0:7}" = 2029-02 ]; then python3 -I -W ignore "$HAR/dom_framat.py" "$A/ut/gissningar.csv.gz" "$A/pylib" "$K1" "$A/ut/dom.json" $((${IDAG:0:4} - 1)) | tee "$A/ut/dom.log"; fi
cp "$A"/yahoo.log "$A"/fem.log "$A"/framat.log "$A/ut/"; N=$(date -u +%Y%m%d_%H%M)_UTC_CLAUDE-CODE_h_lar_framat_1
tar --owner=0 --group=0 --numeric-owner -czf "$A/${N}_manad.tar.gz" -C "$A" ut; tar --owner=0 --group=0 --numeric-owner -czf "$A/${N}_femminuter.tar.gz" -C "$A" fem; sha256sum "$A"/*.tar.gz
