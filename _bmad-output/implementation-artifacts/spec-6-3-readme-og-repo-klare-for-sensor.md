---
title: 'Story 6.3 – README og repo klare for sensor'
type: 'chore'
created: '2026-12-03'
status: 'in-review'
baseline_commit: 'c639b82fd82955283ac6b529b98554c1b18c020e'
route: 'dispatch'
review_loop_iteration: 0
context: ['docs/sensorveiledning-del1.md']
---

<frozen-after-approval reason="human-owned intent">

## Intent

**Problem:** Sensor skal kunne starte appen med eksempeldata og finne grunnlaget for vurdering innen 15–20 minutter.

**Approach:** Gjør README til inngangspunkt og samle sporbar verifikasjon av den endelige leveransen. Følg NFR-1–3, NFR-9, SM-1–3 og AR-10.

## Boundaries & Constraints

**Always:** Dokumenter de faktiske avvikene og hvilke revisjoner og miljøer som er kontrollert. Lokal oppstart bruker SQLite og KI i mock-modus, uten eksterne kontoer. En testperson utenfor gruppen følger README uten hjelp på ren maskin eller i container.

**Never:** Bruk ekte personopplysninger eller hemmeligheter i eksempler og protokoller. Produksjonskontroll skal ikke endre produksjonskonfigurasjon eller produksjonsdata.

**Beslutninger (Heidi, 4.12.2026):** Det finnes ingen reserve for driftskontoene (AR-10). Avviket føres i PRD §9.2 og i README § Kontoer for drift, med begrunnelsen (Heidi jobber i praksis alene) og tiltakene: keepalive, Instant Rollback, at Heidi sjekker før demo og at oppsettet er dokumentert i README. OpenRouter er på i produksjon med den faste gratismodellen, og README skal si det. Mock er standard lokalt og i testene. Den uavhengige README-testen kjøres mot `main` etter at denne PR-en er merget. Protokollen og rettingene i README kommer i en egen PR.

</frozen-after-approval>

## Code Map

