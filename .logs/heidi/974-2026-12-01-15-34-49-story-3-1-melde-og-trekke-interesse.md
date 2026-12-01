# Story 3.1: Melde og trekke interesse

## 2026-12-01 kl. 15:34 — Heidi

### Oppgave
Første story i den autonome kjøringen av hele Epic 3, som Heidi ba om («build hele epic 3 samlet, ta alle avgjørelser som er best»). En hjelper kan melde interesse med en valgfri melding og trekke den igjen. «Mine oppdrag» får fanen «Oppdrag jeg hjelper med» (FR-12, FR-13, FR-8, FR-18, AD-2).

### Plan
- Spec: [spec-3-1-melde-og-trekke-interesse.md](../../_bmad-output/implementation-artifacts/spec-3-1-melde-og-trekke-interesse.md). Den ble skrevet i forrige økt og stod som `in-progress`, med det meste av koden ucommittet.
- En subagent gjorde ferdig implementeringen: EXPERIENCE, `deferred-work.md` og en regex i en klienttest.
- Review i tre lag, så retting av funnene med samme subagent.
- Branch `story/3-1-melde-og-trekke-interesse`, PR #16, grønn CI, merge og deploy.

### Resultat
- **Datamodell:** tabellen `interesse` (migrering 0005) med unik `(oppdrag_id, bruker_id)` og uten CASCADE.
- **Melde og trekke:** `meld_interesse` og `trekk_interesse` starter med en betinget `UPDATE` av `versjon` (AD-2).
- **`_avvis`:** skiller mellom 404, «Tidspunktet er passert.» (uten «Last siden på nytt») og `Konflikt`. `endre_status` bruker den også.
- **Detaljene:** skjemaet med teller, «Du har meldt interesse. …» med «Trekk interessen», eller «Tidspunktet er passert.».
- **«Mine oppdrag»:** fanene med antall, og hjelper-fanen med én situasjon per oppdrag.
- **Seed:** Ola har tre interesser.
- **Utsatte punkter som er lukket:** `ikke_passert` og at FK-en gjorde at seed feilet.
- **Commits:** 7705b04, eff7c45, d047a42, d90ccba, 9d90917 og 33da512. Merget som 72494c9 (PR #16).
- **Tester:** 1346 vanlige og 208 E2E-tester bestått lokalt. CI er grønn på alle fire jobber. T1 feilet først fordi apt-speilet hadde et nettverksbrudd da Chromium skulle installeres. Jobben ble kjørt på nytt uten endringer.
- **Deploy:** run 46668041773 er grønn, med røyktesten OK.
- **Review:** 17 funn. 2 er rettet: «Tilbake» etter et nytt forsøk, og en test av «Ikke valgt». 1 er utsatt til 4.5, og 14 er avvist.
- `3-1` er satt til `done` i sprint-status.

### Åpne punkter
- Tastatursjekk av interesseskjemaet, «Trekk interessen» og fanene, cirka fem minutter. Utsatt til 6.1.
- Story 4.5: sletting av egne åpne oppdrag ved sletting av konto må slette `interesse` (og `tidligere_hjelper`) først (`deferred-work.md`).
