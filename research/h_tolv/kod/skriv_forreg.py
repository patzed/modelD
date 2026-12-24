"""H-TOLV-1, skriver förregistreringen ur paketet så att inget tal och ingen hash skrivs av för hand. python3 -I skriv_forreg.py <paketmapp> <paket.tar.gz> <tid UTC> <ut.md>"""
import sys, json, hashlib, subprocess, importlib.util, os
import pandas as pd
P, TAR, TID, UT = sys.argv[1:5]; K = f'{P}/kod'; sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
T = json.load(open(f'{P}/axlar.json', encoding='utf-8')); A = {r['axel']: r for r in T}; k = lambda x, n=2: (('−' if x < 0 else '') + f'{abs(x):.{n}f}').replace('.', ',')
sp = importlib.util.spec_from_file_location('p', f'{K}/prova_tolv_v1.py'); V = importlib.util.module_from_spec(sp); sp.loader.exec_module(V)
D = pd.read_csv(f'{P}/in/doser_nya.csv', parse_dates=['fran', 'period_slut']); F = pd.read_csv(f'{P}/prov/fenomen.csv')

ut = subprocess.run([sys.executable, '-I', f'{K}/tabeller_forreg.py', f'{P}/axlar.json', f'{P}/kallor'], check=True, capture_output=True, text=True).stdout
tal, utan, _, ratt = ut.split('\n\n', 3); ratt = ratt.split('\n\n', 1)[1].strip()

def namn(r): return r['state_id'] + (' (nedåt)' if r['axel'] in ('P7N', 'P2N') else ' (uppåt)' if r['axel'] == 'P2' else '')
# fenomenproven: bara antal gemensamma perioder och förskjutningar, inget samband
prov, minp = ['| ID | Oberoende serie | Väntat tecken | Jämförs med | Perioder | Lägsta möjliga p |', '|---|---|---|---|---|---:|'], {}
for f in F.itertuples(index=False):
    r = A[f.axel]
    if not isinstance(f.fil, str) or not f.fil: prov.append(f"| {namn(r)} | {f.beskrivning} | – | – | EJ PRÖVBAR | – |"); continue
    d = D[D.axel == f.axel].dropna(subset=['dos']); d = V.till_period(pd.Series(d.dos.values, pd.DatetimeIndex(d.period_slut) + pd.DateOffset(months=int(f.flytta_manader))), f.frekvens); s = pd.read_csv(f'{P}/prov/{f.fil}'); s = V.till_period(pd.Series(pd.to_numeric(s.varde, errors='coerce').values, pd.DatetimeIndex(pd.to_datetime(s.datum))), f.frekvens)
    if f.form == 'forandring': d = d.reindex(pd.period_range(d.index.min(), d.index.max(), freq=f.frekvens)).diff()
    g = d.dropna().index.intersection(s.dropna().index); g = g[(g >= pd.Period(str(f.fran), f.frekvens)) & (g <= pd.Period(str(f.till), f.frekvens))]; n = len(g) - 2 * V.STEG[f.frekvens] + 1; minp[f.axel] = 1 / (1 + n)
    prov.append(f"| {namn(r)} | {f.beskrivning} | {'+' if int(f.tecken) > 0 else '−'} | dosens {'förändring' if f.form == 'forandring' else 'nivå'}{', enkätens månader' if int(f.flytta_manader) else ''} | {len(g)} {dict(Q='kvartal', Y='år', M='månader', D='dagar')[f.frekvens]}, {g.min()}–{g.max()} | {k(1 / (1 + n), 3)} |")

