# Story 4.3 – Vise profil med dokumentert erfaring

## 2026-12-02 kl. 18:02 — Heidi

### Oppgave

Bygg story 4.3 med `bmad-build`. Flett først inn 4.2, som leverer tilbakemeldingene profilen bygger på.

### Plan

- Bruk [storyspesifikasjonen](../../_bmad-output/implementation-artifacts/spec-4-3-vise-profil-med-dokumentert-erfaring.md) og [forrige sesjonslogg](967-2026-12-02-17-24-43-story-4-2-gi-tilbakemelding.md).
- Utvid den eksisterende profilflyten og erfaringsberegningen. Verifiser personvern, migrering, seed og nettleserflyten.

### Resultat

- Lokal `main` ble hurtigflettet fra `03cc239` til `91742f7`. Story 4.3 ble utviklet på `story/4-3-vise-profil-med-dokumentert-erfaring` og committet som `1871df2`.
- Etter bestilling fra Heidi ble `91742f7` pushet til `origin/main`, og 4.3-grenen ble publisert med storycommiten og loggcommit `396f1d8`.
- Profilen viser fullførte oppdrag per kategori, mottatte vurderinger, snitt, stjerner og valgfri «Om meg» (FR-21). Oppdragsgiverblokken og interessentlisten viser de samme vurderingstallene (FR-9, FR-14). Migrering 0008 legger til det valgfrie profilfeltet. «Rediger profil» er deaktivert fram til 4.4.
- BMAD-gjennomgangen fanget sprik mellom snitt og liste ved samtidig innsending. Profilen beregner nå snittet fra samme rader som vises. Gjennomgangen førte også til justeringer av stjernene og sterkere personverntest.
- SQLite besto 1 833 tester. PostgreSQL 17 besto 1 831 med to SQLite-spesifikke tester hoppet over. Chromium besto 326 tester, inkludert axe, 320 px, stjernefyll og innsending til profil. Den samlede seed-testen dekker NFR-2. Spesifikasjonen står som `done`, og sprintstatus står som `review`.

### Åpne punkter

Ingen.

## 2026-12-02 kl. 18:10 — Heidi

### Oppgave

Opprett PR for 4.3 mot `main`. Flett og sett sprintstatus til `done` etter grønn CI og godkjent PR.

### Plan

- Opprett PR og sjekk status for CI og godkjenning før fletting.

### Resultat

- [PR #22](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/22) er opprettet mot `main`. Storyen står i `review` mens PR-en er åpen.

### Åpne punkter

Ingen nye produktpunkter.
