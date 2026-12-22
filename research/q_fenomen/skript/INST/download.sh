#!/bin/bash
# Laddar ner INST-kandidatkällor. Körs: bash download.sh ; skriver till data/INST
set -u
D=/home/user/modelD/research/q_fenomen/data/INST
cd "$D"
FR=https://www.federalregister.gov/api/v1/documents/facets/daily
for ag in federal-reserve-system treasury-department federal-deposit-insurance-corporation comptroller-of-the-currency securities-and-exchange-commission commodity-futures-trading-commission; do
  curl -s -m 120 -o "fr_daily_${ag}_all.json" "$FR?conditions%5Bagencies%5D%5B%5D=$ag"
  curl -s -m 120 -o "fr_daily_${ag}_RULE.json" "$FR?conditions%5Bagencies%5D%5B%5D=$ag&conditions%5Btype%5D%5B%5D=RULE"
done
curl -s -m 120 -o fr_daily_ALL_RULE.json "$FR?conditions%5Btype%5D%5B%5D=RULE"
curl -s -m 120 -o fr_daily_ALL_all.json "$FR"
curl -s -m 120 -o fr_daily_PRESDOCU.json "$FR?conditions%5Btype%5D%5B%5D=PRESDOCU"
curl -s -m 120 -o fr_daily_fed_emergency.json "$FR?conditions%5Bagencies%5D%5B%5D=federal-reserve-system&conditions%5Bterm%5D=emergency"
curl -s -m 120 -o fed_press_all.json https://www.federalreserve.gov/json/ne-press.json
curl -s -m 120 -o fed_lending_other.htm https://www.federalreserve.gov/monetarypolicy/bst_lendingother.htm
curl -s -m 120 -o fed_fomccalendars.htm https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
curl -s -m 120 -o fed_fomc_historical_year.htm https://www.federalreserve.gov/monetarypolicy/fomc_historical_year.htm
for s in M13009USM156NNBR M13013GBM156NNBR INTDSRUSM193N DFEDTAR DFEDTARU DFEDTARL; do
  curl -s -m 120 -o "fred_${s}.csv" "https://fred.stlouisfed.org/graph/fredgraph.csv?id=$s"
done
curl -s -m 120 -o boe_bank_rate.htm https://www.bankofengland.co.uk/boeapps/database/Bank-Rate.asp
curl -s -m 300 -o boe_millennium.xlsx https://www.bankofengland.co.uk/-/media/boe/files/statistics/research-datasets/a-millennium-of-macroeconomic-data-for-the-uk.xlsx
curl -s -m 180 -o nyfed_fxswaps_all.json "https://markets.newyorkfed.org/api/fxs/all/search.json?startDate=2000-01-01&endDate=2026-12-22"
B=https://www.riksbank.se/globalassets/media
curl -s -m 120 -o rb_styrrantan_dag_1994.xlsx $B/statistik/styrrantan/styrrantan-dagsnoteringar-1994-2.xlsx
curl -s -m 120 -o rb_styrrantan_effektiv.xlsx $B/statistik/styrrantan/styrrantan-effektiv.xlsx
curl -s -m 120 -o rb_hms_v2_ch8_balance.xls $B/forskning/monetar-statistik/volym2/volumeiich8riksbankbalancesheet.xls
curl -s -m 120 -o rb_hms_v1_ch7_fx1913.xls $B/forskning/monetar-statistik/volym1/volumeich7exchangerates1913_.xls
curl -s -m 60 -o fed_openmarket.htm https://www.federalreserve.gov/monetarypolicy/openmarket.htm
mkdir -p fomc_hist; for y in $(seq 1936 2020); do curl -s -m 60 -o fomc_hist/fomchistorical$y.htm "https://www.federalreserve.gov/monetarypolicy/fomchistorical$y.htm"; done
