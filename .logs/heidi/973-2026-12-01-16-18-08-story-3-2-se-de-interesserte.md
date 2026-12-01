# Story 3.2: Se de interesserte

## 2026-12-01 kl. 16:18 — Heidi

### Oppgave
Andre story i den autonome kjøringen av Epic 3. Oppdragsgiveren ser hvem som har meldt interesse, med erfaring, melding og «Se profil». «Mine oppdrag» viser antallet interesserte, og den interesserte ser når oppdraget er endret etter at interessen ble meldt (FR-14, FR-6, FR-18).

### Plan
- Spec: [spec-3-2-se-de-interesserte.md](../../_bmad-output/implementation-artifacts/spec-3-2-se-de-interesserte.md). Ingen åpne spørsmål. Valgene står under Beslutninger: lista vises bare ved Åpen, «Meldt før endring» er en nøytral merkelapp, og merket telles ikke i menyen før 3.5.
- Implementering i en subagent, så review i tre lag og retting av funnene med samme subagent.
- Branch `story/3-2-se-de-interesserte`, PR #17 (med loggen for 3.1), grønn CI, merge og deploy.

### Resultat
- **Lista:** på eget oppdrag med status Åpen står `h2` «N har meldt interesse», og under den én ikke-lenkerad per interessert. Raden har navnet som `h3`, «Meldt før endring», erfaringen, meldingen og «Se profil». Uten interesserte står tomtilstanden, men ikke når tidspunktet er passert.
- **Ny kode:**
  - `hent_offentlige_brukere` i identity
  - `interesserte`, som gir tre spørringer uansett antall
  - `meldt_for_endring`
  - `OppdragRad.antall_interesserte`
  - `HjelperRad.merker` med «Oppdraget er endret etter at du meldte interesse»
- **Seed:** Nora og Jonas er interessert i «Måke snø i innkjørselen». «Raking av løv i hagen» er endret etter Olas interesse, og Jonas meldte interesse etter endringen.
- **Commits:** bbda59e, 1df47d3, 1780b09, 3b53302, 0498e31 og 704e0d9. Merget som 8b68171 (PR #17).
- **Tester:** 1391 vanlige og 217 E2E-tester bestått lokalt. CI er grønn.
- **Deploy:** run 46676565883 er grønn.
- **Review:** 16 funn. 4 er rettet (tomtilstanden og raden når tidspunktet er passert, død kode og en testopprydding), og 12 er avvist.
- Push direkte til main ble stoppet av sikkerhetssjekken. Loggen og sprint-status går derfor inn på main via PR-en for neste story (gjelder også loggen for 3.1, som kom med i PR #17).
- `3-2` er satt til `done` i sprint-status.

### Åpne punkter
- Tastatursjekk av lista over interesserte og merket i hjelper-fanen, cirka fem minutter. Utsatt til 6.1.
