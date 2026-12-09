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

## Tilleggsrunde Varm glød (8.–9. desember 2026)

**Krav** NFR-7, NFR-8, NFR-11, FR-27 og UX-DR32. #51 endret bare stilarket. #55 ga alle 15 eksempeloppdragene bilde, og #59 la til et mulig brudd i filterteksten og en meny i to rader ved stor tekst.

**Forberedende kontroll** 8. desember 2026, utført av Claude (KI-assistent) for Jenny. `main` etter #51, #55, #59 og #61, lokal app med oppdiktede seeddata, Google Chrome for Testing 158.0.8127.107 via Playwright på Linux. T1 var grønn i CI på `main` (`f7a7efa`).

**NVDA** 9. desember 2026, utført av Jenny med NVDA 2026.3.2 i Microsoft Edge på en Windows-laptop. Edge-versjonen ble ikke notert. Testen ble kjørt i produksjon (nabolagshelten.vercel.app) med en oppdiktet konto i 0571 og et testoppdrag i «Bærehjelp/flytting» med et generert testbilde og bildeteksten «Brun kommode med tre skuffer». Opplesningen ble logget i NVDAs taleviser og er gjengitt ordrett under, med NVDAs egen tegnsetting.

| Kontroll | Forberedende kontroll (Chromium) | NVDA (taleviser, ordrett) |
| --- | --- | --- |
| Detaljsiden: overskrift og bilde (FR-27) | Bildet har alt-teksten fra oppdraget, for eksempel «Snødekt innkjørsel med en spade». | H: «Testoppdrag: bære kommode overskrift nivå 1». G: «Brun kommode med tre skuffer grafikk». Deretter: «Status:Åpen.Bærehjelp/flytting», «Lørdag 12. des. kl. 10:00». Bestått. |
| Hovedmenyen | Navigasjonen «Hovedmeny» har fire lenker: «Oppdrag», «Mine oppdrag, 1 trenger handling», «Meldinger, 1 ulest» og «Profil». | «Hovedmeny navigasjon landemerke liste med 4 elementer», så «Oppdrag», «Mine oppdrag», «Meldinger» og «Profil», med «gjeldende side» på valgt side. Bestått. |
| Filterlenken «Bærehjelp/flytting» med `<wbr>` | Det tilgjengelige navnet er «Bærehjelp/flytting», uten ekstra tegn. | Tab: «Bærehjelp/flytting lenke». Valgt filter: «Alle besøkt lenke gjeldende Ingen ledige oppdrag i 0571 Oslo akkurat nå.» Bestått. |
| Menyen ved 200 % zoom | Ved 320 px og 200 % tekst står bunnmenyen i to rader, med samme rekkefølge. | Etter «Zoomet inn til 200 prosent» ga Tab «Hovedmeny navigasjon landemerke liste med 4 elementer Oppdrag besøkt samme side lenke gjeldende side», så «Mine oppdrag», «Meldinger» og «Profil». Bestått. |
| Kort med bilde i oversikten (#55) | Kortbildet har tom alt-tekst og er utelatt fra tilgjengelighetstreet. Kortet leses som kategori, overskrift med lenke, tidspunkt, sted og godtgjørelse. | Ikke testet. Oversikten viser bare andres oppdrag, og i produksjon fantes ingen andre i 0571. |

**Observasjoner** NVDA leste «flytting» alene én gang mens musepekeren ble flyttet. Det er trolig NVDAs museforfølging, som i hovedrunden. Med Tab og i lesemodus ble hele navnet lest. Før Edge ble startet på nytt etter at NVDA var installert, sa NVDA bare «Chrome Legacy Window» og leste ikke sideinnholdet. Det skyldtes at Edge var startet før NVDA, ikke appen.

**Funn** Ingen feil i appen. **Retting** Ikke nødvendig.

**Begrensning** Kortet i oversikten ble bare kontrollert i Chromium. Det ble ikke bekreftet visuelt at bunnmenyen sto i to rader da menyen ble lest ved 200 % zoom. Edge-versjonen ble ikke notert. Kontoen og testoppdraget i produksjon slettes i sluttkontrollen (#37).

**Konklusjon** Tilleggsrunden for T3 er bestått, med begrensningene over.
