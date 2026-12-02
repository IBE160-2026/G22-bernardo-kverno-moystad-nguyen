# Story 4.1: Markere oppdraget som utført

## 2026-12-02 kl. 14:54 — Heidi

### Oppgave
Heidi ba om at Epic 4 bygges med `bmad-build` «på samme måte som epic 3»: autonomt, én story om gangen, med egen spec, review, branch og PR, merge ved grønn CI og deploy. Dette er første story. Valgt hjelper og oppdragsgiver kan markere et oppdrag med Hjelper valgt som utført, og merket «Er jobben gjort?» vises for begge parter (FR-19, FR-18).

### Plan
- `epic-4-context.md` er kompilert fra planleggingsdokumentene.
- Spec: [spec-4-1-markere-oppdraget-som-utfort.md](../../_bmad-output/implementation-artifacts/spec-4-1-markere-oppdraget-som-utfort.md). Beslutningene er tatt etter det anbefalte alternativet og står i specen som «delegert av Heidi».
- Implementering i en egen agent. Deretter kontroll av diffen mot specen, review i tre lag (Blind Hunter, Edge Case Hunter, Verification Gap), retting og commits på branchen `story/4-1-markere-oppdraget-som-utfort`. PR #21, grønn CI, merge og deploy.

### Resultat
- **Regelen:** `marker_utfort` går gjennom `endre_status(hjelper_valgt → utfort)` med hvem og når i `WHERE`, gjennom den nye parameteren `ekstra_vilkar`.
  - Oppdragsgiveren kan markere når tidspunktet er passert.
  - Valgt hjelper kan markere fra kl. 00:00 norsk tid på datoen (`tidspunkt < tid.neste_midnatt(na)`). Det er én sammenligning, så SQLite og Postgres gir samme svar, også over sommertid.
  - `kan_markere_utfort` er den samme regelen for visningen, og en test sjekker at de to er enige.
- **Detaljene:** «Marker som utført» er primærknapp og har dialog og en bekreftelsesside uten JS. Kvitteringen er «Oppdraget er markert som utført.».
  - Før datoen ser valgt hjelper «Du kan markere oppdraget som utført fra fredag 6. nov.» (`tid.vis_dato`, filteret `dato_kort`).
  - Den som ikke er part, får 404. En part som er for tidlig, ved feil status eller som nummer to av to samtidige markeringer, får «Oppdraget er endret. Last siden på nytt.».
- **Merket «Er jobben gjort?»** står i `merker_lagt_ut` og `merker_hjelper`. Det gir «Trenger handling» og menytall hos begge parter.
- **Seed:** «Bære ut gammelt kjøleskap» (Sofie, Jonas valgt, passert). Det gir 15 oppdrag, som er taket i NFR-2. Sofie og Jonas har menytallet 1, og Jonas åpner hjelper-fanen.
- **Review:** 15 funn. 6 er rettet og 9 avvist, og ingen er utsatt. Det viktigste: valgt hjelper som markerte uten JS, fikk «Tilbake» til en tom fane. Nå går den til `?fane=hjelper`, også etter «Trekk meg». Filteret er omdøpt til `dato_kort`, slik arkitekturen sier.
- **Commits:** 62ab029 (spec), 62b1531, 8d3cfc3, 9b77c29, 741e860, a4e8df1 og bf56811. Merget som f672df4 (PR #21).
- **Tester:** 1805 vanlige og 311 E2E-tester besto lokalt. CI er grønn (SQLite, Postgres, T1 og gitleaks).
- **Deploy:** run 46895059781 er grønn, med migrering, deploy og røyktest.
- **Status:** `epic-4` er `in-progress` og `4-1` er `done` i sprint-status. README, EXPERIENCE (to [ASSUMPTION] er fjernet) og epic-4-context er oppdatert.
- Lukket i `issues.md`: punktet om å bekrefte at Epic 4 skal kjøres autonomt. Heidi bekreftet det i dag, og den valgfrie retrospektiven for Epic 3 ble hoppet over.

### Åpne punkter
- Tastatursjekk av «Marker som utført», dialogen, bekreftelsessiden og datoteksten, cirka fem minutter. Utsatt til 6.1.
- Story 4.2 må gjenbruke et eksisterende oppdrag i seed til «Utført uten tilbakemelding», fordi 15 oppdrag er taket i NFR-2.
