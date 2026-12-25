# Skriver effekt_N.json och effekt_P2.json. Talen kommer från omrakning.py. Körs: python3 -I skriv_effekt.py
import os, json
BAS = os.path.dirname(os.path.abspath(__file__))
N = [{
 "axel": "N", "state_id": "N", "tecken": -1, "median": 0.017, "p10": 0.005, "p90": 0.035,
 "enhet": "procentenheter lägre real BNP-nivå efter fyra kvartal per bolag vars SEC-bekräftade felredovisning avslöjades under året, utöver det normala antalet",
 "hogsta_alder_dagar": 366, "matomrade": "USA", "datastatus": "RECONSTRUCTED_EXPOST", "etikett": "GROV",
 "kalla_url": "https://www.brookings.edu/wp-content/uploads/2016/06/20020722Graham.pdf",
 "kalla_sida": "s. 6, tabell 2 (förlorat börsvärde s. 4-5, tabell 1; händelselista s. 13, tabell 8)",
 "citat": "GDP would be reduced (because of a drop in both consumption and investment) by 0.34% (roughly $35 billion) over a one year period.",
 "omrakning": "1) Graham, Litan och Sukhtankar 2002: skandalerna tog 16,9 % av börsvärdet (10,0-23,8) och sänker BNP-nivån med 0,34 % efter ett år (0,20-0,48) enligt Feds modell, om börsen ligger kvar nere och utan motåtgärder. "
              "2) Källans händelselista går från oktober 2001 till juli 2002. Dosen för avslöjandeåren 2001 och 2002 är 23,2 och 17,1 bolag över det normala, snitt 20,15. "
              "3) 0,34 / 20,15 = 0,017 per bolag. 4) p10 = 10,0 % börsförlust x 0,010 (Taylorregel) / 20,15 = 0,005. p90 = 23,8 % x 0,030 (CEA:s låga tal) / 20,15 = 0,035. "
              "Spannet är ett eget antagande som kombinerar källornas gränser, inte ett medelfel.",
 "delar_kanal_med": ["G", "C"],
 "dubbelrakningsregel": "Överskottsregeln: max(0, |N| - max(|C|, |G|)) samma dag. G räknas in först när G får ett tal. Hela N-talet är en börseffekt (förmögenhet och kapitalkostnad), så ett G som bygger på börsvärdet täcker normalt hela N. N:s registrerade kanal (CH_LABOR_EXEC_STRUCT, med H, P, P+7 och P+8) är inte den kanal talet går genom.",
 "nollans_betydelse": "Uppmätt: antalet avslöjade bolag låg inte över det normala (snittet av de föregående upp till tio åren plus slumpmarginal). Före 1987-01-01 och efter 2012-12-31 är dosen inte mätt (tom), inte noll."
}]
P = [{
 "axel": "P2", "state_id": "P+2", "tecken": 1, "median": None, "p10": None, "p90": None,
 "enhet": "hundradelar uppgång i V-Dems v2x_polyarchy (0-1) mot året före; effekt per hundradel saknas",
 "hogsta_alder_dagar": 430, "matomrade": "USA", "datastatus": "RECONSTRUCTED_EXPOST", "etikett": "SAKNAS",
 "kalla_url": "https://raw.githubusercontent.com/lezme/markuseberhardt/gh-pages/drilling_down.pdf",
 "kalla_sida": "tryckt s. 32 (pdf-s. 33); även s. 23 om de första åren",
 "citat": "we cannot speak to the effect of marginal improvements in political institutions",
 "omrakning": "Ingen. Studierna mäter övergång från diktatur till demokrati, i snitt cirka 25 hundradelar. Även då blir effekten skild från noll först efter åtta år i en studie (democracy_over_night.pdf, figur F-1, pdf-s. 50) och cirka sjutton i en annan (drilling_down.pdf s. 23). Författarna avstår uttryckligen från att säga något om små förbättringar.",
 "delar_kanal_med": ["D", "E", "F", "P+6"],
 "dubbelrakningsregel": "Behövs inte så länge effekten saknas.",
 "nollans_betydelse": "Uppmätt: indexet steg inte med minst 0,01 mot året före."
}, {
 "axel": "P2N", "state_id": "P+2", "tecken": -1, "median": 0.03, "p10": 0.0, "p90": 0.08,
 "enhet": "procentenheter lägre real BNP under de närmaste fyra kvartalen per hundradel nedgång i V-Dems v2x_polyarchy (0-1) mot året före",
 "hogsta_alder_dagar": 430, "matomrade": "USA", "datastatus": "RECONSTRUCTED_EXPOST", "etikett": "GROV",
 "kalla_url": "https://raw.githubusercontent.com/lezme/markuseberhardt/gh-pages/backsliding.pdf",
 "kalla_sida": "tabell 1, tryckt s. 28 (pdf-s. 30); figur 3a s. 31; citatet s. 5 (pdf-s. 7); förbehåll fotnot 8 s. 8",
 "citat": "economic losses of up to 1.5 percentage points of per capita GDP for states with the longest periods of time spent in backsliding episodes",
 "omrakning": "1) Boese-Schlosser, Desbordes, Eberhardt och Larch 2026: delstater i en nedgångsepisod har i snitt 0,14-0,66 % lägre BNP per invånare vid 7 år och 0,59-1,20 % vid 11 år. "
              "2) Växer effekten lika mycket varje år blir den 0,04-0,20 procentenheter per år (delat med 4 respektive 6). "
              "3) Delstatsindexet föll 0,045-0,051 per episodår (egen återskapning ur indexdata). I V-Dem motsvarar det 3,3-3,7 hundradelar vid lika många standardavvikelser (0,049 mot 0,036, båda i artikeln). "
              "4) Tolv kombinationer ger 0,010-0,054 per hundradel, median 0,035, snitt 0,033, avrundat 0,03. "
              "5) p10 = 0: delstater med 1-3 år i episod visar ingen signifikant effekt. p90 = 0,08: länders fall på 1,6 % vid sammanbrott (den starkaste av studiens fem varianter), delat med 19,6 hundradelar, om allt kommer genast. Medianen är alltså den mellersta av tre läsningar. Spannet är ett eget antagande. "
              "6) Källan mäter snittet över flera år, inte de fyra första kvartalen. Att effekten är lika stor varje år är mitt antagande. 2025 års fall på 10,8 är ungefär tre typiska episodår på en gång, så talet där är extrapolerat.",
 "delar_kanal_med": ["D", "E", "F", "P+6"],
 "dubbelrakningsregel": "Överskottsregeln: max(0, |P2N| - max(|D|, |E|, |F|)) samma dag. Tullar, budgetåtstramning och institutionell nedgång kan komma ur samma politik och verkar alla genom investeringar.",
 "nollans_betydelse": "Uppmätt: indexet föll inte med minst 0,01 mot året före. 0,01 är V-Dems egen gräns för när en nedgångsepisod kan börja."
}]
for namn, d in (("effekt_N.json", N), ("effekt_P2.json", P)):
    json.dump(d, open(os.path.join(BAS, namn), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for x in json.load(open(os.path.join(BAS, namn), encoding="utf-8")): print(namn, x["axel"], x["median"], x["p10"], x["p90"], x["etikett"], "| ord i citatet:", len(x["citat"].split()))
