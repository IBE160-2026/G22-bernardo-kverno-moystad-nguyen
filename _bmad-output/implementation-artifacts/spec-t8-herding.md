---
title: 'T8 – herding etter Epic 2–4'
type: 'bugfix'
created: '2026-12-03'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="Brukerens bestilling og tiltak T8 fra retrospektivet">

## Intent

**Problem.** Retrospektivet for Epic 2–4 fant inkonsistent profilvisning og tilbakemeldingsflyt, samt manglende regresjonsdekning før story 6.1.

**Tilnærming.** Bruk samme avrundede snitt for stjerner og tekst (R1, FR-21, story 4.3). Avklar tilgang, status, slettet motpart og tidligere innsending før feltfeil (R2, FR-20, story 4.2). Test Tilbake fra POST-stien for eier og hjelper (R5, NFR-11). Beregn merket bare for valgt hjelper (R6, FR-18), normaliser giverens e-post i seed (R7, NFR-2), og bruk parameternavnet skal_gi for merkefunksjonene (R11). Ta med R3 (FR-4, FR-20, story 4.5) dersom både lås og Postgres-test kan verifiseres innenfor tiltaket. Ellers før funnet i PRD §9.2 og deferred-work.md.

</frozen-after-approval>

## Implementation Notes

- R1 (FR-21): `avrundet_vurderingssnitt` gir grunnlaget for profiltekst og fylte stjerner. Grenseverdien 4,45 gir teksten 4,5 og fem fylte stjerner.
- R2 og R3 (FR-4, FR-20): tjenesten sjekker tilgang og tilstand før feltfeil. Dersom skjemaet blir utilgjengelig før detaljvisningen, svarer ruta med konflikt. Identity holder en delt lås på mottakerraden ut transaksjonen.
- R5, R6, R7 og R11: regresjonstest av Tilbake for begge parter, sjekk av valgt hjelper før merkeberegning, normalisert giver i seed med test, og `skal_gi` som parameternavn.
- SQLite: 1 907 tester bestått med `uv run pytest -q`.
- PostgreSQL 17: 87 tester bestått i samtidighet, tilbakemelding, profil og seed. Når sletting kommer først, avvises innsendingen. Når innsendingen kommer først, fjerner slettingen tilbakemeldingen. I begge tilfeller gjenstår null mottatte tilbakemeldinger.
- Chromium: 12 tester for tilbakemelding bestått med `uv run pytest -q -m e2e tests/e2e/test_t1.py tests/e2e/test_klientatferd.py -k tilbakemelding`.

## Review Triage Log

- Medium, rettet. En ny innsending mellom feltvalidering og visning kunne skjule skjemaet. Ruta gir nå konflikt, med regresjonstest.
- Low, rettet. UX og story 4.3 presiserer avrundingen med 4,45 som grenseeksempel.
- Low, rettet. Story 4.2 henviser til T8 for gjeldende valideringsrekkefølge og lås.
- Low, rettet. Seed-testen bruker store bokstaver og mellomrom rundt giverens e-post.
- Medium, rettet. Begge rekkefølger i samtidighetstesten er verifisert mot PostgreSQL 17 og ført i implementasjonsnotatene.
