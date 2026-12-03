# Epic 6 Context: Klar for sensur

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Epicen gjør appen og repoet klare for sensor. De manuelle testene av universell utforming (T2–T5) og brukertesten (T6) er gjennomført og dokumentert. En person utenfor gruppen får appen i gang fra README på en ren maskin. Planleggingsdokumentene stemmer med det som faktisk er levert. Epicen legger ikke til nye funksjonelle krav. Den beviser at v1 når suksessmålene: kravene er dekket og testet, hver regel har en automatisk test, appen kan kjøres uten hjelp, og målgruppen klarer å legge ut et oppdrag. Story 6.3 ligger fast og skal være ferdig 12. desember, to dager før fristen 15. desember 2026.

## Stories

- Story 6.1: Manuelle tester av universell utforming (T2–T5)
- Story 6.2: Brukertest med personer utenfor gruppen (T6)
- Story 6.3: README og repo klare for sensor

## Requirements & Constraints

- **Ren maskin (SM-3, NFR-1):** En person utenfor gruppen følger README fra start, uten hjelp, på en ren maskin eller i en container. Hen skal ha appen i gang med eksempeldata innen 15 minutter. Operativsystem, tidsbruk og problemer dokumenteres i `docs/tester/`, og problemene rettes i README. Mock er standard for KI, så ingen nøkler trengs.
- **Innhold i README (NFR-1, NFR-2, AR-10):** README skal ha
  - kort beskrivelse og skjermbilde
  - forutsetninger med versjoner
  - eksakte kommandoer for oppstart, eksempeldata og tester
  - testbrukere med hva de brukes til, merket «bare for lokal testing»
  - hvilke eksempeloppdrag som har bilde
  - at mock er standard for KI
  - mappestrukturen
  - lenker til brief, PRD, UX, arkitektur, epics, testprotokoller og `.logs/`
  - kildelinja «Postnummerdata fra Posten Bring, lisensiert under NLOD 2.0.»
  - kontoeiere og reserve for Vercel, Supabase og OpenRouter
  - lenke til produksjonsversjonen
  - en statustabell over hva som er ferdig og hva som er kuttet, med begrunnelse.

  Meldinger er bygget, så README skal også nevne hvilke testbrukere som har samtaler og uleste meldinger.
- **Hemmeligheter (NFR-3):** Kjør gitleaks på hele git-historikken. Resultatet skal være uten funn og dokumentert.
- **Personvern (NFR-9):** Gå gjennom databaseskjemaet og dokumenter gjennomgangen. Det skal bare lagre:
  - navn, e-post, passord-hash, telefon, postnummer og fødselsdato
  - innhold brukeren selv legger inn, også meldinger og bilder
  - lest-status for meldinger
  - data appen trenger for å virke.

  Adresse lagres aldri, og eksempeldataene er oppdiktet.
- **Sporbarhet (SM-1, SM-2):**
  - Alle kutt og avvik er ført i PRD-ens liste over avvik og i endringsloggen.
  - `epics.md` stemmer med det som er bygget.
  - Hver regel R1–R13 har minst én automatisk test som passerer. R12 er unntatt bare hvis KI er kuttet.
  - `uv run pytest` passerer på `main`.
  - Produksjonsversjonen og Supabase sjekkes rett før innlevering.
- **Ryddig rot:** Repoet skal ikke ha løse filer, sikkerhetskopier, `.env`, `.venv`, `node_modules` eller byggmapper.
- **Universell utforming (NFR-6, NFR-7, NFR-8, NFR-11):** Kravet er WCAG 2.1 AA, 18 px brødtekst, trykkflater på 48 px og ingen vannrett rulling fra 320 px. Status skal vises med ord, og knapper og overskrifter skal bruke ordene i ordlisten. Alvorlige funn skal rettes eller føres i README som kjent begrensning med begrunnelse. Alvorlig betyr at en flyt ikke kan gjennomføres, eller at WCAG 2.1 AA brytes.
- **Brukertest (SM-4):** Minst to testpersoner utenfor gruppen, og minst én er over 60 år eller lite vant med apper. Hver legger ut et oppdrag (UJ-1 steg 1–3) på mobil eller nettbrett. Tiden måles fra personen trykker «Legg ut oppdrag» til oppdraget er publisert, og målet er under to minutter. Enkle funn (ord, tekster, rekkefølge) rettes. Andre funn føres som forslag til neste versjon.

