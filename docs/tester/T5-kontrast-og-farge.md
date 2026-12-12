# T5 – Kontrast og farge

**Dato** 3. desember 2026. **Krav** NFR-7, NFR-8, FR-27, UX-DR32 og UX-DR33.

**Miljø** Windows, Chromium 159.0.8154.6 via Playwright, separat midlertidig SQLite-fil og oppdiktede seeddata. Fargene ble lest fra beregnet CSS i appen. Forholdstallene ble regnet ut med relativ luminans, og sammenlignet med DESIGN. Grensen er 4,5:1 for tekst og 3:1 for relevante kanter og fokusringer.

| Kontrollert element | Forgrunn eller kant | Bakgrunn | Kontrast |
| --- | --- | --- | --- |
| Brødtekst på oversikten | #2F302D | #E3D3B3 | 9,00:1 |
| E-postfeltets tekst | #2F302D | #F4E8CF | 10,93:1 |
| Feltkant mot side / feltflate | #7B6C5D | #E3D3B3 / #F4E8CF | 3,43 / 4,17:1 |
| Fokusring rundt e-postfeltet mot siden | #2F302D | #E3D3B3 | 9,00:1 |
| Primærknapp på oversikten | #F4E8CF | #47553F | 6,55:1 |
| Valgt filterkant mot filterflaten / siden | #47553F | #EEE5D3 / #E3D3B3 | 6,36 / 5,39:1 |
| Tekst i valgt filter | #2F302D | #EEE5D3 | 10,61:1 |
| Topplinjetekst | #F4E8CF | #47553F | 6,55:1 |
| «Åpen», tekst og kant mot merke | #47553F | #CBDDC1 | 5,55:1 |
| «Hjelper valgt», tekst og kant mot merke | #81432C | #EBC7BC | 4,84:1 |
| «Utført», tekst og kant mot merke | #4D5829 | #F4E8CF | 6,30:1 |
| «Avbrutt», tekst og kant mot merke | #5E5347 | #D2CABD | 4,61:1 |
| Feiloppsummering, tekst og venstrekant mot flaten | #81432C | #EEE5D3 | 6,05:1 |
| Uvalgte stjerner mot siden / kortet | #7B6C5D | #E3D3B3 / #EEE5D3 | 3,43 / 4,05:1 |
| Valgt stjerne mot siden / kortet | #47553F | #E3D3B3 / #EEE5D3 | 5,39 / 6,36:1 |
| Fokusring rundt stjernevalg mot siden / kortet | #2F302D | #E3D3B3 / #EEE5D3 | 9,00 / 10,61:1 |
| Fokusring i toppmenyen mot topplinjen | #EBC7BC | #47553F | 5,09:1 |
| Fokusring i bunnmenyen mot menyflaten | #EBC7BC | #47553F | 5,09:1 |
| Kvittering, tekst og venstrekant mot flaten | #47553F | #EEE5D3 | 6,36:1 |
| Feiltekst ved feltet mot siden / kortet | #81432C | #E3D3B3 / #EEE5D3 | 5,13 / 6,05:1 |

Radene fra «Valgt stjerne» og nedover ble regnet ut 3. desember 2026 fra fargetokenene i `app/core/static/css/app.css`. Det gjelder `.stjerner__valg`, `.stjerner__valg:has(:focus-visible)`, `.meny :focus-visible`, `.melding` og feiltekstene. Det er de samme tokenene som den beregnede stilen i radene over kommer fra. Fokusringen i begge menyene er også målt i nettleseren: `test_fokusringen_i_menyen_har_kontrast_mot_menyflaten` i `tests/e2e/test_klientatferd.py` leser `outlineColor` ved tastaturfokus. Bunnmenyen ligger utenfor topplinjen og får blush gjennom `.meny :focus-visible`. Alle de målte parene svarer til kontrasttabellen i DESIGN, og ingen ligger under kravet.

**Tvungne farger** Chromium emulerte `forced-colors: active`. Ola byttet fra «Alle» til «Snømåking», fikk ett treff i seedtilstanden, åpnet «Måke snø i innkjørselen» og meldte interesse. Valgt filter hadde fremdeles tekst og tilgjengelig aktiv-tilstand. Statusen hadde ordene «Status» og «Åpen», og interessekvitteringen fikk fokus. Den tilgjengelige bildeteksten var «Snødekt innkjørsel med en spade». Ordbruken i de kontrollerte knappene og overskriftene fulgte PRD §3.

