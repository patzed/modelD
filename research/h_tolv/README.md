# H-TOLV-1: jämförbart underlag för de tillstånd som saknade rang

Stateväljaren uppskattar hur mycket varje tillstånd väntas höja eller sänka USA:s BNP de närmaste fyra kvartalen. Tolv av 25 tillstånd saknade ett sådant tal. Här finns måtten, källrapporterna, granskningarna, de låsta reglerna och koden.

**Resultat 24 december 2026:** tre tillstånd fick rang, alla med svagt stöd: störning i marknaden (H), lokal bankkris (J) och arbetskraft (P+7). Två föll i provet (M och P+3), sex saknar fortfarande ett försvarbart tal, och ett ströks av ägaren (N). Allt står i `RESULTAT_H_TOLV_1.md`.

**Efter granskning samma kväll:** arbetskraft (P+7) visas som kandidat utan rang, eftersom jämförelsemåttet bygger på samma folkräkningar som dosen. Kvar med rang är H och J. Se `svar_muse/SVAR_MUSE_H_TOLV_1B.md`.

**Omräkning 25 december 2026 (1c):** H och J är omräknade med den nya mätningen av skulder (K) i ChatGPT:s gemensamma bas V063. Störning i marknaden ligger först 62 dagar i stället för 78, och lokal bankkris är fortfarande nästan noll. Båda är en skugga med svagt stöd och ingår inte i huvudlistan. Se `sen_k_1c/RESULTAT_H_TOLV_1C.md`.

- `RESULTAT_H_TOLV_1.md`: utfallet, svagheterna och alla försök, även de som föll.
- `FORREG_H_TOLV_1.md`: förregistreringen, publicerad i QUORUM innan provet kördes.
- `BESLUTSREGLER.md`: reglerna som de skrevs innan något tal var läst.
- `kallor/` och `granskning/`: källagenternas rapporter och granskarnas försök att fälla måtten.
- `kod/` och `omrakning/`: motorn, provet och den oberoende omräkningen.
- `utfall/`: provets och kontrollernas utfiler. Dagserien ligger bara i QUORUM:s Drive-mapp.
- `LAST.sha256`: hashvärden för hela paketet.

**Det här saknas med flit:** väljarens grundserier (`bas/`, `in/doser.csv`, `in/styrkor.csv`) och `kod/jamfor_v1.py`. De hör till modellsessionens paket v1.4 och ligger i QUORUM:s Drive-mapp. Därför går det inte att köra om allt enbart härifrån. Paketets sha256 står i förregistreringen.

Tillstånden är inte köp- eller säljsignaler och har inte prövats mot avkastning.