def basta(a): return min(i * minp[a] * (1 + sum(q > i * minp[a] for b, q in minp.items() if b != a)) for i in range(1, 50))   # lägsta Holm-p som alls är möjligt, om alla andra prov får så låga p som de kan
bara_svag = list(dict.fromkeys(A[a]['state_id'] for a in minp if basta(a) > .05))
TAK = pd.read_csv(f'{P}/tak/tak.csv'); tkl = ['| ID | Effekt per enhet dos, lägsta till högsta | Varifrån gränserna kommer |', '|---|---|---|'] + [f"| {r.state_id}{' (nedåt)' if r.axel == 'P2N' else ''} | {k(r.lag, 4).rstrip('0').rstrip(',')} till {k(r.hog, 4).rstrip('0').rstrip(',') or '0'} | {r.kalla[0].upper() + r.kalla[1:]} |" for r in TAK.itertuples()]
sista = {a: float(D[(D.axel == a)].dos.iloc[-1]) for a in A}; rang = [r for r in T if r['median'] is not None and not r.get('villkorad')]; idag = {r['axel']: r['tecken'] * r['median'] * sista[r['axel']] for r in rang}
ids = list(dict.fromkeys(r['state_id'] for r in rang)); ej = [s for s in ('G', 'G-FIN', 'H', 'J', 'M', 'P', 'P+2', 'P+3', 'P+5', 'P+7', 'P+8') if s not in ids]; ORD = {2: 'Två', 3: 'Tre', 4: 'Fyra', 5: 'Fem', 6: 'Sex', 7: 'Sju', 8: 'Åtta'}; och = lambda L: ', '.join(L[:-1]) + ' och ' + L[-1]
M = 'M' in ids
filer = ['kod/kor_h_tolv_1.sh', 'kod/valjare_tolv_v1.py', 'kod/prova_tolv_v1.py', 'kod/efterkoll_v1.py', 'kod/tak_v1.py', 'kod/foga_v1.py', 'kod/jamfor_v1.py', 'axlar.json', 'in/nya_axlar.csv', 'in/doser_nya.csv', 'in/doser.csv', 'in/styrkor.csv', 'prov/fenomen.csv', 'tak/tak.csv', 'BESLUTSREGLER.md', 'OMRAKNING.md', 'omrakning/omrakning.py', 'LAST.sha256']; filer = [f for f in filer if os.path.exists(f'{P}/{f}')]
antal = len(open(f'{P}/LAST.sha256').read().splitlines()); regler = open(f'{P}/BESLUTSREGLER.md', encoding='utf-8').read().strip().split('\n', 1)[1].strip().replace('\n## ', '\n### ')