## Technical Decisions

- Protokollene for T2–T6 ligger i `docs/tester/`, én fil per test. Hver fil har dato, nettleser, operativsystem, kontrollpunkter, funn og retting. T6 ligger i `docs/tester/T6-brukertest.md`. T1 er den automatiske axe-testen. Den skal fortsatt være grønn etter rettinger.
- Rettinger følger arkitekturen:
  - Serverrendret HTML med progressiv forbedring.
  - Felles `core.render` og makroene for feltfeil, kvittering og dialoger.
  - Autoescape alltid på.
  - Én Alembic-migrering hvis skjemaet endres.
- All kode går via PR med grønn CI før merge. Logger og `sprint-status.yaml` kan pushes direkte til `main`. Commits og tester oppgir krav-ID-ene (NFR-x, SM-x, UX-DR-x).
- Konfig: Appen leser `APP_ENV`, `DATABASE_URL`, `SECRET_KEY`, `OPENROUTER_API_KEY` og `OPENROUTER_MODEL`. Disse står i `.env.example` uten verdier. `MIGRATION_DATABASE_URL` og `VERCEL_*` ligger bare i GitHub Secrets. Produksjon har ingen seed, demokontoer eller testbrytere.

## UX & Interaction Patterns

- **T2 tastatur:** Gå gjennom UJ-1, UJ-2 og støtteflytene (registrering, innlogging, rediger profil, slett konto) uten mus. Kontroller
  - «Hopp til innholdet» og synlig fokus
  - feltene for dato og klokkeslett
  - kategorifilter og kategoriknapper
  - stjernene
  - alle dialogene, og at fokus går tilbake etter dialog
  - felttyper og `autocomplete` mot tabellen i EXPERIENCE.md.

  Mål tekststørrelse og trykkflater i DevTools.
- **T3 skjermleser (NVDA eller VoiceOver):** Gå gjennom UJ-1 og UJ-2 steg 3–6, også antallet etter filtervalg. Ta med ett skjema med feil, der feiloppsummeringen leses og lenkene fører til feltene, og en kvittering etter sidelasting.
- **T4 bredder og zoom:** Ta skjermbilder ved 360, 768 og 1280 px. Sjekk også 320 px, 200 % zoom, tekstavstand etter WCAG 1.4.12 og 200 % tekststørrelse i operativsystemet. Sjekk liggende telefon med bunnmenyen og et felt med fokus.
- **T5 kontrast:** Ta stikkprøver av kontrasttabellen i DESIGN.md, også kanter, fokusring og tilstander (1.4.11). Gå gjennom appen én gang i gråtoner eller med `forced-colors: active`.
- **Bilde (FR-27, UX-DR33):** Ta med i T2–T5 filfeltet «Bilde (valgfritt)» med «Hva viser bildet?» og bildet med alt-tekst i detaljene. Miniatyren på kortet er dekorativ (`alt=""`).
- **Menyen** har fire valg: Oppdrag · Mine oppdrag · Meldinger · Profil. Antallet står ved «Mine oppdrag» og «Meldinger», og skjermleseren leser «Mine oppdrag, 2 trenger handling» og «Meldinger, 2 uleste».
- **Nettbrett:** Nytt oppdrag vises på én skjerm fra 768 px. Hvis en testperson brukte nettbrett, noter om hen ville foretrukket to steg. Det er et åpent punkt i UX-spesifikasjonen.

## Cross-Story Dependencies

- Status: 6.1 og 6.2 er ferdige. 6.3 gjenstår.
- Epic 5 (KI, også OpenRouter) og Epic 7 (Meldinger) er bygget, så vilkårene i 6.3 gjelder fullt ut:
  - R12 må ha en test som passerer.
  - README nevner KI-mock og meldinger.
  - Gjennomgangen etter NFR-9 tar med samtaler, meldinger og lest-status.
- Meldingssidene fikk sine runder med T2 og T3 i story 7.1 og 7.2, så 6.1 åpnes ikke igjen.
- 6.3 bygger på protokollene fra 6.1 og 6.2 og lenker til dem. README-testen på ren maskin trenger en testperson utenfor gruppen. Den ble avtalt til rundt 8.–10. desember.
- Den kritiske veien er lagt opp slik at én person kan fullføre den. Bare testpersonene utenfor gruppen er en ekstern avhengighet.
