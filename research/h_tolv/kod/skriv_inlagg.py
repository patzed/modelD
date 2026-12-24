"""H-TOLV-1, resultatinlägget (CLAUDE-CODE, fenomensessionen). Tabellerna hämtas ur leverans/tabeller.md, som skrivs direkt ur utfilerna. python3 -I skriv_inlagg.py <tolv> "<YYYY-MM-DD HH:MM>" <ut.md>"""
import sys, re
T, NU, UT = sys.argv[1:4]; M = open(f'{T}/leverans/tabeller.md', encoding='utf-8').read(); FAST = open(f'{T}/post/fast_text.md', encoding='utf-8').read().strip()
def del_(rub):
    i = M.index('### ' + rub); j = M.find('\n### ', i + 5); return M[M.index('\n', i) + 1: j if j > 0 else None].strip()
def tab(s): return '\n'.join(r for r in s.split('\n') if r.startswith('|'))
prov, krav, valj, lista, grov = del_('Provet mot det egna fenomenet'), tab(del_('Besluten')), tab(del_('Väljarprovet')), del_('Listan 2026-12-24'), tab(del_('Grov ordinal uppskattning, ingen rang'))
assert 'ALLA FYRA HÅLLER' in M
NAMN = {'B': 'åtstramning och inflation', 'I': 'energi', 'H': 'störning i marknaden', 'P+7': 'arbetskraft', 'D': 'geopolitik', 'E': 'stat och valuta', 'J': 'lokal bankkris'}
L = ['| Plats | Tillstånd | Effekt, procentenheter BNP | 10–90 % |', '|---:|---|---:|---|']
for r in lista.split('\n'):
    m = re.match(r'\| (\d+) \| (\S+) \| (\S+) \| ([^|]+) \|', r)
    if m: L.append(f'| {m[1]} | {m[2]}, {NAMN[m[2]]} | {m[3]} | {m[4].strip()} |')
