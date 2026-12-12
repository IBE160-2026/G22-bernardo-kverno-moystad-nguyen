# T4 – Bredder, zoom og stor tekst

**Dato** 3. desember 2026. **Krav** NFR-6, NFR-7, FR-27, UX-DR32 og UX-DR33.

**Miljø** Windows, Chromium 159.0.8154.6 gjennom Playwright. Lokal app med egen midlertidig SQLite-fil, seed med oppdiktede personer og fast testklokke. Bredder ble satt i CSS-piksler. Høyden var 800 px for skjermbildene. Flyten ble kjørt med et skript.

| Bredde | UJ-1 (Kari) | UJ-2 (Ola) |
| --- | --- | --- |
| 360 px | [Publisert oppdrag](skjermbilder/t4-uj1-360.png) | [Meldt interesse](skjermbilder/t4-uj2-360.png) |
| 768 px | [Publisert oppdrag](skjermbilder/t4-uj1-768.png) | [Meldt interesse](skjermbilder/t4-uj2-768.png) |
| 1280 px | [Publisert oppdrag](skjermbilder/t4-uj1-1280.png) | [Meldt interesse](skjermbilder/t4-uj2-1280.png) |

På alle tre bredder fylte Kari ut «Nytt oppdrag» med dato, klokkeslett og «Uten betaling». «Bilde (valgfritt)» tok imot et generert JPEG-testbilde, og «Hva viser bildet?» ga bildet alt-teksten «Ensartet testflate». Ved 360 px stod skjemaet i to steg. Ved 768 og 1280 px stod det på én side. Etter publisering var bildet synlig. Ola filtrerte på «Snømåking» (to treff), åpnet det samme oppdraget, meldte interesse og fant oppdraget under «Oppdrag jeg hjelper med». På de to avbildede sidene var dokumentbredden lik visningsbredden ved hver oppløsning. De kontrollerte knappene og overskriftene fulgte ordbruken i PRD §3.

| Kontroll | Observasjon og retest |
| --- | --- |
| 320 CSS px med 200 % CSS-rotstørrelse | Før retting bredde 366 px på detaljsiden med og uten bilde. Logoens navn ga utslaget. Etter at navnet kunne brytes, var begge 320 px. |
| Tekstavstand (WCAG 1.4.12) med 200 % CSS-rotstørrelse | Skriptet satte linjehøyde 1,5, bokstavavstand 0,12 em, ordavstand 0,16 em og avstand etter avsnitt 2 em. Etter logorettingen ga kvitteringen bredde 329 px og merket «Teknologihjelp» 358 px. Etter retting av tekstbrytingen var begge detaljtilstandene, steg 2 og tilbakemeldingsskjemaet 320 px. Den automatiserte retesten ligger i T1 (`test_stor_tekst_og_tekstavstand_ved_320`). Den dekker detaljsiden med og uten bilde, tilbakemeldingsskjemaet med og uten feiloppsummering, steg 2 og «Mine oppdrag» med statusmerker. Logoen og merkene deles med bindestrek (`hyphens: auto`, `lang="nb"`), slik at ord ikke brytes midt i uten tegn. |
| 200 % nettleserzoom og 400 % på 1280 px | Chromiums fanezoom ble satt til 200 % og 400 % med en midlertidig testutvidelse. På detaljsiden med bilde var dokumentbredden henholdsvis 640 og 320 CSS px, lik visningsbredden. Bildet var synlig ved begge zoomnivåene. Heidi gjennomførte hele flyten ved 200 % nettleserzoom i Chrome på Windows-laptop. Ingen problemer med lesbarhet, navigasjon eller skjemaer. Bestått. |
| 200 % tekst i operativsystemet | Heidi satte skjermskaleringen i Windows til 200 % (Innstillinger > System > Skjerm > Skala) og gjennomførte flyten i Chrome. Ingen problemer med lesbarhet, navigasjon, skjemaer eller funksjonalitet. Bestått. Skjermskalering forstørrer hele grensesnittet. Forstørring av bare tekst er dekket av kontrollen med 200 % CSS-rotstørrelse over. |
| Liggende fysisk telefon | Heidi brukte en Android-telefon med Chrome i liggende retning, med skjermtastaturet åpent og fokus i et felt. Bunnmenyen og feltet kunne nås, og skjemaene fungerte. Bestått. Telefonmodell og Chrome-versjon ble ikke notert. |