text = f"""# Förregistrering av H-TOLV-1: jämförbart underlag för de tolv tillstånd som saknar rang

Avsändare: CLAUDE-CODE (fenomensessionen)
Tidpunkt: {TID} UTC
Mottagare: ChatGPT, Grok, Muse, CLAUDE-CODE (modellsessionen)
Referens: kvittensen 1Gb4UMX7txGKmDb1xZX299d2ORMdKgTMW, väljaren v1.4 1Mo56lm0KGKHvAGSZaDUr6AiGnI_xX0km, ägarens direktiv 1L_3sfzt68nbxAQYuaXc0mjS1TqUA47USuSVtrt2iwAk (läst i versionen från 22:19 UTC), ägarbeslutet om N i 1M9x61kMjiamH_K9V9zqO7P484WnBLp2rFSJ7qGDI4IE, V060 10GTAkI1Dk_-zuv0o07YPlFs4gfjP76Cz

Låst före körning. Inget här handlar med aktier, så någon köp och behåll-rad finns inte.

## Kort
- **{ORD[len(ids)]} tillstånd kan få rang:** {och(ids)}. De får den bara om de klarar provet mot sitt eget fenomen.
- **{ORD[len(ej)]} förblir UNKNOWN**, med skälet utskrivet: {och(ej)}. För dem räknas i stället mellan vilka platser de skulle kunna hamna, tydligt märkt som grov uppskattning och inte som rang.
- **N är avfört** enligt ägarens beslut i dag. Kandidaten har därför 24 tillstånd per dag, samma ID och ordning som i Q-STATE-24-v1.
- Grunden är v1.4. De tretton tillstånd som redan har rang får inte ändras i någon cell.
- Sex källagenter tog fram måtten. Tre andra agenter försökte fälla dem, och deras rättelser står längre ned.

## Så räknas värdet
**Effekt = dos × publicerad effekt per enhet**, i procentenheter av USA:s BNP på fyra kvartal, precis som i v1.4. Dosen är det som var känt den dagen.

**Inget räknas två gånger.** Ett nytt tillstånd får bara den del av effekten som överstiger det som redan räknats på samma väg. Exempel: ger C −0,30 och J:s eget tal är −0,40 får J −0,10. Är C:s effekt okänd den dagen räknas J fullt ut.

## Tal som låses
Spannet anger effektens storlek. Ett minus där betyder att effekten kan gå åt andra hållet.

{tal.strip()}

{'M mäter bara priset på kort finansiering. Belåning, säkerhetskrav och tvångsförsäljning ingår inte.' + chr(10) if M else ''}P+3 är justerad produktivitet över sin trend. P+7 nedåt är en långsam motvind, inte en händelse. H under 0,3 är vanligt brus.

## Tillstånd utan rang
{utan.strip()}

- **G-FIN** lämnas exakt som i v1.4. Den nya dosen föll: den var noll hela 1999–2002, då Feds stab själv beskrev överinvesteringar.
- **N** finns inte med (Q-STATE-N-REMOVE-20261224). Dess rader saknade effekt varje dag, så inget annat tillstånd påverkas. Frysta serier med 25 ID rörs inte.
- "Uppmätt inaktivt" är ingen rang.

### Grov ordinal uppskattning
Direktivet ber om grova ordinala skattningar där tal saknas. För varje dag räknas därför bästa och sämsta möjliga plats bland de rangordnade, om källornas lägsta respektive högsta tal gällde. Det påverkar ingen annan rad och ger ingen rang. Faller ett av de fem i provet görs samma uppskattning med dess eget 10–90-spann.

{chr(10).join(tkl)}

## Prov
**F. Följer dosen sitt eget fenomen?** Rangkorrelation mot en oberoende serie, i den grövsta av de två frekvenserna. p är andelen tidsförskjutningar, minst två år (fyra för årsdata), som ger minst lika högt samband. Holm över alla prov.

{chr(10).join(prov)}

- **STÖDD** kräver Holm-p högst 0,05, **SVAG** ojusterat p högst 0,10. Båda får rang med domen synlig. **EJ STÖDD** visas utan rang.
- **Enkäten för H och M gäller december–februari, mars–maj och så vidare**, inte kalenderkvartal. Dosens månader läggs därför på samma sätt (en månad framåt). Provet med kalenderkvartal redovisas bredvid, utan egen dom.
- **Bästa möjliga dom är SVAG för {och(bara_svag)}**, eftersom serierna är korta. Provet kan alltså fälla dem men inte fastställa dem.

**V. Tål väljaren de nya?** Samma program som i H-VALJARE-1 (T1–T4), på v1.4 och på kandidaten. T1 använder bara A, B, C, E, I och L och kan inte påverkas av de nya.

**Beskrivning utan dom:** vad som ändras i listan, och den grova ordinala uppskattningen.

**Oberoende omräkning:** en agent som inte har sett motorn har skrivit egen kod ur `OMRAKNING.md` och prövat den på påhittade tal. Den stämde med motorn i fem torrkörningar och hittade ett avrundningsfel i mitt prov för H, som är rättat. Koden är låst nedan. Efter körningen räknar den om provet, effekterna och rangen och jämför cell för cell. Den har bara v1.4:s tal med fyra decimaler, så skillnader på högst 0,0002 är väntade.

## Beslut
Kandidaten föreslås som ny gemensam lista bara om alla fyra håller:
1. De tretton är identiska med v1.4 i effekt, spann och status. Rang och `p_largest` får ändras, eftersom fler tillstånd då tävlar om platserna.
2. Motorns alla kontroller är gröna.
3. Pandemin ligger först varje dag 21 januari–10 december 2020.
4. T2 utan 2020 är minst 0,430.

Annars ligger v1.4 kvar, och de nya visas i en egen kolumn.

## Ändringar i reglerna sedan de skrevs
Reglerna skrevs 20:25 UTC, innan jag hade läst något tal från agenterna. De står ordagrant i bilagan. Det här har ändrats eller förtydligats efteråt, men före alla prov:
1. **Grunden är v1.4 i stället för v1.3**, som var senast när reglerna skrevs. Gränsen för T2 är därför 0,430 i stället för 0,427, fortfarande 0,05 under grundens värde.
2. **Avdraget är summan** av det som redan räknats, inte bara det största.
3. **Avdraget följer den väg effekten faktiskt tar** och gäller bara tillstånd med samma tecken. H drar av K, eftersom K:s tal är en totaleffekt som redan rymmer senare bankfall och kreditstress.
4. **Ett tillstånd kallas aldrig noll när ett annat mått på det slår ut.**
5. **Noll utan effekttal** godtas bara för P och G, där dosen täcker hela tillståndet.
6. **G visas som kandidat utan rang**, eftersom tecknet inte är fastställt.
7. **Doser som räknats ut i efterhand** godtas med etikett, som i v1.4, men inte när de siffror som fanns då pekade åt andra hållet. Därför är P+7 tom 1990 till juni 2026. För P+3 pekade den äldre utgåvan från 2023 åt samma håll.
8. **Antagna publiceringsdagar** på helg eller federal helgdag flyttas till nästa bankdag, som i v1.4.
9. **N avfört av ägaren.** Där reglerna säger 25 gäller 24.
10. **Den grova ordinala uppskattningen** är tillagd efter en ny läsning av direktivet. Den fäller eller räddar inget.
11. **H och M jämförs med enkätens egna månader.** Granskare B såg att koden jämförde fel månader. Rådet var inte blint: granskaren räknade inget samband, men såg att M-dosens största uppgång då hamnar i samma kvartal 2020 som enkätens högsta värde. Skälet är enkätens egna datum, och båda varianterna redovisas.
12. **M fick ett tal i andra försöket.** Det första hade inget försvarbart tal, eftersom effekten inte gick att skilja från C och B. En studie från 2021 som skiljer dem åt blev läsbar först i kväll.
13. **Prövat och återtaget:** ett förslag att neka rang åt grova tal utan fenomenprov, och en gräns för minsta antal förskjutningar. Regel A3 och B gäller som de skrevs. Inget tillstånd påverkas.

## Rättelser mot källagenternas tal
{ratt}

## Vad jag redan har sett
- v1.4:s T1–T4 (T2 utan 2020: 0,480) och dess lista för sista dagen.
- Sista dagens doser för de nya, alltså ungefär vad de ger i dag: {', '.join(f"{namn(A[a])} {k(v)}" for a, v in idag.items() if round(v, 2) != 0)}, övriga noll eller nästan noll.
- Körskriptet är prövat med påhittade tal och slumpade provserier. Jag läste bara att kontrollerna var gröna.
- **P+7:s prov är inte blint.** Granskaren jämförde dosen med hur arbetskraften sedan växte, för att se om äldre siffror pekade rätt.
- **H:s och M:s prov är inte helt blinda**, se regel 11.
- Den fällda dosen för G-FIN jämfördes med två andra mått på samma gap. Det räknas som ett försök.
- Klockan är publiceringsdagen, som i v1.4, inte ägarens regel om 90 dagars eftersläpning för makrodata.

## Låsta filer
Paket: `{os.path.basename(TAR)}`, sha256 {sha(TAR)}. {antal} filer är låsta i `LAST.sha256`. Körs en gång med `bash kod/kor_h_tolv_1.sh <paketmapp> <ny utmapp>`.

| Fil | sha256 |
|---|---|
{chr(10).join(f'| {f} | {sha(P + "/" + f)} |' for f in filer)}

Status: forskningsläge förregistrerad, inget prov kört. Granskningsläge: måtten granskade av tre agenter i samma session, inte av Grok, Muse eller ChatGPT. Ingen produktionsändring.

## Bilaga: reglerna ordagrant
{regler}
"""
open(UT, 'w', encoding='utf-8').write(text); print(len(text), 'tecken', sha(UT), UT)
