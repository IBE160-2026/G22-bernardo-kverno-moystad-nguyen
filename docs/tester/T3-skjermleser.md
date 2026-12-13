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

## Tilleggsrunde UJ-1 med NVDA (13. desember 2026)

**Krav** NFR-7, NFR-8, NFR-11, UX-DR32 og UX-DR33. Runden erstatter ikke hovedrunden, men gir NVDA-versjon og ordrett opplesning for de delene av UJ-1 som hovedrunden mangler.

**Utført av** Jenny, 13. desember 2026 i to omganger (ca. kl. 00.40 og 01.10), med NVDA 2026.3.2 (2026.3.2.58707) i Microsoft Edge 159.0.4402.55 på en Windows-laptop. Produksjon (nabolagshelten.vercel.app) med testkontoen i 0571. Bare tastatur. Opplesningen ble logget i NVDAs taleviser og er gjengitt ordrett under, med NVDAs egen tegnsetting. Linjer fra andre programmer og vinduer er utelatt.

| Kontroll | NVDA (taleviser, ordrett) | Vurdering |
| --- | --- | --- |
| «Nytt oppdrag» åpnes fra oversikten | «Laster inn side», «Innlastingen er fullført», «Nytt oppdrag – Nabolagshelten dokument», «hoved landemerke», «skjema landemerke», så «Hva trenger du hjelp til? rediger påkrevd multilinje Skriv med egne ord. Ikke skriv adresse eller telefonnummer – det avtaler dere når hjelperen er valgt. 0 av 1000 tegn tom». | Bestått. Feltet har navn, påkrevd-status, hjelpetekst og tegnteller. |
| Feltene i skjemaet | «Tittel rediger påkrevd tom», «Kategori gruppe», «Snømåking radioknapp ikke avkrysset påkrevd ugyldig oppføring 1 av 6», «Postnummer rediger påkrevd Oslo valgte 0571», «Dato rediger påkrevd dd.mm.åååå, for eksempel 14.11.2026 tom», «Klokkeslett rediger påkrevd tt:mm, for eksempel 07:00 tom», «Beløp radioknapp ikke avkrysset påkrevd ugyldig oppføring 1 av 2», «Publiser knapp». | Bestått. |
| Feiloppsummering etter tomt skjema | «Feil: Nytt oppdrag – Nabolagshelten dokument», «hoved landemerke Skjemaet har 6 feil overskrift nivå 2 liste • Skriv hva du trenger hjelp til. samme side lenke • Skriv en tittel. samme side lenke • Velg en kategori. samme side lenke • Skriv datoen. samme side lenke • Skriv klokkeslettet. samme side lenke • Velg beløp eller uten betaling.» | Bestått. Sidetittelen starter med «Feil:», og oppsummeringen leses som overskrift med seks lenker. |
| Enter på første lenke i oppsummeringen | «Hva trenger du hjelp til? rediger påkrevd ugyldig oppføring multilinje Skriv med egne ord. Ikke skriv adresse eller telefonnummer – det avtaler dere når hjelperen er valgt. 0 av 1000 tegn Skriv hva du trenger hjelp til. tom» | Bestått. Fokus flyttes til feltet, som leses som ugyldig med feilmeldingen. |
| Ny innsending med bare beskrivelse | «Skjemaet har 5 feil overskrift nivå 2 liste • Skriv en tittel. samme side lenke • …», og Enter på første lenke ga «Tittel rediger påkrevd ugyldig oppføring Skriv en tittel.» | Bestått. Oppsummeringen er oppdatert, og fokus går til første felt med feil. |
| Steg 1 av 2 (smalt vindu) | «Nytt oppdrag, steg 1 av 2 – Nabolagshelten dokument». Etter beskrivelse og tittel: «Kategori gruppe», «Snømåking radioknapp ikke avkrysset påkrevd ugyldig oppføring 1 av 6», «Neste knapp». | Bestått. Sidetittelen sier hvilket steg brukeren er på. |
| Beskrivelsesfeltet mens man skriver | Etter hvert tegn: «Skriv med egne ord. Ikke skriv adresse eller telefonnummer – det avtaler dere når hjelperen er valgt. 1 av 1000 tegn», «2 av 1000 tegn» og så videre. | Bestått, men se observasjonen. |
| Utfylt skjema før publisering | «Annet radioknapp avkrysset påkrevd 6 av 6», «Dato rediger påkrevd dd.mm.åååå, for eksempel 14.11.2026 valgte 14.12.2026», «Klokkeslett rediger påkrevd tt:mm, for eksempel 07:00 valgte 12:00», «Uten betaling radioknapp avkrysset påkrevd 2 av 2». Forhåndsvisningen: «region Slik vises oppdraget for andre. Annet NVDA-test: vanne planter liste 14.12.2026 kl. 12:00 0571 Oslo». | Bestått. |
| Kvittering etter publisering | «Publiser knapp», «Laster inn side», «Innlastingen er fullført», «NVDA-test: vanne planter – Nabolagshelten dokument», «hoved landemerke Oppdraget er lagt ut.» | Bestått. Kvitteringen leses rett etter innlasting. |
| «Mine oppdrag» og oppdraget | «hoved landemerke overskrift nivå 1 Mine oppdrag», «Mine oppdrag navigasjon landemerke … gjeldende side Oppdrag jeg har lagt ut (2)», «Pågår region liste med 1 element NVDA-test: vanne planter besøkt lenke Status: Åpen . I morgen kl. 12:00 Ingen har meldt interesse ennå». I detaljene: «overskrift nivå 1 NVDA-test: vanne planter», «Status:Åpen.Annet liste med 3 elementer» og «Ingen har meldt interesse ennå. Oppdraget vises for alle som ser på 0571 Oslo.» | Bestått. |

**Observasjon** Tegntelleren i beskrivelsesfeltet leses etter hvert tegn, sammen med hjelpeteksten. Det er fordi telleren er knyttet til feltet med `aria-describedby`, og den gir mye tale når man skriver. Det hindrer ikke bruken. Telleren kan leses sjeldnere, men det er ikke endret før innleveringen.

**Funn** Ingen feil i appen.

**Begrensning** Runden dekker UJ-1 steg 1–3 (legge ut oppdraget). Interesserte, valg av hjelper, utført og stjerner fra hovedrunden er ikke lest på nytt med NVDA. Testoppdraget «NVDA-test: vanne planter» ligger i produksjon og slettes sammen med testkontoen (#37).

**Konklusjon** Tilleggsrunden er bestått.
