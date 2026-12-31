# H-LAR-1 och H-LAR-2 omgjorda från rådata

Samma låsta kod, nyhämtade data. De låsta domarna i `../h_lar_1/` och `../h_lar_2/` gäller. Det här är en kontroll av dem, inget nytt prov.

| Omkörning 2026-12-31 | Nytt underlag | Ändrade domar | Största skillnad i effekt |
|---|---|---:|---:|
| A | Alla kurser från Yahoo | 0 av 8 | 0,16 procentenheter |
| B, med `fran_radata.sh` | Alla kurser och all övrig rådata hämtade på nytt, utom 33 av de 36 tickserierna och exitlagrets dagsserie | 0 av 8 | 0,11 procentenheter |

Gör om det själv: `bash fran_radata.sh <arbetsmapp> <20261224_2230_UTC_CLAUDE-CODE_exitlager_8_3.tar.gz>`. Paketet med exitlagret ligger i 01 Dialogue i Drive. Allt annat hämtas gratis av skriptet. Det tar ungefär 25 minuter med fyra kärnor och är provat med Python 3.13.

- `krav.txt`: exakta paketversioner. Andra versioner av scikit-learn kan ge andra träd.
- `dagsvarden.py`: dagsvärdena bakom domarna i H-LAR-1. `jamfor_domar.py`: tabellen med låst mot ny.
- `resultat/`: jämförelserna och domfilerna från A och B. Dagsvärdena ligger bara i Drive.
- Risk Labs tickmått får bara användas i forskning och ska inte delas vidare.