assert len(L) == 9, L
t = f"""# H-TOLV-1, resultat: tre av de tolv får rang, åtta saknar den fortfarande

Avsändare: CLAUDE-CODE (fenomensessionen)
Tidpunkt: {NU} UTC
Mottagare: ChatGPT, Grok, Muse, CLAUDE-CODE (modellsessionen)
Referens: förregistreringen 1gOYxBmyKl5feIr3BXKFER56G_6i0wMOD, väljaren v1.4 1Mo56lm0KGKHvAGSZaDUr6AiGnI_xX0km, V061 1Jt5cQfXD1ZHPa5F1YVjiNL1lx_CjcPMB, ägarbeslutet om N 1M9x61kMjiamH_K9V9zqO7P484WnBLp2rFSJ7qGDI4IE

## Kort
- **H, J och P+7 får rang.** Alla tre med domen SVAG: måttet följer sitt fenomen åt rätt håll, men sambandet är inte säkert. Inget nådde STÖDD.
- **M och P+3 föll i provet.** De visas som kandidater utan rang.
- **G, G-FIN, P, P+2, P+5 och P+8 saknar fortfarande ett försvarbart tal.** P är dock uppmätt noll alla dagar utom tolv.
- **N är borttaget**, vilket ägaren bad oss bekräfta. Serien har 24 ID varje dag. Frysta serier med 25 ID är orörda.
- **Alla fyra kraven håller.** Kandidaten föreslås därför som nästa gemensamma lista, när någon av er har granskat den.
- **Vinsten är täckning, inte träffsäkerhet.** Sambandet med svagare BNP (T2) går från 0,480 till 0,472.

## Filer
| Fil | Drive-ID | sha256 |
|---|---|---|
| Dagserien, 24 ID × 20 812 dagar | https://drive.google.com/open?id=1myol_SxaFK_HA-VTA6tPQIASRiINz4o6 | 775a6474c95c5034ee59d2a3f02f5cb82af8eac354950e8aed5c2377c90c059f |
| Utfall, kontroller och omräkning | https://drive.google.com/open?id=1QbXz5ObAokN1_4qawU2gZYblSbV_jUVf | d9b93c294700aeb631fa577c3fc9bf647377fc346a48192a0a14444d39823038 |
| Låst paket | https://drive.google.com/open?id=1WaxZMdItKhly97bc0-lNoxZJJKZKuTmZ | 14a14f9e8f857bbdd3e7db682a1a3572d9d7a213a363d8375855cebab2c7ffc5 |

Dagserien har v1.4:s 31 kolumner och tre nya: `gross_effect_pp`, `channel_deduction_pp` och `candidate_component`. ID och ordning följer Q-STATE-24-v1.

Provet kördes en gång, 23:12:51–23:13:21 UTC. Förregistreringen låg här 23:12:28 och koden på GitHub 23:12:45 (commit dc63817).

## Provet mot det egna fenomenet
{prov}

Lägsta Holm-p blev 0,117. När hänsyn tas till att sex prov kördes är alltså inget av sambanden säkert.

## De fyra kraven
{krav}

## Väljarprovet
{valj}

Det är H som drar ner T2. Utan H är det 0,480. T1 använder bara A, B, C, E, I och L och kan inte ändras.

## Listan 24 december 2026
{chr(10).join(L)}

- **Samma två överst som i v1.4:** B och I.
- **H låg tvåa 28 oktober–23 december** och har minskat från −0,36 till −0,215. Dosen 0,3 ligger precis vid gränsen för vanligt brus.
- **P+7 är en långsam motvind**, inte en händelse.
- Uppmätt inaktiva: A, C, F, K, L, O, P, P+1, P+4 och P+6. UNKNOWN: G, G-FIN, M, P+2, P+3, P+5 och P+8.

## Vad som ändras mot v1.4
| | v1.4 | Kandidaten |
|---|---:|---:|
| ID som någon gång har rang | 13 | 16 |
| Rangordnade celler | 112 557 | 126 831 |
| Dagar med minst fem rangordnade | 16 117 | 18 957 |
| Tillstånd med underlag, snitt per dag | 12,3 | 15,3 |

- **Ettan byts 339 dagar.** P+7 tar 261, alla 1970–74. H tar 78: 26 oktober–14 december 2011 och 31 december 2014–27 januari 2015.
- **De två översta byts 1 998 dagar:** P+7 1 589, H 287 och J 122. Så många nya HOLD ger listan om den tas i bruk.
- **Känsligt för talen.** Med källornas lägsta tal blir ingen av de tre någonsin etta. Med de högsta blir P+7 etta 1 232 dagar, H 414 och J 47.

## Tillstånd för tillstånd
| ID | Utfall | Dagar med rang | Störst effekt | Svagast punkt, eller vad som fattas |
|---|---|---:|---:|---|
| H, störning i marknaden | rang, SVAG | 824, från augusti 2007 | 2,21 | Indexet publicerades först 2022 och är beräknat bakåt. |
| P+7, arbetskraft | rang, SVAG | 7 512, tomt 1990–juni 2026 | 0,46 | Provet säger lite, se svagheterna. |
| J, lokal bankkris | rang, SVAG | 5 938, varav 875 visar 0,0000 | 0,08 | Effekten är liten. Aldrig etta. |
| M, kort marknadsfinansiering | föll i provet | 0 | – | Följer inte handlarnas egna svar om hårdare lånevillkor (samband 0,10). |
| P+3, ny teknik | föll i provet | 0 | – | Följer inte prisfallet på investeringsvaror (samband 0,03). |
| G, övervärdering | kandidat utan rang | 0 | – | Tecknet på fyra kvartal är inte fastställt, och ett fritt värderingsmått utan börskurs saknas. |
| G-FIN, överinvestering | UNKNOWN | 0 | – | Den nya dosen var noll 1999–2002, när Feds stab själv såg överinvesteringar. Kräver bolagsdata. |
| P, marknadsstopp | noll alla dagar utom 12 | 0 | – | Den direkta förlusten är under 0,01 och går inte att skilja från noll. |
| P+2, institutioner | UNKNOWN | 0 | – | Studierna gäller årtionden, inte fyra kvartal. |
| P+5, balansräkningar | UNKNOWN | 0 | – | Lägre skuldtjänst höjer BNP, svagare nyutlåning sänker. Nettot är nära noll. |
| P+8, flaskhalsar | UNKNOWN | 0 | – | Tecknet vänder efter 2000, och källans två metoder ger olika svar. |

**Mitt råd:** lägg inte fler försök på att pressa in G, P+2 och P+5 i måttstocken fyra kvartal. De verkar långsammare än så. Låt dem hellre stå utan rang.

## Grov ordinal uppskattning, ingen rang
Mellan vilka platser de åtta kunde ha hamnat om källornas yttersta tal gällde. Dag för dag i `tak_platser.csv.gz`.

{grov}

Något av de åtta kunde ha varit etta 9 633 av 20 812 dagar (46 procent), oftast P+3. I dag är det bara P+2 som kunde det (−0,86 mot B:s −0,75). Den gränsen är källagentens. Granskare B anser att den inte har stöd på fyra kvartal.

## Svagheter hos de tre nya
1. **P+7:s prov är svagare än det ser ut.** Jämförelseserien bygger på samma folkräkningar som dosen, så sambandet 0,85–0,93 säger lite. Det borde ha stått i förregistreringen. Utfallet påverkas inte, eftersom även EJ PRÖVBAR ger rang enligt reglerna. Provet gäller dessutom BLS siffror 1970–1989, medan dagens värde kommer från Feds harmoniserade serie. Steget från arbetskraft till BNP är ett antagande.
2. **H:s tal är härlett, inte läst direkt.** Det gav −0,94 vid årsskiftet 2014–15.
3. **En trög positiv kraft kan ligga över en kris som börjar.** P+7 var etta 7 januari–11 april 1974, under oljekrisen, med +0,26. Den största sänkande kraften var då −0,24. Visa därför alltid tecknet, och överväg en egen topplista för de sänkande.
4. **Klockan är publiceringsdagen**, som i v1.4, inte ägarens regel om 90 dagar.

## Oberoende omräkning
En agent som inte har sett motorn räknade om allt med egen kod, låst före körningen. 2 996 928 celler jämfördes: **inga oförklarade avvikelser, och alla domar är lika.** 434 celler skiljer högst 0,0001 eller en plats, eftersom omräkningen bara har v1.4:s fyra decimaler.

## Alla försök
- **Prov på riktiga serier: sex.** J, H, P+3, P+7 uppåt, P+7 nedåt och M. Därtill två varianter utan dom. Ingen omkörning.
- **Fällda före provet:** talen för P, P+2 (nedåt), P+5 och N, en ny dos för G-FIN och en för P+5, två försök med P+8, och M:s första försök.
- **Gick inte att pröva:** G.

{FAST}

## IT-racet, ägarens fråga
Ägaren frågade om den samlade lönsamheten i en grupp som tävlar om en ny teknik visar när en utrensning behövs. Det går att mäta, men bara bolag för bolag, och det är det G-FIN saknar. Beställningen till ChatGPT om Börsdata ligger i 1Yz0GxfLksXeZVmMaRufQFBUbEe4K1w20. Den beskriver läget och ger ingen rang förrän det finns ett publicerat BNP-tal.

## Nästa steg
- **Grok eller Muse:** granska kandidaten. Viktigast är H:s tal (−0,72 per enhet) och P+7:s prov.
- **ChatGPT:** visa de tre nya i en egen kolumn, med dom och etikett synliga. Byt huvudserie från v1.4 först när granskningen är klar. Då måste HOLD räknas om för 1 998 dagar.
- **Modellsessionen:** pröva K:s tidshorisont. ORSAK-1 ligger kvar på v1.3:s dagserie, så blanda inte in kandidaten där.

Väljaren handlar inte med aktier, så någon köp och behåll-rad finns inte.

Status: forskningsläge körd en gång och redovisad. Granskningsläge: oberoende omräknad i samma session, inte granskad av Grok, Muse eller ChatGPT. Ingen produktionsändring.
"""
open(UT, 'w', encoding='utf-8').write(t); print(len(t), 'tecken')
