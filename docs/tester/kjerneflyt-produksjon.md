# Kjerneflyten klikket gjennom i produksjon (sluttkontroll, #37)

**Dato** 13. desember 2026 kl. 00.02–00.15 (norsk tid). **Krav** UJ-1 og UJ-2, FR-1, FR-4, FR-5, FR-12, FR-14, FR-15, FR-16, FR-19, FR-20, FR-28 og AR-10.

**Utført av** Claude (KI-assistent) for Jenny, i den innebygde nettleseren i Claude-appen på Jennys Windows-PC. Jenny godkjente på forhånd at det ble laget to oppdiktede kontoer som skulle slettes etterpå. Jenny skrev selv inn passordene ved innlogging og sletting.

**Miljø** <https://nabolagshelten.vercel.app/>, publisert fra `main` (siste kodeendring `f3da042`, #43). PR #64 og #65 var ikke flettet. Vinduet var 1024 px bredt.

**Testdata** To oppdiktede kontoer i 0571 Oslo: «Test Giver» (oppdragsgiver) og «Test Hjelper». Oppdraget «Testoppdrag: vanne planter» i kategorien «Annet», 13. desember kl. 12.00, uten betaling. Telefonnumrene 410 00 091 og 410 00 092 er oppdiktet.

## Slik er skjermbildene laget

Den innebygde nettleseren kan ikke lagre skjermbilder som filer. Etter hvert steg ble derfor siden lagret slik produksjonen leverte den: HTML-en, med stilarket og bildene lagt inn i fila og uten skript. Skjermbildene er laget fra disse filene med Chromium (Playwright) i 1024 px bredde, uten nettverk. Utseendet er det samme som i produksjon, med ett unntak: bekreftelsesdialogen i bilde 9 vises under kortet i stedet for som et vindu over siden, fordi en lagret side ikke kan åpne dialogen som modal. Teksten i hvert steg ble også lest direkte fra siden i produksjon og står i tabellen.

## Resultat

| # | Steg | Hvem | Det siden viste | Skjermbilde |
|---|---|---|---|---|
| 1 | Registrere seg (FR-1) | Begge | Begge kontoene ble opprettet og kom rett til oversikten. | – |
| 2 | Legge ut oppdrag (FR-5, UJ-1 steg 1–3) | Giver | Skjemaet med forhåndsvisningen «Slik vises oppdraget for andre.» Etter «Publiser»: «Oppdraget er lagt ut.», status «Åpen» og «Ingen har meldt interesse ennå. Oppdraget vises for alle som ser på 0571 Oslo.» | [01](skjermbilder/prod-kjerneflyt/01-nytt-oppdrag.png), [02](skjermbilder/prod-kjerneflyt/02-oppdraget-lagt-ut.png) |
| 3 | Finne oppdraget i oversikten (FR-10, UJ-2) | Hjelper | «1 ledig oppdrag i 0571 Oslo» med kortet for testoppdraget. | [03](skjermbilder/prod-kjerneflyt/03-oversikt-hjelper.png) |
| 4 | Melde interesse med melding (FR-12, FR-28) | Hjelper | «Du har meldt interesse. Under Mine oppdrag ser du om Test Giver har valgt deg.» | [05](skjermbilder/prod-kjerneflyt/05-interesse-meldt.png) |
| 5 | Se interesserte (FR-14, FR-18) | Giver | «Mine oppdrag» viste «1 oppdrag trenger at du gjør noe.» og «Velg hjelper». Detaljene viste «1 har meldt interesse» med meldingen fra Test Hjelper. | [07](skjermbilder/prod-kjerneflyt/07-interesserte-giver.png) |
| 6 | Svare i samtalen (FR-28) | Giver | Samtalen viste meldingen fra Test Hjelper (kl. 00.04) og svaret (kl. 00.09). | [08](skjermbilder/prod-kjerneflyt/08-melding-sendt-giver.png) |
| 7 | Velge hjelper (FR-15, FR-16) | Giver | Dialogen «Velge Test Hjelper?» med «Dere får se hverandres telefonnummer.» Etterpå: «Du har valgt Test Hjelper. Avtal detaljene direkte.», status «Hjelper valgt» og hjelperens telefonnummer. | [09](skjermbilder/prod-kjerneflyt/09-velge-hjelper-dialog.png), [10](skjermbilder/prod-kjerneflyt/10-hjelper-valgt-giver.png) |
| 8 | Markere som utført (FR-19) | Hjelper | «Marker som utført» var tilgjengelig fra kl. 00.00 på oppdragsdagen. Etterpå: «Oppdraget er markert som utført.» og status «Utført». | [12](skjermbilder/prod-kjerneflyt/12-utfort-hjelper.png) |
| 9 | Gi tilbakemelding (FR-20) | Hjelper | 5 av 5 stjerner med kommentar. «Takk! Tilbakemeldingen er lagt til i Test Givers profil.» | [13](skjermbilder/prod-kjerneflyt/13-tilbakemelding-hjelper.png) |
| 10 | Slette kontoen (FR-4) | Hjelper | Slettesiden forklarte hva som slettes og hva som blir stående. Etter riktig passord: «Kontoen din er slettet.» | – |
| 11 | Se tilbakemeldingen etter slettingen (FR-4, FR-21) | Giver | Profilen viste «5,0 av 5, 1 vurdering» «Fra Slettet bruker». Oppdraget viste ikke skjemaet for tilbakemelding til hjelperen, fordi hjelperen var slettet. | [17](skjermbilder/prod-kjerneflyt/17-profil-giver.png) |
| 12 | Slette kontoen (FR-4, AR-10) | Giver | «Kontoen din er slettet.» | [18](skjermbilder/prod-kjerneflyt/18-konto-slettet-giver.png) |

