# Story 3.5: «Trenger handling», grupper og tall i menyen

## 2026-12-02 kl. 13:09 — Heidi

### Oppgave
Femte og siste story i den autonome kjøringen av Epic 3, fortsatt fra spec-en med `bmad-build`. «Mine oppdrag» deler radene i gruppene «Trenger handling», «Pågår» og «Ferdige». Oppdragsgiveren får merkene «Hjelperen trakk seg» og «Velg hjelper». Menytallet teller begge fanene, og standardfanen er den som har «Trenger handling» (FR-18, NFR-11, AR-13, UX-DR23).

### Plan
- Spec: [spec-3-5-trenger-handling-grupper-og-tall-i-menyen.md](../../_bmad-output/implementation-artifacts/spec-3-5-trenger-handling-grupper-og-tall-i-menyen.md). Status var `in-progress`, med kode og tester liggende ukommittert fra en avbrutt økt.
- Diffen ble kontrollert mot spec-en, og alle testene kjørt. README, EXPERIENCE og epic-3-context gjensto og ble skrevet ferdig.
- Review i tre lag, retting og tre commits. Branch `story/3-5-trenger-handling-grupper-og-tall-i-menyen`, PR #20, grønn CI, merge og deploy.

### Resultat
- **Merkene:** `merker_lagt_ut` gir «Hjelperen trakk seg», «Velg hjelper» og «Tidspunktet er passert», i den rekkefølgen. «Hjelperen trakk seg» leses fra den nyeste raden i `tidligere_hjelper`, med en korrelert subquery som også `hjelper_med` bruker.
- **Gruppene og fanene:** gruppene og standardfanen kommer fra de rene funksjonene `gruppe_lagt_ut`, `gruppe_hjelper`, `sorter_i_grupper` og `standardfane`. Begge fanene viser gruppene som `h2`. «Velg hjelper» står i detaljene under «N har meldt interesse».
- **Menytallet** teller begge fanene. Med seed gir det Kari 3, Ola 1 og Nora 1, og Ola åpner hjelper-fanen.
- **Funn fra review:** avbrudd, «Behold oppdraget» og «Tilbake» på eget oppdrag sendte til `/mine-oppdrag` uten fane. Eieren kunne da havne i hjelper-fanen. Nå går de til `?fane=lagt-ut`, og en test med Ola dekker det.
- **Commits:** 62aae15, af8f46c og f8a0fec. Merget som d3f8b7c (PR #20).
- **Tester:** 1678 vanlige og 287 E2E-tester besto lokalt.
  - CI er grønn. Postgres-jobben ble kjørt på nytt etter et tidsavbrudd i `setup-uv`, uten testfeil.
  - Deploy: run 46877469632 er grønn, med migrering, deploy og røyktest.
- **Review:** 18 funn. 3 er rettet og 15 avvist. Ingen er utsatt.
- **Dokumentasjon og status:** README sier at Epic 3 er ferdig og har en ny del om gruppene og menytallet. EXPERIENCE er oppdatert. `3-5` og `epic-3` står som `done` i sprint-status.

### Åpne punkter
- Tastatursjekk av gruppene (overskriftsnavigering), menytallet og standardfanen, cirka fem minutter. Utsatt til 6.1.
- Retrospektiv for Epic 3 (valgfri) før Epic 4. Heidi må bekrefte om Epic 4 skal kjøres autonomt på samme måte.
