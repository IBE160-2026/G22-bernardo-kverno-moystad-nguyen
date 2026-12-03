# Story 5.1 – Få forslag i mock-modus

## 2026-12-03 kl. 14:28 — Heidi

### Oppgave

Bruk BMAD Build for story 5.1 i et eget worktree mens Claude Code jobber med 4.5. Implementer etter godkjenning av spesifikasjonen.

### Plan

- Opprett en branch fra main i g22-5-1 og bruk planleggingsdokumentene til å utforme [storyspesifikasjonen](../../_bmad-output/implementation-artifacts/spec-5-1-fa-forslag-i-mock-modus.md).
- Implementer og test mock-forslag, validering, kvote og skjemaflyten. Gjennomgå diffen og kjør testene på nytt etter rettelser.

### Resultat

- Commit 5e36323 på story/5-1-fa-forslag-i-mock-modus leverer lokal mock for tittel, kategori og beskrivelse (FR-23–FR-26). Brukeren styrer valg per felt og publiserer selv. Kvoten holder ved samtidige PostgreSQL-kall.
- BMAD-gjennomgangen dekket blant annet ventestatus, returadresse ved utløpt sesjon, kvotens eierskap og personverninformasjonen. T-4 fra Epic 1-retroen er lukket.
- SQLite: 1 896 bestått og ett PostgreSQL-spesifikt hopp. PostgreSQL 17: 1 895 bestått og to SQLite-spesifikke hopp. Chromium/axe: 346 bestått. Alembic har ett hode (0009). Den midlertidige PostgreSQL-containeren er stoppet.
- Spesifikasjonen er done og sprintstatus er review. Branchen er pushet til origin. [PR #25](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/25) er opprettet mot main. Flettet inn origin/main for å løse konflikter i sprintstatus og T1. Beholdt testene for begge stories. 18 målrettede Chromium/axe-tester besto etter flettingen.

### Åpne punkter

Ingen nye.
