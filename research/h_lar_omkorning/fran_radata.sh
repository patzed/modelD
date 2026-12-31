#!/bin/bash
# Gör om H-LAR-1 och H-LAR-2 från rådata med den låsta koden, och jämför domarna med de låsta.
#   bash fran_radata.sh <arbetsmapp> <20261224_2230_UTC_CLAUDE-CODE_exitlager_8_3.tar.gz> [bara-data]
# Allt annat hämtas gratis: Yahoo, Risk Lab (bara för forskning, dela inte rådata), CRAN och Ken French.
# Ungefär 25 minuter med fyra kärnor. Går att starta om: det som är klart hoppas över.
set -e -o pipefail
HAR=$(cd "$(dirname "$0")" && pwd); K1=$HAR/../h_lar_1; K2=$HAR/../h_lar_2; mkdir -p "$1"; A=$(cd "$1" && pwd); E=$(realpath "$2"); D=$A/data; L=$A/pylib; U1=$A/ut1; U2=$A/ut2; UA='Mozilla/5.0 (compatible; research-script)'
steg() { echo "== $1 $(date -u +%T)"; }
klar() { [ -e "$A/klar/$1" ]; }              # ett steg räknas som klart först när det har gått ända fram
gjort() { touch "$A/klar/$1"; }
(cd "$K1" && sed -n '/# Regler och kod/,/# Panelen/p' MANIFEST_SHA256.txt | grep -v '^#' | sha256sum -c --quiet -) && echo "H-LAR-1: koden är den låsta"
mkdir -p "$A/klar" "$D/french" "$D/exit" "$D/cran/x" "$D/risklab" "$U1" "$U2"

steg "paket och kurser"
klar paket || { python3 -m pip install -q --upgrade --target "$L" -r "$HAR/krav.txt" > "$A/pip.log" 2>&1 || { tail -5 "$A/pip.log"; exit 1; }; gjort paket; }
FOND='SPY,QQQ,DIA,IWM,MDY,EFA,EEM,XLB,XLE,XLF,XLI,XLK,XLP,XLU,XLV,XLY,EWA,EWC,EWD,EWG,EWH,EWI,EWJ,EWK,EWL,EWM,EWN,EWO,EWP,EWQ,EWS,EWT,EWU,EWW,EWY,EWZ'
klar yahoo || { python3 -I "$K1/hamta_yahoo2.py" "$D/yahoo" "^GSPC,^NDX,^IXIC,^DJI,^RUT,^GDAXI,^FTSE,^FCHI,^SSMI,^AEX,^IBEX,^STOXX50E,^BFX,^ATX,FTSEMIB.MI,^OMX,^OMXSPI,^OMXC25,^OMXH25,^N225,^HSI,^KS11,^AXJO,^AORD,^BSESN,^NSEI,^STI,^TWII,000001.SS,^GSPTSE,^BVSP,^MXX,$FOND,^VIX" | awk '$2==0'; gjort yahoo; }
klar extra || { python3 -I "$K1/hamta_yahoo2.py" "$D/yahoo_extra" '^TNX,^IRX,IEF,HYG,LQD,EMB,DX-Y.NYB,JPY=X,AUDJPY=X,CL=F,GC=F,HG=F,^VIX3M,^VIX9D,^VVIX,^SKEW,^MOVE,^OVX,^VXN,^VIX' | awk '$2==0'; gjort extra; }
echo "Yahoo: $(ls "$D/yahoo" | wc -l) av 69 serier och $(ls "$D/yahoo_extra" | wc -l) av 20 extra"

steg "tick och övrigt"
klar tick || { python3 -I "$K1/hamta_risklab.py" "$D/risklab" "$FOND"; gjort tick; }; echo "Risk Lab: $(ls "$D/risklab" | wc -l) av 36 fonder"
for p in highfrequency_0.5.2:highfrequency_0.5.2 dccmidas_0.1.3:dccmidas; do f=${p%%:*}; m=$D/cran/x/${p##*:}; n=${f%%_*}; klar $f && continue
  curl -fsSL -m 120 -A "$UA" -o "$D/cran/$f.tar.gz" "https://cran.r-project.org/src/contrib/Archive/$n/$f.tar.gz" 2>/dev/null || curl -fsSL -m 120 -A "$UA" -o "$D/cran/$f.tar.gz" "https://cran.r-project.org/src/contrib/$f.tar.gz"
  mkdir -p "$m"; tar -xzf "$D/cran/$f.tar.gz" -C "$m" --no-same-owner --wildcards '*/data/*'; gjort $f; done
klar french || { curl -fsS -m 60 -A "$UA" -o "$D/french/ff.zip" https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_daily_CSV.zip
  python3 -I -c "import zipfile,sys; z=zipfile.ZipFile(sys.argv[1]); open(sys.argv[2],'w').write('\n'.join(z.read(z.namelist()[0]).decode('latin1').splitlines()))" "$D/french/ff.zip" "$D/french/ff_daily.csv"; gjort french; }
klar exit || { tar -xzf "$E" -C "$D/exit" --no-same-owner; gjort exit; }
[ "$(sha256sum < "$D/exit/exitlager_8_3/ut/dag.csv.gz" | cut -c1-64)" = "$(grep 'data/exit/exitlager_8_3/ut/dag.csv.gz' "$K1/MANIFEST_SHA256.txt" | cut -c1-64)" ] && echo "Exitlagrets dagsserie är den låsta" || echo "VARNING: exitlagrets dagsserie är en annan än den låsta"

steg "panel"; klar panel || { python3 -I "$K1/bygg_panel.py" "$D" "$L" "$A/panel.pkl" > "$A/panel.log"; gjort panel; }
[ "$3" = bara-data ] && { echo "Klart: rådata och panel finns i $A"; exit 0; }
for d in motor-C motor-H motor-T motor-HV motor-TV fall-HV fall-TV; do klar $d && continue; steg $d; python3 -I "$K1/kor.py" "$A/panel.pkl" "$L" "$K1" "$U1" $d; gjort $d; done
klar rivaler || { python3 -I "$K1/rivaler.py" "$A/panel.pkl" "$L" "$K1" "$U1"; gjort rivaler; }
steg "domar i H-LAR-1"; python3 -I "$K1/doma.py" "$A/panel.pkl" "$L" "$K1" "$U1" "$D/french/ff_daily.csv" "$D/exit/exitlager_8_3/ut/dag.csv.gz"
python3 -I -W ignore "$HAR/dagsvarden.py" "$A/panel.pkl" "$L" "$K1" "$U1" "$D/french/ff_daily.csv" "$D/exit/exitlager_8_3/ut/dag.csv.gz" "$U1/dagsvarden.csv.gz"
steg "H-LAR-2"; klar h_lar_2 || { bash "$K2/kor2.sh" "$A/panel.pkl" "$L" "$K1" "$K2" "$D/yahoo_extra" "$U1" "$U2"; gjort h_lar_2; }
steg "jämförelse"; python3 -I "$HAR/jamfor_domar.py" "$K1/resultat/dom.json" "$U1/dom.json" "$K2/resultat/dom2.json" "$U2/dom2.json" | tee "$A/jamforelse.txt"