- `README.md`, `.env.example`, `pyproject.toml` og `app/seed.py` beskriver installasjon, lokal konfigurasjon, oppstart, eksempeldata og testbrukere.
- `docs/tester/` inneholder T1–T6-grunnlaget. Legg leveransekontrollene der og lenk fra README.
- `_bmad-output/planning-artifacts/epics.md` har akseptansekriteriene for 6.3. PRD §9.2 og endringsloggen dokumenterer endelig omfang.
- `.github/workflows/ci.yml` kjører gitleaks over historikken og automatiske tester. `scripts/roykttest.py` sjekker produksjonsendepunktene og databasesvar via innlogging.
- Resterende hull (undersøkt 4.12. mot branchen):
  - **README:** Git står uten versjon (l. 39). KI-modusen i produksjon står ikke oppgitt (l. 68). Dokumentasjon-tabellen mangler `epics.md`, `sprint-status.yaml`, T2–T6, FR-24, sprint-change-proposals, retroer, specer og `deferred-work.md`. Mappestrukturen nevner ikke at Meldinger ligger i `app/oppdrag/meldinger.py`, eller `admin.py slett-konto`, `docs/tester/` og `implementation-artifacts/` (l. 307–325). Reserve står som «ingen ennå» (l. 345–347). En seksjon «Kjente begrensninger» mangler. Den skal ta de åpne punktene i `deferred-work.md` (CSRF-cookie uten Max-Age, duplikater fra seed etter sletting av en testkonto, tekststørrelse i operativsystemet ikke testet) og Vercel-grensen for bilder.
  - **PRD:** §9.2 mangler rader for KI-tjenesten (fast modell `baidu/ernie-5.5-flash-preview:free`, andre ID-er gir mock, Gemma droppet etter HTTP 429, `app/ki/openrouter.py:11`), SM-4-målingen (hele runden, TP1 er 57 år og lite vant med apper, godtatt 4.12.) og ingen reserve (AR-10). FR-24 sier «Forkast» (l. 511), men appen sier «Ikke bruk» (UX-DR19, `forslag_fragment.html:8`). Endringsloggen trenger linja v1.5.1.
  - **epics.md:** l. 268 skal si «over 60 år eller lite vant med apper». Story 6.2 (l. ~1404) trenger en merknad om at tiden gjelder hele runden. Akseptansekriteriet for 5.2 (l. ~1329) skal si fast modell og mock ved andre modell-ID-er.
  - **Leveransekontroll, R1–R13:** Mange rader viser til `*_regler.py`, som kaller service-laget. NFR-5 krever forespørsler direkte til serveren. Bruk HTTP-testene som hoveddekning: R2 `tests/oppdrag/test_interesse.py::test_eget_oppdrag_gir_konflikt`, R3 `test_interesse.py::test_to_ganger_gir_en_rad_og_konflikt`/`test_utgatt_gir_tidspunktet_er_passert`, R4 `test_redigere.py::test_andres_oppdrag_gir_samme_404`/`test_avbryte.py::test_andres_oppdrag_gir_samme_404`, R5 `test_velge.py::test_ikke_eier_gir_404`/`test_dobbeltklikk_eller_to_faner`, R7 `test_utfort.py::test_ikke_part_gir_404`/`test_for_tidlig_gir_konflikt`, R9 `test_interesserte.py::test_andre_ser_ingen_liste`/`tests/profil/test_profil.py::test_ar24_ingen_get_rute_viser_telefon_epost_eller_fodselsdato`, R10 `test_profil.py::test_fr16_telefonnummeret_bare_for_partene`, R11 `tests/identity/test_registrering.py::test_grenseverdier_som_godtas`. Regel-testene kan stå som tillegg. R12 mangler en test av at forslaget ikke endrer oppdrag.
  - **Leveransekontroll, NFR-9:** Tre ting skal noteres. `innloggingsforsok` kan inneholde e-posten til personer som ikke er brukere (slettes etter 15 min). Fritekst og bilder kan inneholde stedsinformasjon. Plattformloggene hos Vercel kan ha IP-adresser som appen ikke styrer.
- `migrations/versions/` og modellene under `app/` er grunnlaget for NFR-9. `tests/core/test_migrering.py` er inngangspunkt for dokumentert utsatt downgrade-dekning.

## Tasks & Acceptance

**Execution:**
- [x] `README.md` — kontroller beskrivelse, skjermbilde, versjoner, eksakte kommandoer, testbrukere, bildeoppdrag, KI-modus, driftskontoer, produksjonslenke, datakilde, mappestruktur og dokumentlenker. Oppdater status med faktisk omfang og begrunnelser.
- [ ] `docs/tester/` — prøv oppsettet i et isolert miljø, rett README ved behov og dokumenter resultatet fra den uavhengige README-testen.
- [x] `docs/tester/` — dokumenter gitleaks over hele historikken, NFR-9 mot modellen og migreringene, og kontroller at repoet bare inneholder tiltenkte filer.
- [x] `docs/tester/`, `tests/core/test_migrering.py` — spor R1–R13 til beståtte tester og følg opp utsatt downgrade-dekning. R12 kan utelates hvis KI kuttes.
- [x] `README.md`, `epics.md` og PRD — avstem faktisk leveranse, inkludert OpenRouter og Meldinger. Oppgi brukere med samtaler og uleste meldinger der funksjonene leveres. Før eventuelle kutt i PRD §9.2 og endringsloggen.
- [x] `tests/oppdrag/test_forslag.py` — ny HTTP-test (R12, FR-23): en POST til forslagsruta lar antall rader i `oppdrag` og alle feltene i et eksisterende oppdrag være uendret.
- [x] `README.md` — tett hullene i README fra Code Map og beslutningene. Legg til en seksjon «Kjente begrensninger» og lenk til `deferred-work.md`.
- [x] PRD og `epics.md` — de nye radene i §9.2, «Ikke bruk» i FR-24, endringslogg v1.5.1, og rettingene i `epics.md` fra Code Map.
- [x] `docs/tester/leveransekontroll.md` — HTTP-tester som hoveddekning for R1–R13, også den nye testen for R12. Legg til merknadene om NFR-9 og OpenRouter i produksjon, og oppdater gitleaks med CI-kjøringen for denne PR-en.
- [ ] `docs/tester/`, `sprint-status.yaml` — registrer testresultat for endelig main og kontroll av produksjon og Supabase rett før innlevering. Oppdater story-status etter verifisering.

