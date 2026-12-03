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
| Uvalgte stjerner mot siden | #7B6C5D | #E3D3B3 | 3,43:1 |

**Tvungne farger** Chromium emulerte `forced-colors: active`. Ola byttet fra «Alle» til «Snømåking», fikk ett treff i seedtilstanden, åpnet «Måke snø i innkjørselen» og meldte interesse. Valgt filter hadde fremdeles tekst og tilgjengelig aktiv-tilstand. Statusen hadde ordene «Status» og «Åpen», og interessekvitteringen fikk fokus. Den tilgjengelige bildeteksten var «Snødekt innkjørsel med en spade». Ordbruken i de kontrollerte knappene og overskriftene fulgte PRD §3.

Den sammenhengende testen ble også kjørt ved 361 px i tvungne farger. Kari la inn testbildet via «Bilde (valgfritt)» og alt-teksten via «Hva viser bildet?». Ola fant bildet med samme tilgjengelige navn, meldte interesse og fant oppdraget under «Mine oppdrag». Kari valgte Ola, markerte oppdraget som utført og sendte fire stjerner. Visuell inspeksjon av valgte kategorier, stjerner og fokus gjenstår, sammen med kontrastmåling av valgt stjerne og fokus i toppmenyen.
