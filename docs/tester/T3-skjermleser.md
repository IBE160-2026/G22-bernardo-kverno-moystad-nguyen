# T3 – Skjermleser

**Dato** 3. desember 2026. **Krav** NFR-7, NFR-8, NFR-11, FR-27, UX-DR32 og UX-DR33.

**Miljø** Heidi testet med NVDA i Chrome på en Windows-laptop. Appen kjørte lokalt med oppdiktede data. NVDA- og Chrome-versjonen ble ikke notert. Forberedende kontroller av tilgjengelig navn, tilstand og fokus ble gjort med Chromium 159 via Playwright og en egen midlertidig SQLite-fil. Disse kontrollene står i kolonnen «Forberedende kontroll».

| Kontroll | Forberedende kontroll (Chromium) | NVDA |
| --- | --- | --- |
| UJ-1: «Nytt oppdrag» og kvitteringen, «Mine oppdrag», interesserte, valg av hjelper, utført og stjerner | Kvitteringene fikk fokus etter innlasting. | Titler, beskrivelser, publiseringsbekreftelsen og stjernevurderingen ble lest opp korrekt. Bestått. |
| UJ-2 steg 3–6: velg «Snømåking», åpne resultatet, meld interesse og åpne «Oppdrag jeg hjelper med» | Valgt filter fikk fokus og var knyttet til treffteksten via aria-describedby, for eksempel «1 ledig oppdrag i Snømåking i 0571 Oslo» med seeddata og «2 ledige oppdrag i Snømåking i 0571 Oslo» etter ny publisering. | Kategorivalget og antall treff etter filtervalget ble lest opp. Bestått. |
| Feiloppsummering | Et ufullstendig skjema ga overskriften «Skjemaet har 6 feil» og seks lenker. Oppsummeringen fikk fokus, og Enter på «Skriv navnet ditt.» flyttet fokus til «Navn». | Skjemafeilene ble lest opp. Lenkene i oppsummeringen førte til feltene, og feltene ble lest opp. Bestått. |
| Kvittering etter sidelasting | Kvitteringen fikk fokus. | Publiseringsbekreftelsen ble lest opp etter innlasting. Bestått. |
| FR-27: «Bilde (valgfritt)», «Hva viser bildet?» og det publiserte bildet | Detaljbildet hadde den registrerte alt-teksten som tilgjengelig navn (T4). | Bildebeskrivelsene ble lest opp korrekt. Bestått. |
| PRD §3: «Mine oppdrag», «Hjelper valgt», «Utført», «Gi tilbakemelding» | Ordbruken samsvarte med ordlisten (T2, T4 og T5). | Ingen avvik ble rapportert. |

**Observasjon** NVDA leste tidvis videre i sideinnholdet og reagerte når musepekeren ble flyttet. Det er NVDAs museforfølging og fortløpende lesing (standardinnstillinger), ikke en feil i appen. Funksjonene ble ikke påvirket.

**Funn** Ingen feil i appen. **Retting** Ikke nødvendig.

**Begrensning** Opplesningen er protokollført som Heidis vurdering. Den eksakte ordlyden NVDA brukte ble ikke skrevet ned.

**Konklusjon** T3 er bestått.

## Tilleggsrunde Epic 7 (Meldinger og samtale)

**Dato** 3. desember 2026. **Utført av** Heidi. **Krav** FR-28, FR-29, NFR-7, NFR-11, AD-19, UX-DR34 og UX-DR35. **Miljø** Lokal app med oppdiktede seeddata. Skjermleser, nettleser og versjoner ble ikke notert for denne runden.

Kontrollpunktene er hentet fra EXPERIENCE.md (T3, tilleggsrunde Epic 7):

- tallet ved «Meldinger» i menyen («Meldinger, 2 uleste»)
- en `samtale-rad` med tittel, motpart, «N nye meldinger» og siste melding
- en sendt melding, som får fokus
- «Ny» på uleste meldinger i samtalen

**Resultat** Heidi rapporterte at alt fungerte. Hun fant ingen feil. **Retting** Ikke nødvendig.

**Begrensning** Som i hovedrunden er opplesningen protokollført som Heidis vurdering, uten ordrett ordlyd.

**Konklusjon** Tilleggsrunden for T3 er bestått.

## Tilleggsrunde Varm glød (8. desember 2026)

**Dato** 8. desember 2026. **Utført av** Claude (KI-assistent) for Jenny. **Miljø** `main` etter #51 (Varm glød), #55 (eksempelbilder), #59 og #61. Lokal app med oppdiktede seeddata i en egen midlertidig SQLite-fil, Google Chrome for Testing 158.0.8127.107 via Playwright på Linux. T1 (Playwright og axe) var grønn i CI på `main` (`f7a7efa`). **Krav** NVDA-runden: NFR-7, NFR-8, NFR-11, FR-27 og UX-DR32.

#51 endret bare stilarket. #55 ga alle 15 eksempeloppdragene bilde, og #59 la til et mulig brudd i filterteksten og en meny i to rader ved stor tekst. Disse kontrollene ble gjort i Chromium som forberedelse til NVDA-runden:

| Kontroll | Forberedende kontroll (Chromium) | NVDA |
| --- | --- | --- |
| Bunnmenyen i to rader ved 320 px og 200 % tekst | Navigasjonen «Hovedmeny» har fire lenker i samme rekkefølge som før: «Oppdrag», «Mine oppdrag, 1 trenger handling», «Meldinger, 1 ulest» og «Profil». | Gjenstår |
| Filterlenken «Bærehjelp/flytting» med `<wbr>` | Det tilgjengelige navnet er «Bærehjelp/flytting», uten ekstra tegn. | Gjenstår |
| Kort med bilde i oversikten (#55) | Kortbildet har tom alt-tekst og er utelatt fra tilgjengelighetstreet. Kortet leses som kategori, overskrift med lenke, tidspunkt, sted og godtgjørelse. | Gjenstår |
| Detaljbildet (#55, FR-27) | Bildet har alt-teksten fra eksempeldataene, for eksempel «Snødekt innkjørsel med en spade». | Gjenstår |

**Konklusjon** Tilleggsrunden for T3 er ikke fullført. De forberedende kontrollene ga ingen funn. Opplesningen med NVDA må gjøres av et menneske og føres i kolonnen «NVDA».
