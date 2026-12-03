# Story 7.2 – uleste meldinger og tall i menyen

## 2026-12-03 kl. 23:24 — Heidi

### Oppgave
Bygge story 7.2 med `bmad-build`. Menyen skal vise hvor mange uleste meldinger brukeren har, siden appen ikke har varsler. «Meldinger» skal vise hvilke samtaler som har nye meldinger, og nye meldinger skal få «Ny» i samtalen.

### Plan
- `bmad-build` med underagenter: epic-konteksten fra 7.1 gjenbrukt, [spec-7-2](../../_bmad-output/implementation-artifacts/spec-7-2-uleste-meldinger-og-tall-i-menyen.md), implementering, tre parallelle reviewere og patcher. Etterpå PR, merge og deploy.
- Kjørt med anbefalte valg som i 7.1. Heidi bekreftet merge ved grønn CI for denne storyen. Hun har ikke sagt at hele Epic 7 er delegert, så minnet er ikke utvidet.
- Valg i specen: ingen ny migrering, fordi lest-kolonnene kom i 0010. Meldinger fra før 7.2 regnes som uleste til samtalen åpnes, og det kjøres ingen datamigrering. Seed gir Kari 2 og Ola 1 uleste.

### Resultat
- PR #33 er merget (`2cc082a`). Den har commitene `ae754d1` (spec og sprintstatus) og `03f2130` (koden). Sprintstatus ble satt til done i `820c4bc`. Deployen er grønn, med migrering, Vercel og røyktest mot produksjon.
- Nytt i koden:
  - `Menytall(mine_oppdrag, meldinger)` i `core/domene.py`, og menykroken `service.menytall`.
  - `meldinger.antall_uleste` (én spørring) og `meldinger.marker_lest`, som bare kalles fra GET av samtalen og aldri flytter verdien nedover.
  - `render.hent_menytall` og `meny_uleste` i malene.
  - Tallet og «, N uleste» / «, 1 ulest» ved «Meldinger».
  - Linja «Du har N uleste meldinger.», «N nye meldinger» med skjult «Ulest: », og uleste først i lista.
  - «Ny» i samtalen, og `handlingsmerke(..., skjult_foran=…)`.
- Endret etter reviewen: Heidi valgte at «Send» ikke skal markere som lest. En melding fra motparten som kom mens siden var åpen, ble ellers regnet som lest uten «Ny». Beslutningen står i den låste delen av specen og i Spec Change Log. Det ble 5 småpatcher (bøyningen «1 ulest», `hent_menytall`, testnavn, importer og docstringer). 11 funn er avvist med begrunnelse i triageloggen.
- Verifisert: `uv run pytest -q` ga 2051 passed og 1 skipped, og T1 (`-m e2e`) ga 393 passed. CI var grønn med Postgres, SQLite, T1 og gitleaks.
- Lukket i issues.md: «7.2 merget innen tirs 8.12».

### Åpne punkter
- Det åpne punktet om T2 og T3 for Epic 7 gjelder fortsatt (står fra før i issues.md). T3-runden skal også dekke tallet ved «Meldinger» og «Ny» i samtalen (AC i 7.2).

Merk: i produksjon regnes alle meldinger fra 7.1 som uleste til samtalen åpnes. Det er en bevisst beslutning i specen og ikke et åpent punkt.

## 2026-12-03 kl. 23:31 — Heidi

### Oppgave
Heidi spurte om Epic 7 var ferdig. Hun har kjørt tilleggsrundene for T2 og T3 for Meldinger og samtale, og alt fungerte, så epicen kan settes til done.

### Plan
- Føre tilleggsrundene i protokollene, lukke punktet i deferred-work.md og issues.md, sette epic-7 til done og oppdatere statuslinja i README.

### Resultat
- [T2](../../docs/tester/T2-tastatur.md) og [T3](../../docs/tester/T3-skjermleser.md) har fått seksjonen «Tilleggsrunde Epic 7» med kontrollpunktene fra EXPERIENCE.md og Heidis resultat. Miljø og versjoner ble ikke notert, og det står i protokollene.
- `deferred-work.md`: punktet om T2/T3 for Epic 7 har fått resolution. `sprint-status.yaml`: `epic-7: done`. README: Epic 7 er ferdig i statustabellen. Commit `3989e8c`.
- Lukket i issues.md: tilleggsrunder med T2 og T3 for Epic 7.

### Åpne punkter
- Ingen nye. Neste i planen er 6.3 (README og repo for sensor), som skal starte senest torsdag 10.12.
