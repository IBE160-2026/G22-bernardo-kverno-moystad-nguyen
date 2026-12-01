# Story 3.3: Velge hjelper og dele telefonnummer

## 2026-12-01 kl. 21:12 — Heidi

### Oppgave
Tredje story i den autonome kjøringen av Epic 3. Oppdragsgiveren velger én av de interesserte med bekreftelse, og deretter ser de to partene hverandres telefonnummer. «Mine oppdrag» viser situasjonene for valgt hjelper og «Hjelper: …» (FR-15, FR-16, FR-18, FR-7).

### Plan
- Spec: [spec-3-3-velge-hjelper-og-dele-telefonnummer.md](../../_bmad-output/implementation-artifacts/spec-3-3-velge-hjelper-og-dele-telefonnummer.md). Ingen åpne spørsmål. Valgene står under Beslutninger:
  - fullt navn
  - kvittering med verdier i cookien
  - «Velg et nytt tidspunkt …» én gang
  - telefonnummeret som «410 00 006»
  - seed med «Sette sammen bokhylle»
- Implementering i en subagent, så review i tre lag og retting med samme subagent. Reviewerne stoppet på kontoens femtimersgrense (nullstilt 19:50) og ble gjenopptatt etterpå.
- Branch `story/3-3-velge-hjelper-og-dele-telefonnummer`, PR #18 (med loggen for 3.2), grønn CI, merge og deploy.

### Resultat
- **Velge hjelper:** «Velg {navn}» med dialog og bekreftelsesside (`/oppdrag/{id}/velg`).
  - `velg_hjelper` endrer status og `valgt_hjelper_id` i én betinget `UPDATE` og sjekker interessen etterpå, i samme SAVEPOINT.
  - Samtidige valg gir nøyaktig én valgt hjelper.
- **Kvittering:** «Du har valgt {navn}. Avtal detaljene direkte.» kommer fra den nye kvitteringen med verdier.
- **Telefonboksen:** vises bare for partene ved Hjelper valgt og Utført. Data kommer fra `telefon_for_motpart` og `hent_telefon`.
- **Mine oppdrag:** situasjonene «Du er valgt», «Utført» og «Avbrutt» for valgt hjelper. «Hjelper: {navn}» står i radene til oppdragsgiveren. «Avbryt oppdrag» vises også ved Hjelper valgt.
- **Seed:** «Sette sammen bokhylle» med Jonas valgt og Sofie interessert. Det utførte oppdraget får hjelperen gjennom `endre_status`.
- **Commits:** 657e3fd, dca11d7, 7f280f2, a0453e6, a7394a0, be3c131, 1a38f55 og 1983153. Merget som 5756985 (PR #18).
- **Tester:** 1504 vanlige og 246 E2E-tester bestått lokalt.
- **CI:** T1 feilet to ganger på `test_klikk_pa_radflaten_apner_detaljene` ved 360 px, bare i CI. Klikket traff den faste bunnmenyen, fordi raden over («Bytte lyspære i taket») fikk en linje til. Testen ruller nå raden til midten før klikket (1983153), og CI er grønn.
- **Deploy:** run 46733746258 er grønn.
- **Review:** 16 funn. 4 er rettet, og 12 er avvist.
- `3-3` er satt til `done` i sprint-status.

### Åpne punkter
- Tastatursjekk av «Velg …», dialogen, bekreftelsessiden og telefonboksen, cirka fem minutter. Utsatt til 6.1.
