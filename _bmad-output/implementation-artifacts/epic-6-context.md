# Epic 6 Context: Klar for sensur

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Dokumenter at en oppdragsgiver og en hjelper kan gjennomføre kjerneflyten med ulike enheter og hjelpemidler, og at sensor får appen i gang og finner grunnlaget for vurderingen. Appen er laget for blant andre Kari, som bruker mobil og nettbrett og trenger en oversiktlig flyt.

## Stories

- Story 6.1: Manuelle tester av universell utforming (T2–T5)
- Story 6.2: Brukertest med personer utenfor gruppen (T6)
- Story 6.3: README og repo klare for sensor

## Requirements & Constraints

- NFR-6 og NFR-7 krever en komplett kjerneflyt uten vannrett rulling ved 360, 768 og 1280 px, omflyt ved 320 CSS px og brukbarhet ved forstørrelse. WCAG 2.1 AA gjelder. Prosjektet krever minst 18 px brødtekst, trykkflater på minst 48 px og tekstkontrast på minst 4,5:1. Kontroller også ikke-tekstlig kontrast i kontroller, tilstander og fokusmarkering.
- NFR-7 og NFR-11 krever tastaturbetjening med synlig fokus, forståelige etiketter og feilmeldinger, skjermleserkunngjøringer for status, og fast, gjenkjennelig navigasjon. Sider og meldinger bruker norsk bokmål. NFR-8 krever ord fra prosjektets ordliste i overskrifter og knapper og tydelig kvittering etter handling.
- FR-27 og UX-DR33 inkluderer den valgfrie bildeopplastingen i kontrollene. Bildet i oppdragsdetaljene har beskrivende alternativ tekst, mens miniatyren på et kort er dekorativ.
- Dokumenter hver manuell test i en egen protokoll under `docs/tester/` med miljø, kontrollpunkter, funn og rettinger. Alvorlige tilgjengelighetsfunn skal rettes eller begrunnes som kjente begrensninger i README. SM-5 bruker T1 med axe og kontroll av omflyt som automatisert grunnlag.
- SM-4 måler om to personer utenfor gruppen kan publisere et oppdrag på under to minutter på mobil eller nettbrett. Minst én er over 60 år eller lite vant med apper. Mål fra «Legg ut oppdrag» til publisering.
- NFR-1, NFR-2 og SM-3 krever at en utenfor gruppen kan starte appen med eksempeldata fra README på en ren maskin eller i en container på 15 minutter, uten eksterne kontoer eller gruppens nøkler. Dokumenter miljø, tid og hindringer. NFR-3 krever kontroll av hele Git-historikken med gitleaks. NFR-9 krever dokumentert kontroll av hvilke opplysninger skjemaet lagrer.
- Spor hvilke produktregler som dekkes av beståtte automatiske tester (SM-1, SM-2), og før kutt og avvik i PRD og endringsloggen. README samler oppsett, eksempeldata, testkommandoer, prosjektdokumentasjon, testprotokoller og driftsinformasjon.

## Technical Decisions

- Behold serverrendret HTML og progressiv forbedring. Bruk felles rendring, navigasjon og makroer for fokus, feltfeil, kvitteringer og dialoger ved eventuelle rettelser.
- Bruk lokal oppstart og seed med oppdiktede testdata. KI kjører i mock-modus uten API-nøkkel dersom funksjonen er med. Utviklings- og produksjonsoppsett skal holde hemmeligheter utenfor repoet.
- Følg prosjektets PR-regel med grønn CI før kodeendringer går inn på `main`.

## UX & Interaction Patterns

- UJ-1 følger oppdragsgiveren fra publisering via valg av hjelper til utført oppdrag og tilbakemelding. UJ-2 følger hjelperen fra oversikt og filtrering til interesse og oppfølging. Gå også gjennom støtteflyter for registrering, innlogging og profil.
- «Oppdrag», «Mine oppdrag» og «Profil» ligger i bunnmenyen på mobil og i topplinjen fra 768 px. Skjermleseren leser antallet som trenger handling sammen med «Mine oppdrag». Menyen skal gi plass til innhold og fokus også på liggende mobil.
- Bruk hoppelenke, synlige etiketter, fast dato- og klokkeslettformat og de dokumenterte felttypene og `autocomplete`-verdiene. Feiloppsummeringen får fokus med lenker til feltene. Dialoger holder fokus inne og flytter det tilbake ved lukking, eller til kvitteringen når utløseren forsvinner.
- Status og kontrolltilstander uttrykkes med ord eller andre tydelige visuelle signaler. Preserver lesbarhet og betjening ved økt tekstavstand, tekststørrelse og zoom, samt i tvungne farger.

## Cross-Story Dependencies

- Kontrollene bruker kjerneflyten fra epic 1–4, inkludert T1 fra story 1.5 og bildeopplastingen fra story 2.7. Epic 5 er valgfri og blokkerer ikke epic 6.
- Story 6.1 og 6.2 kan gjennomføres uavhengig av hverandre. Story 6.3 gjør oppsett, testprotokoller og prosjektets sporbarhet tilgjengelig for sensor.