Den sammenhengende testen ble også kjørt ved 361 px i tvungne farger. Kari la inn testbildet via «Bilde (valgfritt)» og alt-teksten via «Hva viser bildet?». Ola fant bildet med samme tilgjengelige navn, meldte interesse og fant oppdraget under «Mine oppdrag». Kari valgte Ola, markerte oppdraget som utført og sendte fire stjerner.

## Manuell gjennomgang

**Dato** 3. desember 2026. **Utført av** Heidi. **Miljø** Windows-laptop med Chrome og Windows' kontrasttema (tvungne farger), lokal app med oppdiktede data.

| Kontrollpunkt | Resultat |
| --- | --- |
| Fokusmarkering synlig, også i kontrasttema | Bestått |
| Valgt kategori kan skilles fra uvalgte uten farge | Bestått |
| Stjernevurdering kan forstås uten farge | Bestått |
| Tekst og status kan leses | Bestått |

**Funn** Ingen feil. **Retting** Ikke nødvendig.

**Konklusjon** T5 er bestått.

## Tilleggsrunde Varm glød (8. desember 2026)

**Dato** 8. desember 2026. **Utført av** Claude (KI-assistent) for Jenny. **Miljø** `main` etter #51 (Varm glød), #55 (eksempelbilder), #59 og #61. Lokal app med oppdiktede seeddata i en egen midlertidig SQLite-fil, Google Chrome for Testing 158.0.8127.107 via Playwright på Linux. T1 (Playwright og axe) var grønn i CI på `main` (`f7a7efa`). **Krav** NFR-7, NFR-8, UX-DR1 og UX-DR2.

#51 innførte nye flater: lys sandbunn med glød av blush og salvie, varmt hvite kort og felt, en topplinje med gradient og nye filterpiller. Fargene ble lest som beregnede CSS-variabler i appen, og forholdstallene ble regnet ut med relativ luminans. For gløden er de to glødfargene regnet som verste tilfelle, siden de er mørkere enn sandbunnen.

| Kontrollert element | Forgrunn eller kant | Bakgrunn | Kontrast |
| --- | --- | --- | --- |
| Brødtekst og fokusring | #2F302D | sandbunn #F7F1E8 / blush #F2D6CB / salvie #CFE1C6 / kort #FFFDF9 / filterpille #F6EEE4 | 11,83 / 9,65 / 9,64 / 13,07 / 11,55:1 |
| Dempet tekst | #6E4E3A | sandbunn / blush / salvie / kort / filterpille | 6,65 / 5,42 / 5,42 / 7,35 / 6,49:1 |
| Feltkant og kant på filterpille | #7B6C5D | sandbunn / blush / salvie / kort / filterpille | 4,51 / 3,68 / 3,68 / 4,99 / 4,41:1 |
| Primærfarge (valgt filter, valgt stjerne) | #47553F | sandbunn / blush / salvie / kort / filterpille | 7,09 / 5,78 / 5,77 / 7,83 / 6,92:1 |
| Topplinjetekst | #F4E8CF | gradient #47553F → #56684B | 6,55 → 4,97:1 |
| Fokusring i menyene | #EBC7BC | gradient #47553F → #56684B | 5,09 → 3,86:1 |
| Tekst i valgt filter og primærknapp | #F4E8CF | #47553F | 6,55:1 |
| Tekst i filterpille | #4B3324 | #F6EEE4 | 10,16:1 |
| Tall i menyen | #4B3324 | #EBC7BC | 7,47:1 |
| Feiloppsummering og feiltekst | #81432C | kort / sandbunn / blush / salvie | 7,45 / 6,75 / 5,50 / 5,50:1 |
| Kvittering, tekst og venstrekant | #47553F | kort #FFFDF9 | 7,83:1 |

Alle tekstpar er over 4,5:1, og alle kanter og fokusringer er over 3:1. Statusmerkene har de samme fargeparene som i hovedrunden.

**Funn** Ingen. **Retting** Ikke nødvendig.

**Begrensning** Windows' kontrasttema (tvungne farger) ble ikke prøvd på nytt i denne runden.

**Konklusjon** Tilleggsrunden for T5 er bestått.
