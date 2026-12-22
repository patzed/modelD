#!/bin/bash
# Hämtar TECH-kandidatserier från FRED (fredgraph.csv = senaste vintage, ingen ALFRED-vintage).
D=/home/user/modelD/research/q_fenomen/data/TECH/fred; mkdir -p $D
IDS="A679RA3Q086SBEA Y034RA3Q086SBEA A679RX1Q020SBEA Y034RX1Q020SBEA A02F2AUSA374NNBR A02082USA374NNBR A02133USA581NNBR M01128USM247NNBR M0107AUSM543NNBR A024AAUSA227NNBR A0234BUSA398NNBR M0169BUSM174NNBR Q10095USQ027NNBR Y034RC1Q027SBEA Y034RC1A027NBEA A679RC1Q027SBEA A679RC1A027NBEA B985RC1Q027SBEA B985RC1A027NBEA B935RC1Q027SBEA Y033RC1Q027SBEA GDP GDPA IPG3344S IPHITEK2S IPG2211S INDPRO PATENTUSALLTOTAL PATENTALLALLUTILITY PRMFGCONS TLCOMCONS"
for id in $IDS; do curl -s -m 60 -o $D/$id.csv "https://fred.stlouisfed.org/graph/fredgraph.csv?id=$id"; done
for id in $IDS; do curl -s -m 60 "https://fred.stlouisfed.org/series/$id" | python3 -I /home/user/modelD/research/q_fenomen/skript/TECH/meta2.py $id; done > $D/_metadata_fred_series_pages.txt