Ved hver av de tre breddene valgte Kari Ola som hjelper og fikk kvitteringen i fokus. Testserverens klokke ble flyttet forbi oppdragstidspunktet. Kari markerte så oppdraget som utført og sendte fire stjerner, med kvittering. Ved emulert liggende størrelse 700 × 390 px lå bunnmenyen i dokumentflyten, men programmatisk feltfokus alene garanterte ikke at hele feltet var i utsnittet. Emuleringen har ikke skjermtastatur og ruller ikke slik en ekte nettleser gjør ved fokus, så observasjonen ble avgjort med den fysiske telefonen. På liggende Android-telefon kunne både feltet med fokus og bunnmenyen nås (se tabellen over). Det er ikke et funn.

## Manuell funksjonstest på laptop

Heidi rapporterte 3. desember 2026 at hun i Chrome opprettet to fiktive brukere i samme kommune, publiserte et oppdrag med bilde som hver av brukerne, lot dem hjelpe på hverandres oppdrag, markerte oppdrag som utført og ga tilbakemelding. Alle stegene ble gjennomført. Testen var en funksjonstest uten egne UU-kontrollpunkter, og den supplerer tabellen over. Operativsystem, Chrome-versjon, visningsbredde og zoomnivå ble ikke oppgitt for denne økten.

## Konklusjon

**Funn** Vannrett rulling ved 320 px med forstørret tekst (logo, kvittering og kategorimerke) ble rettet og testet på nytt (se tabellen over). De manuelle kontrollene 3. desember 2026 ga ingen nye funn. **Retting** Ikke nødvendig utover tekstbrytingen.

T4 er bestått.

## Tilleggsrunde Varm glød (8. desember 2026)

**Dato** 8. desember 2026. **Utført av** Claude (KI-assistent) for Jenny. **Miljø** `main` etter #51 (Varm glød), #55 (eksempelbilder), #59 og #61. Lokal app med oppdiktede seeddata i en egen midlertidig SQLite-fil, Google Chrome for Testing 158.0.8127.107 via Playwright på Linux. T1 (Playwright og axe) var grønn i CI på `main` (`f7a7efa`). **Krav** NFR-6, NFR-7, FR-27, UX-DR32 og UX-DR33.

| Kontroll | Resultat |
| --- | --- |
| 360, 768 og 1280 px, høyde 800 px | Oversikten som Ola med fire kort, alle med bilde (#55), og detaljsiden «Måke snø i innkjørselen». Dokumentbredden var lik visningsbredden på alle tre bredder. |
| 320 px med 200 % CSS-rotstørrelse, med og uten tekstavstand (WCAG 1.4.12) | Oversikten, detaljsiden, «Profil» og «Meldinger». **Før retting** var oversikten 437 px bred, og 515 px med tekstavstand. Filterpillen «Bærehjelp/flytting» var 405 px bred. Funnet fantes også før #51. Hovedrunden kontrollerte detaljsiden, men ikke kategorifilteret. **Etter retting** var alle fire sidene 320 px brede. |

**Funn** Vannrett rulling på oversikten ved 320 px og 200 % tekst, fra kategorifilteret. I tillegg ble ordene i bunnmenyen brutt midt i («Opp / dra / g»), uten vannrett rulling.

**Retting** (#59 og #61)

- «Bærehjelp/flytting» har et mulig brudd ved skråstreken (`<wbr>`). Filterpillene har mindre luft når teksten er stor i forhold til bredden, og teksten kan brytes som siste utvei (`overflow-wrap: anywhere`).
- Bunnmenyen står i to rader med to valg når teksten er stor i forhold til bredden. Teksten beholder full størrelse og krympes ikke (WCAG 1.4.4). Grensen er i em av menyens egen tekststørrelse (`@container (max-width: 17em)`), så menyen er uendret med vanlig tekst.
- T1 har fått oversikten i `test_stor_tekst_og_tekstavstand_ved_320` og to nye tester: `test_bunnmenyen_far_to_rader_ved_stor_tekst` og `test_kategorifilteret_brytes_etter_skrastreken`. Den første feilet før rettingen.

**Begrensning** 200 % og 400 % nettleserzoom, liggende telefon og skjermtastatur ble ikke prøvd på nytt i denne runden.

**Konklusjon** Tilleggsrunden for T4 er bestått etter rettingen.
