"""Skriver axlar.json: beslutstabellen för H-TOLV-1. Varje avsteg från källagentens fil har ett skäl i rattat. python3 -I gor_axlar.py <ut.json>"""
import sys, json
REV, REK, MRK = 'REVISED_EXPOST_PUBLICATION_LAG', 'RECONSTRUCTED_EXPOST', 'MARKET_AND_CPI_UNREVISED'
FALT = ('axel', 'state_id', 'mapp', 'effektfil', 'dosfil', 'tecken', 'median', 'p10', 'p90', 'hogsta_alder_dagar', 'enhet', 'datastatus', 'etikett', 'avdrag', 'orsak')
def rad(*v, fenomen=None, rattat=None, **k): return {**dict(zip(FALT, v)), 'matomrade': 'USA', 'fenomen': fenomen or {}, 'rattat': rattat or {}, **k}
def f(fil, tecken, frekvens, form, fran, till, beskrivning, flytta_manader=0): return dict(fil=fil, tecken=tecken, frekvens=frekvens, form=form, fran=fran, till=till, beskrivning=beskrivning, flytta_manader=flytta_manader)
def ejp(skal): return dict(fil='', beskrivning=skal)
def utan(skal, *mer): return {k: skal for k in ('median', 'p10', 'p90', 'etikett', *mer)}
TOM7 = 'DIRECTION_NOT_KNOWABLE_FROM_DATA_PUBLISHED_THEN'
GOLV7 = 'granskare C: källans 0,3 räknar in minskad konsumtion; bara den förlorade produktionen ger 0,16-0,21'
GROV7 = 'granskare C: steget från arbetskraft till BNP är ett antagande om hur produktion räknas, inte en mätning'
BANK = 'samma regel som i väljaren v1.4: ett tal med antagen publiceringsdag gäller tidigast nästa federala bankdag'
DOS7 = 'granskare C: Feds serie kom först i augusti 2025. BLS egna månader används till och med 1989. Från 1990 pekade de siffror som fanns då åt fel håll i 38-45 procent av månaderna, jämfört med hur arbetskraften sedan växte, så dosen är tom till juni 2026. Dessutom bankdagsregeln i v1.4'
T = [
 rad('J', 'J', 'J_M', 'effekt_J.json', 'RATTAT/dos_J.csv', -1, .041, .005, .12, 45, 'procent av personinkomsten, inlåning i banker som fallit de senaste 365 dagarna', REV, 'GROV', 'C;K', '',
     rattat=dict(median='granskare A: tillskottet från stängningsåret till året efter (0,0408 och 0,0415), eftersom dosen börjar dagen efter stängningen', p10='granskare A: källans tal för alla stängningar, från k=0 till k=1 (0,006), och Kandrac utan samspel (0,003)', p90='granskare A: källans nivå plus 1,28 medelfel (0,117) och Kandracs indikatortal (0,13)', etikett='granskare A: steget från län till hela landet vilar på ett antagande som ingen källa stöder', dosfil='granskare A: två publiceringsdagar hösten 2025'),
     fenomen=f('prov_J.csv', 1, 'Q', 'niva', '1984Q4', '2026Q3', 'andel banker med förlust, snitt av fyra kvartal (FDIC)')),
 rad('H', 'H', 'H_P', 'effekt_H_P.json', 'RATTAT/dos_H.csv', -1, .72, .23, 1.47, 45, '0,1 enheter i New York Feds index för störning på marknaden för företagsobligationer (CMDI) över dess median hittills', REK, 'HARLEDD', 'C;K;J', '',
     rattat=dict(median='granskare B: totaltalet i kolumn 1 (4,82), eftersom avdraget mot C görs separat, och Okun-faktorn 1,5 i mitten av 1-2', p10='granskare B: 4,82 minus 1,28 medelfel, Okun-faktor 1', p90='granskare B: 4,82 plus 1,28 medelfel, Okun-faktor 2', dosfil=BANK),
     fenomen=f('prov_H_P.csv', 1, 'Q', 'forandring', '2011Q4', '2026Q4', 'nettoandel storbanker som ser sämre likviditet i företagsobligationer (Feds enkät SCOOS)', flytta_manader=1)),
 rad('VARD', 'G', 'G_GFIN', 'effekt_VARD.json', 'RATTAT/dos_VARD.csv', -1, .0005, -.0013, .0022, 45, 'procent av BNP, börsvärdets övervärdering: log-avvikelsen i CAPE från snittet gånger börsvärdet', REV, 'GROV', 'L', 'SIGN_OF_EFFECT_NOT_ESTABLISHED', villkorad=1, noll_galler=1,
     rattat=dict(median='granskare A: led 1 rättat för liten urvalsstorlek och trög variabel, bara kursdelen', p10='granskare A: källans egen mätning av hela kedjan går åt båda håll', p90='granskare A: samma mätning, andra änden', etikett='granskare A: tecknet på fyra kvartal är inte fastställt', dosfil='granskare A: Z.1 för tredje kvartalet 2003 kom 15 januari 2004'),
     fenomen=ejp('Tobins q bygger på samma börsvärde som dosen. Inget fritt värderingsmått utan börskurs hittades.')),
 rad('P3', 'P+3', 'P3_P8', 'effekt_P3.json', 'RATTAT/dos_P3.csv', 1, .3, -.1, .7, 200, 'procentenheter, den justerade produktivitetens tillväxt över tioårssnittet', REK, 'GROV', '', '',
     rattat=dict(p10='granskare C: summan är inte skild från noll, källans egna medelfel ger -0,01 till 0,63 och två studier efter 1984 ger 0,32 och -0,09', dosfil='granskare C: tredje kvartalet 2025 blev känt först 2026. Dessutom bankdagsregeln i v1.4'),
     fenomen=f('prov_P3.csv', 1, 'Q', 'niva', '1969Q4', '2025Q4', 'fall i relativpriset på investeringsvaror, fyra kvartal (FRED PIRIC)')),
 rad('P5', 'P+5', 'P5_P7', 'effekt_P5.json', 'RATTAT/dos_P5.csv', 1, None, None, None, 184, 'procentenheter av BNP, hushållens skuldminskning på tre år (dosen i v1.4)', REV, 'SAKNAS', '', 'NET_EFFECT_OF_LOW_DEBT_SERVICE_AND_WEAK_BORROWING_NEAR_ZERO',
     rattat=utan('granskare C: källan skattar skuldtjänsten (-0,194) och nya lån (+0,120) i samma ekvation och skriver att nettot är det som räknas; med båda delarna blir talet -0,03 i stället för +0,14, och tecknet går inte att bestämma', 'dosfil')),
 rad('P7', 'P+7', 'P5_P7', 'effekt_P7.json', 'RATTAT/dos_P7.csv', 1, .6, .2, 1., 62, 'procentenheter, den arbetsviktade befolkningens tillväxt över tioårssnittet', REK, 'GROV', '', '', orsak_tom=TOM7,
     rattat=dict(p10=GOLV7, etikett=GROV7, dosfil=DOS7),
     fenomen=f('prov_P7.csv', 1, 'Y', 'niva', '1970', '2025', 'befolkning 15-64 år, tillväxt minus tioårssnitt (Världsbanken)')),
 rad('P7N', 'P+7', 'P5_P7', 'effekt_P7.json', 'RATTAT/dos_P7.csv', -1, .6, .2, 1., 62, 'procentenheter, den arbetsviktade befolkningens tillväxt under tioårssnittet', REK, 'GROV', '', '', orsak_tom=TOM7,
     rattat=dict(p10=GOLV7, etikett=GROV7 + '; källans egen mätning av nedgången (tabell D3) är inte säkert skild från noll', dosfil=DOS7),
     fenomen=f('prov_P7.csv', -1, 'Y', 'niva', '1970', '2025', 'befolkning 15-64 år, tillväxt minus tioårssnitt (Världsbanken)')),
 rad('M', 'M', 'J_M', 'effekt_M_v2.json', 'RATTAT/dos_M.csv', -1, .3, 0., 1., 45, 'procentenheter, priset på kort marknadsfinansiering: företagscertifikat minus statsskuldväxlar över tioårsmedianen', 'MARKET_UNREVISED', 'GROV', 'C;K;J;H', '',
     rattat=dict(median='granskare B: C drogs av två gånger. Med avdraget ska hela kreditdelen räknas (0,62 i stället för 0,35 procent industriproduktion per enhet), och steget till BNP är 0,30 i stället för 0,39 för en kreditstöt', p10='granskare B: källans 90-procentsband når noll, och två studier av dosens eget gap hittar svag eller ingen effekt efter 1990', p90='granskare B: samma beräkning med hela gapet ger 1,03. Spannet är granskarens eget antagande', dosfil=BANK),
     fenomen=f('prov_M_v2.csv', 1, 'Q', 'forandring', '2011Q3', '2026Q3', 'nettoandel handlare som skärper villkoren för lån mot säkerhet, haircuts och löptider (Feds enkät SCOOS)', flytta_manader=1)),
 rad('PSTOP', 'P', 'H_P', 'effekt_H_P.json', 'dos_H_P.csv', -1, None, None, None, 4, 'hela börsdagar som New York-börsen varit oplanerat stängd', 'MARKET_UNREVISED', 'SAKNAS', '', 'DIRECT_LOSS_BELOW_0.01_PP_NOT_SEPARABLE_FROM_ZERO', dagshandelse=True, noll_galler=1,
     rattat=utan('granskare B: talet är courtage, alltså omsättning, och enligt källan en undre gräns; förädlingsvärdet är under hälften och återhämtningen okänd')),
 rad('P2', 'P+2', 'N_P2', 'effekt_P2.json', 'RATTAT/dos_P2.csv', 1, None, None, None, 430, 'hundradelar, årets uppgång i V-Dems index för valdemokrati', REK, 'SAKNAS', '', 'NO_DEFENSIBLE_EFFECT_SIZE_FOR_SMALL_IMPROVEMENTS', rattat=dict(dosfil=BANK)),
 rad('P2N', 'P+2', 'N_P2', 'effekt_P2.json', 'RATTAT/dos_P2.csv', -1, None, None, None, 430, 'hundradelar, årets fall i V-Dems index för valdemokrati', REK, 'SAKNAS', '', 'NO_DEFENSIBLE_EFFECT_SIZE_WITHIN_FOUR_QUARTERS',
     rattat=utan('granskare B: studiens egna punkter för år 1 och 2 ligger över noll och är inte säkra, 87 procent av fallet 2025 är yttrandefrihet som studiens index saknar, och omräkningen mellan indexen ger allt från 0 till 0,34') | dict(dosfil=BANK)),
 # N (bedrägeri): måttet är struket på ägarens begäran 2026-12-24. Raden ligger kvar som i v1.4: UNKNOWN utan dos och utan rang.
 rad('P8', 'P+8', 'P3_P8', 'effekt_P8.json', 'RATTAT/dos_P8.csv', 1, None, None, None, 75, 'standardavvikelser, snabbare lättnad än normalt i bristindexet för varor och arbetskraft', REK, 'SAKNAS', '', 'SIGN_OF_EFFECT_NOT_ESTABLISHED', rattat=dict(dosfil=BANK)),
]
json.dump(T, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(len(T), 'axlar', sys.argv[1])
