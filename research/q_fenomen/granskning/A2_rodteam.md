# Rödteam A2: A-WER (andel WER-poster per år med generiskt utbrottsord) – 2026-12-23 (UTC)

Underlag: BRIEF.md, FORREG_Q_FENOMEN_1.md, states_v1.py (A_WAKE), NYA_KALLOR_20261223.md, kallor/A.md, granskning/A_rodteam.md,
utkastet test_fenomen_v2.py (A-WER). Data: data/A/wer/wer_index.csv. Inga lexikonträffar räknade för 2003 eller 2020, inga
percentiler, test_fenomen_v2.py inte körd. Bara struktur räknad: poster per år, nummer, titelformat, rubrikers spännvidd.

## Dom: HÅLLER MED VILLKOR (som deskriptiv rad). 2003 får inte redovisas som oberoende. 2020 får redovisas med villkoren nedan.

## Skäl
1. **Indelningsbrott i nämnaren.** Poster per år (utan full issue och index): ca 240–275 åren 1995–2002, 196 (2006),
   121 (2008), 87–119 (2014–15), 66–93 (2016–2023), 50 (2025). Före 1950 dominerar veckotabeller med sjukdomsnamn som titel
   ("INFLUENZA = GRIPPE" 1 284 gånger, "CHOLERA = CHOLÉRA" 670, "SMALLPOX = VARIOLE" 624). Där står generiska ord nästan aldrig
   i titeln. 13 775 poster har samma titel som en annan post samma år. Andelen mäter alltså redaktionell sammansättning, och den
   har bytt regim minst tre gånger: tabellrubriker (–1960-tal), artiklar plus rubriker (1970–2010), få långa artiklar (2015–).
   En expanderande percentil från 1926 jämför 2003 och 2020 med en annan publikation.
2. **Rubriken "Outbreak news = Le point sur les épidémies" (även "OUTBREAK NEWS : …") finns 1998–2015 (18 år).** Den träffar
   lexikonet på rubriknamnet, inte på innehållet. Den börjar fem år före 2003. Därför står 2003 mot en historik där rubriken
   nästan saknas, och percentilen blir hög av konstruktionen. Rubriken återger också WHO:s Disease Outbreak News i tryck, och
   DON är redan FÄLLT (A_rodteam §3, beroende serie). Det är alltså dubbelräkning mot DON. Senare rubriker av samma slag finns
   också, t.ex. "WHO's Health Emergencies Programme: acute emergencies" (2023).
3. **Cirkularitet 2003.** A väcks för SARS av WHO:s kumulativa SARS-listor (kallor/A.md). Samma WHO-rapportering trycktes i
   WER 2003 och i DON (86 DON med SARS i titeln, 58 med hänvisning till kumulativa listor, A_rodteam). Serien är beroende för
   SARS i både serie- och mekanismled. Att just WER:s SARS-titlar 2003 innehåller "outbreak" har jag inte kontrollerat (förbjudet
   att titta), men DON:s SARS-uppdateringar hette "Multi-country outbreak …". 2020: COVID-staten bygger på JHU CSSE, inte WHO.
   Där är serien oberoende, men WER-innehållet 2020 drivs av samma pandemi, så mekanismen är bara samtidig och inte ledande.
4. **PIT och tidsfönster.** IRIS-datum är 12-31 för alla poster till 2014 och riktiga datum från 2015. Nummer finns för 100 %,
   så veckan går att härleda. Årsaggregatet tar med månaderna efter väckningen: 2003-03-27 och 2020-02-21 ligger tidigt på året,
   så det mesta av årets rapportering kommer efter väckningen. Måttet bekräftar bara att året var ett utbrottsår. Det säger inget
   om väckningens tidpunkt, och A_rodteam §0 visar att fönstren valdes runt just sådana år. Helprovspercentilen använder framtida år.
5. **Titelpraxis.** Titlarna är tvåspråkiga hela perioden, men skiljetecknet byter från " = " till " – " åren 2017–2023. Lexikonet
   tål det, eftersom varje post räknas som träff eller inte. Däremot är det asymmetriskt: "épidémie" fångar inte
   "épidémique/épidémiques", och "epidemic" fångar sjukdomsnamn som "epidemic meningitis/typhus" (14 poster totalt), som inte
   betyder ett nytt utbrott. IRIS-hämtningen var en fritextsökning (35 508 rader, varav 729 från andra tidskrifter), inte en
   samlingslista. Hur fullständigt indexet är per decennium är overifierat.
6. **Lexikonet efter titt?** De sex orden är rimliga a priori. Men NYA_KALLOR citerar titlar, så titlarna har setts, och
   Outbreak-rubriken syns i vilket stickprov som helst från 1998–2015. Utkastet är inte hashat eller committat
   (`git status`: ?? test_fenomen_v2.py). Det går inte att belägga att ordlistan valdes före titt.

## Villkor (konkreta ändringar före låsning)
a. **Uteslut rubrikposter** vars titel börjar med "Outbreak news", "Disease outbreak news", "Le point sur les épidémies" eller
   "WHO's Health Emergencies Programme" (och franska motsvarigheter). Redovisa också varianten med rubrikerna kvar, märkt
   "DON-dubblett".
b. **Uteslut återkommande standardposter**: titlar som återkommer ≥ 10 gånger samma år, plus "WHO web sites on infectious
   diseases", "Renewal of paid subscriptions", "Explanation of symbols" och "Note on geographic areas". Alternativt: normera
   per nummer (andel nummer med minst en träff), som komplement.
c. **Regimfönster i stället för percentil från 1926**: jämför bara med år i samma redaktionella regim, låst i förväg, t.ex.
   1990–2014 för 2003 och 2015–2025 för 2020 (kontrollera med postantal per år, inte med träffar). Visa n per år bredvid.
   Ta bort helprovspercentilen eller märk den "använder framtida år".
d. **Märk 2003 som "beroende (samma WHO-rapportering som statets SARS-källa)"** i utdata. Den raden får aldrig räknas som stöd.
e. **Lexikon**: lägg till `épidémique` och uteslut "epidemic" följt av ett sjukdomsnamn. Lås listan i FORREG_Q_FENOMEN_2 och
   hasha och committa koden innan något körs.
f. Om veckoupplösning önskas: härled veckan ur volym och nummer. Det ändrar inte domen, eftersom n = 2.