**Funn** Ingen feil i appen. Hele kjerneflyten virket i produksjon.

**Begrensninger**
- Oppdragsgiverens tilbakemelding (FR-20 for giveren) ble ikke prøvd. Hjelperen ble slettet først, og da viser appen ikke skjemaet, slik FR-4 er laget. Oppdragsgiverens «Marker som utført» ble heller ikke prøvd, fordi den først er mulig når tidspunktet er passert.
- Testen ble gjort i én nettleser og én bredde. Mobil ble ikke prøvd i produksjon. Bredder og zoom er dekket av T4.
- KI-forslaget ble ikke brukt. Produksjonen kjørte det i mock-modus (se avviket i leveransekontrollen). Avviket ble rettet 13. desember, og KI-forslaget ble prøvd i klikktesten etter #65 under.

**Opprydding** Begge kontoene er slettet. Testoppdraget er utført, så etter FR-4 blir det stående i databasen med «Slettet bruker» for begge partene. Det vises ikke i oversikten, som bare viser åpne oppdrag (FR-10). Heidi kan slette det i Supabase sammen med den gamle testkontoen fra T3 (AR-10). Oppdraget (id 12) ble slettet 14. desember, se leveransekontrollen.

## Kort klikktest etter #65, 13. desember 2026 kl. 16.32

**Hvorfor** PR #65 delte `app/oppdrag/service.py` i mindre moduler, og PR #67 byttet KI-modell. Kjerneflyten ble derfor prøvd på nytt i produksjon etter at begge var publisert (Deploy-kjøring 49127535723, commit `4bf66e4`).

**Utført av** Claude for Heidi, med et Playwright-skript i Chromium (1024 px) mot <https://nabolagshelten.vercel.app/>. Heidi ba om testen. To oppdiktede kontoer («Klikktest Giver» og «Klikktest Hjelper», 0571 Oslo, telefonnumrene 410 00 093 og 410 00 094) ble laget med tilfeldige passord som aldri ble skrevet ut, og slettet til slutt.

| # | Steg | Det siden viste |
|---|---|---|
| 1 | Registrere seg (FR-1) | Begge kontoene ble opprettet og kom til oversikten. |
| 2 | Få forslag (FR-23–FR-25) | Teksten ved knappen sa at teksten sendes til en ekstern KI-tjeneste. Tre forslag ble vist, for beskrivelse, tittel og kategori. Beskrivelsesforslaget ble brukt. Tittelforslaget var «Vanning av planter i helgen» og kategoriforslaget Hage. Mock ville ha foreslått «Annet», fordi «planter» ikke er et nøkkelord, så forslagene kom fra `meta/muse-ember-1.1:free`. [01](skjermbilder/prod-klikktest-etter-65/01-ki-forslag.png) |
| 3 | Legge ut oppdrag (FR-5) | «Oppdraget er lagt ut.», status Åpen. |
| 4 | Oversikten (FR-10) | Oppdraget ble vist for hjelperen i 0571. |
| 5 | Melde interesse med melding (FR-12, FR-28) | «Du har meldt interesse.» |
| 6 | Velge hjelper (FR-14–FR-16) | «Du har valgt Klikktest Hjelper. Avtal detaljene direkte.» og hjelperens telefonnummer. [02](skjermbilder/prod-klikktest-etter-65/02-hjelper-valgt-giver.png) |
| 7 | Hjelperen ser valget (FR-16) | Status «Hjelper valgt» og giverens telefonnummer. |
| 8 | Avbryte oppdraget (FR-7) | Status Avbrutt. [03](skjermbilder/prod-klikktest-etter-65/03-avbrutt-giver.png) |
| 9 | Slette kontoene (FR-4, AR-10) | «Kontoen din er slettet.» for begge. |

**Funn** Ingen feil. Stegene går gjennom kode som #65 flyttet til egne moduler, blant annet `legge_ut.py` (legge ut), `interesse.py` (melde interesse), `telefon.py` (telefonnummer til motparten) og `redigere.py` (avbryte). Valget av hjelper ligger fortsatt i `service.py`.

**Ikke prøvd** «Marker som utført» og tilbakemelding, fordi tidspunktet ikke var passert. De ble prøvd i hovedrunden over, og de automatiske testene dekker dem.

**Opprydding** Begge kontoene er slettet. Testoppdraget ble slettet helt sammen med kontoen til «Klikktest Giver», fordi FR-4 sletter egne oppdrag som er Åpne eller Avbrutte når kontoen slettes. Det er ikke noe igjen av det i databasen. (Rettet 14. desember: versjonen fra 13. desember sa feilaktig at oppdraget ble stående uten navn.)