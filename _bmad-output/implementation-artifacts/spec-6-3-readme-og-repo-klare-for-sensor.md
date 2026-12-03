---
title: 'Story 6.3 – README og repo klare for sensor'
type: 'chore'
created: '2026-12-03'
status: 'in-progress'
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

</frozen-after-approval>

## Code Map

- `README.md`, `.env.example`, `pyproject.toml` og `app/seed.py` beskriver installasjon, lokal konfigurasjon, oppstart, eksempeldata og testbrukere.
- `docs/tester/` inneholder T1–T6-grunnlaget. Legg leveransekontrollene der og lenk fra README.
- `_bmad-output/planning-artifacts/epics.md` har akseptansekriteriene for 6.3. PRD §9.2 og endringsloggen dokumenterer endelig omfang.
- `.github/workflows/ci.yml` kjører gitleaks over historikken og automatiske tester. `scripts/roykttest.py` sjekker produksjonsendepunktene og databasesvar via innlogging.
- `migrations/versions/` og modellene under `app/` er grunnlaget for NFR-9. `tests/core/test_migrering.py` er inngangspunkt for dokumentert utsatt downgrade-dekning.

## Tasks & Acceptance

**Execution:**
- [ ] `README.md` — kontroller beskrivelse, skjermbilde, versjoner, eksakte kommandoer, testbrukere, bildeoppdrag, KI-modus, driftskontoer, produksjonslenke, datakilde, mappestruktur og dokumentlenker. Oppdater status med faktisk omfang og begrunnelser.
- [ ] `docs/tester/` — prøv oppsettet i et isolert miljø, rett README ved behov og dokumenter resultatet fra den uavhengige README-testen.
- [ ] `docs/tester/` — dokumenter gitleaks over hele historikken, NFR-9 mot modellen og migreringene, og kontroller at repoet bare inneholder tiltenkte filer.
- [x] `docs/tester/`, `tests/core/test_migrering.py` — spor R1–R13 til beståtte tester og følg opp utsatt downgrade-dekning. R12 kan utelates hvis KI kuttes.
- [x] `README.md`, `epics.md` og PRD — avstem faktisk leveranse, inkludert OpenRouter og Meldinger. Oppgi brukere med samtaler og uleste meldinger der funksjonene leveres. Før eventuelle kutt i PRD §9.2 og endringsloggen.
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
- Uavhengig README-test og kontroll av innleveringsversjonen gjenstår.

## Spec Change Log

## Review Triage Log

## Verification

- Følg README fra ren checkout og kjør `uv run pytest` på endelig main. Dokumenter sammenhengen mellom testnavn og R1–R13.
- Bruk samme gitleaks-konfigurasjon som CI. Dokumenter resultat, omfang og revisjon.
- Kjør dokumentert produksjonskontroll nær innlevering. Bekreft testpersonens resultater separat.
