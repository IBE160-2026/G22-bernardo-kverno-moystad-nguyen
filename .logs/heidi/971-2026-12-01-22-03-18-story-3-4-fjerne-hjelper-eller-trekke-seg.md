# Story 3.4: Fjerne hjelper eller trekke seg

## 2026-12-01 kl. 22:03 — Heidi

### Oppgave
Fjerde story i den autonome kjøringen av Epic 3. Oppdragsgiveren kan fjerne valgt hjelper, og hjelperen kan trekke seg. Oppdraget blir da åpent igjen. Appen husker hvem som har vært valgt, slik at en fjernet hjelper ikke kan melde interesse på nytt, og «Mine oppdrag» viser «Du er ikke lenger valgt» og «Du trakk deg» (FR-17, FR-12, FR-18).

### Plan
- Spec: [spec-3-4-fjerne-hjelper-eller-trekke-seg.md](../../_bmad-output/implementation-artifacts/spec-3-4-fjerne-hjelper-eller-trekke-seg.md). Ingen åpne spørsmål. Valgene står under Beslutninger: dialogtekstene er delt i spørsmål og forklaring, prioriteten er valgt > interesse > tidligere rad, og seed har to forløp gjennom servicene.
- Implementering i en subagent, så review i tre lag og retting med samme subagent.
- Branch `story/3-4-fjerne-hjelper-eller-trekke-seg`, PR #19 (med loggen for 3.3), grønn CI, merge og deploy.

### Resultat
- **Tabellen:** `tidligere_hjelper` i migrering 0006, med CHECK på `arsak` og indekser på `oppdrag_id` og `bruker_id`.
- **Overgangen:** `hjelperen_gar` gjør `hjelper_valgt → apen` med betinget `UPDATE` først. Den nullstiller `valgt_hjelper_id`, skriver raden og sletter bare den valgte hjelperens interesse. `fjern_hjelper` og `trekk_seg` kaller den.
- **Sidene:** «Fjern hjelper» og «Trekk meg fra oppdraget» har dialoger og bekreftelsessider. Kvitteringene er «{navn} er fjernet. Oppdraget er åpent igjen.» og «Du har trukket deg fra oppdraget.». En fjernet hjelper ser «Du er ikke lenger valgt til dette oppdraget» og avvises i `meld_interesse`.
- **Hjelper-fanen:** situasjonene følger den nyeste raden.
- **Seed:** Sofie er fjernet fra «Henge opp gardiner», og Jonas har trukket seg fra «Måke trappa før helgen».
- **Commits:** 8fe69e5, 298b84d, 9ddeec6, 053b096, 89a80dc og 5e15860. Merget som 7d4f1b7 (PR #19).
- **Tester:** 1616 vanlige og 279 E2E-tester bestått lokalt. CI er grønn, også Postgres, som ble kjørt for første gang for denne storyen der.
- **Deploy:** run 46743600088 er grønn.
- **Review:** 15 funn. 4 er rettet, 2 er utsatt og 9 er avvist.
- `3-4` er satt til `done` i sprint-status.

### Åpne punkter
- Tastatursjekk av «Fjern hjelper», «Trekk meg fra oppdraget», dialogene og bekreftelsessidene, cirka fem minutter. Utsatt til 6.1.
- Story 4.5: filtrer `arsak='slettet'` bort i hjelper-fanen før FR-4 begynner å skrive den (`deferred-work.md`).
- Ingen migrering har test av `downgrade()`. Bør tas samlet, for eksempel i 6.3 (`deferred-work.md`).