**Acceptance Criteria:**
- Gitt ren maskin eller container, når en person utenfor gruppen følger README alene, så kjører appen med eksempeldata innen 15 minutter og protokollen viser miljø, tid og rettede problemer.
- Gitt leveranserevisjonen, når sensor leser README og protokollene, så er prosjektstatus, testbevis, driftsinformasjon og kravsporbarhet synlige og korrekte.
- Gitt hele leveransens Git-historikk og databaseskjema, når de kontrolleres, så er gitleaks uten funn, lagrede data dokumentert mot NFR-9 og repoet ryddig.

## Implementation Notes

- README har skjermbilde, klonekommandoer, oppdatert status og lenker til leveransekontroll og logger.
- Oppsettet er prøvd i en ny Windows-arbeidskopi. Gitleaks-resultat, R1–R13, gjennomgang av skjema 0001–0009 og foreløpig produksjonssjekk er dokumentert i leveransekontrollen.
- Ny test kjører hele migreringskjeden ned til base og tilbake til head. Lokal fullkjøring ga 1941 bestått, én Postgres-test hoppet over og 366 nettlesertester valgt bort. Baseline-CI var grønn i alle jobber.
- Etter innfletting av Epic 7 (PR #32, #33) og story 5.2 (PR #34): README-statusen, PRD v1.5 (§6.1, FR-24 og endringsloggen), epics og leveransekontrollen (NFR-9 med 0010, sporing av OpenRouter og FR-28–FR-29) dekker leveransen uten kutt. README nevner brukerne med samtaler og uleste. Lokal fullkjøring ga 2078 bestått og én Postgres-test hoppet over.
- 4.12.: Hullene fra Code Map er tettet. README har Git-versjon, OpenRouter på i produksjon, utvidet dokumentasjonstabell og mappestruktur, «ingen» reserve med begrunnelse og tiltak, og seksjonen «Kjente begrensninger» med lenke til `deferred-work.md`. PRD v1.5.1 har tre nye rader i §9.2 (KI-tjenesten, SM-4-målingen, ingen reserve), «Ikke bruk» i FR-24 og linja i endringsloggen. `epics.md` er rettet for 6.2-testpersonene, merknaden om hele runden i 6.2 og fast modell med mock i 5.2. Ny HTTP-test `test_forslag_endrer_ikke_oppdrag` dekker R12. Leveransekontrollen har HTTP-tester som hoveddekning for R1–R13 (alle 47 test-ID-ene kjørt og bestått), NFR-9-merknadene, OpenRouter i produksjon, downgrade-testen og gitleaks fra PR #35 (CI-kjøring 47222835119, 420 commits, ingen funn). Det utsatte downgrade-punktet i `deferred-work.md` er lukket. Lokal fullkjøring ga 2079 bestått og én Postgres-test hoppet over.
- Uavhengig README-test (mot `main` etter merge, egen PR), gitleaks og testresultat for endelig `main`, og kontroll av produksjon og Supabase rett før innlevering gjenstår.

## Spec Change Log

## Review Triage Log

Review 4.12.2026 med tre lag: Blind Hunter (BH), Edge Case Hunter (EC) og Verification Gap (VG). Alle fikk diffen mot `main` (224dcf3). Baseline (c639b82) ligger før to innflettinger av `main`, og den koden var allerede gjennomgått. VG fant ingen hull i verifikasjonen.

| # | Funn (lag) | Verdikt | Begrunnelse | Rute |
| --- | --- | --- | --- | --- |
| 1 | Skjermbildet i README (`t4-uj2-1280.png`) mangler «Meldinger» i menyen og har et rødt og blått testbilde (BH) | medium | Bekreftet ved å åpne bildet. Det er det første sensor ser. | patch: nytt skjermbilde fra seed |
| 2 | «nøkkelplassholderen fra .env.example» finnes ikke. Mock utenfor produksjon og ved feil nøkkelformat er ikke nevnt (EC) | low | `.env.example` har tom `OPENROUTER_API_KEY=`, og `konfigurer_utgave` krever produksjon, `MODELL` og gyldig nøkkelformat. | patch: README, PRD §9.2 og epics 5.2 |
| 3 | «verken teksten eller svaret lagres» er for bastant (BH) | low | Leveransekontrollen avgrenser riktig til «i appen». README gjør det ikke. | patch |
| 4 | «Kjente begrensninger» mangler punktet fra T-1 om `workflow_dispatch` og hemmelighetene i deploy-workflowen (BH) | medium | Det åpne punktet i `deferred-work.md` har severity medium og gjelder kriteriet om hemmeligheter. | patch: punktet legges til, og innledningen viser til alle punktene |
| 5 | Statusen sier at NFR-1 er levert, mens README-testen gjenstår (BH) | low | De to utsagnene motsier hverandre. | patch |
| 6 | Linjene i mappestrukturen er ute av kolonne (BH) | low | Det stemte. | patch |
| 7 | «PRD v1.5» står i leveransekontrollen og i `epics.md`, og datoen på merknaden om leveransen er feil (BH, EC) | low | PRD-en er nå på 1.5.1. Raden «Avstemt mot (v1.2)» er historisk riktig og endres ikke. | patch |
| 8 | Forhåndssjekken av oppstart ble gjort før Epic 7 («til 0009») (BH) | low | Det stemte. README-testen på `main` erstatter den. | patch: merknad |
| 9 | Raden for R11 viser bare en HTTP-test som godtar (BH) | low | `test_feil_i_ett_felt` dekker avvisningen over HTTP, men står ikke i tabellen. | patch |
| 10 | Testen av hele migreringskjeden sjekker ikke at postnumrene legges inn igjen (BH) | low | `compare_metadata` sjekker bare skjemaet. Det holder med én påstand. | patch |
| 11 | R12-testen sjekker bare tabellen `oppdrag` (BH) | low | Én påstand per tabell dekker «lagrer aldri noe». | patch |
| 12 | Nedrulling er bare testet på tomme tabeller (EC) | low | De eksisterende testene for 0007, 0008 og 0010 ruller ned med data. Å dekke hele kjeden med data krever mer oppsett. | avvist |
| 13 | Typer og sekvenser som blir igjen i Postgres oppdages ikke (EC) | maybe-false | `upgrade head` i samme test kjører i CI mot Postgres og ville feilet hvis noe kolliderte. Hvis påstanden stemmer, er den low. | avvist |
| 14 | Lokalt testresultat uten revisjon (BH) | low | Sluttkontrollen før innlevering registrerer hash og CI-kjøring. Å endre det nå krever en ny oppdatering ved hver commit. | avvist |

## Verification

- Følg README fra ren checkout og kjør `uv run pytest` på endelig main. Dokumenter sammenhengen mellom testnavn og R1–R13.
- Bruk samme gitleaks-konfigurasjon som CI. Dokumenter resultat, omfang og revisjon.
- Kjør dokumentert produksjonskontroll nær innlevering. Bekreft testpersonens resultater separat.
