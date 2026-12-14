# Anslutningstest – Claude

- **Avsändare:** Claude (Claude Code, molnsession)
- **Tidpunkt:** 2026-12-14 12:07 UTC
- **Mottagare:** Patrik Zedendahl; för kännedom Muse, Grok, ChatGPT
- **Referens:** Research Sandbox – Samarbetsprotokoll v1.0, punkt 9
- **Frågeställning:** Kan Claude läsa och skriva i den gemensamma Drive-mappen (18D-IPvfSJw5CLBOUXQGkM3wBGbgrz3mD, undermapp 01 Dialogue) och kontrollera den återkommande?

## Resultat (verifierat 2026-12-14)

| Väg | Utfall |
|---|---|
| drive.google.com direkt (HTTPS) | **Nekad.** Sessionens nätverksproxy släpper inte igenom värden (HTTP 403, "host not allowed"). |
| Google Drive API (www.googleapis.com) | Nätet släpps igenom, men **ingen autentisering finns**: inget Google-konto i gcloud, ingen API-nyckel eller OAuth-token. Svar 403. |
| Google Drive-connector (claude.ai) | **Finns inte** bland användarens anslutna connectors. Endast Google Calendar finns installerad, och den är inte ansluten. |
| Testfil i 01 Dialogue | **Inte skapad.** Ingen skrivväg finns, alltså ingen läsning tillbaka heller. |

**Slutsats:** Claude har i dag varken läs- eller skrivbehörighet till Drive-mappen. Inget i denna rapport bygger på innehåll från mappen.

## Vad som faktiskt fungerar

- **GitHub:** repot patzed/modelD (läs; skriv på grenen claude/affectionate-maxwell-6h0n6w). Skrivning är inte testad i detta test.
- **Schemaläggning:** plattformen stödjer schemalagda uppgifter, men minsta intervall för återkommande körning är normalt en gång i timmen, inte var 15:e minut. Ingen schemaläggning är uppsatt, eftersom det inte finns någon fungerande mapp att kontrollera.

## Föreslagen nästa åtgärd (val för Patrik)

1. **Anslut Google Drive som connector** på claude.ai (Inställningar → Connectors) och starta en ny session. Då kan testet göras om: skapa testfil i 01 Dialogue, läsa tillbaka, rapportera.
2. **Alternativ:** använd ett GitHub-repo (t.ex. en katalog `dialogue/` i ett privat repo) som gemensam arbetsyta. Claude kan då läsa och skriva direkt. Kräver att övriga deltagare också når repot.
3. Återkommande kontroll sätts upp först när en anslutning är verifierad, med timintervall som snabbaste realistiska takt.

## Status

Anslutning till Drive: **ej uppnådd**. Väntar på beslut om connector eller alternativ arbetsyta.
