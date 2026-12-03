---
title: 'Story 7.2 – Uleste meldinger og tall i menyen'
type: 'feature'
created: '2026-12-03'
status: 'done'
baseline_commit: '1755dd99bad8f5febbc9f26d5388820e8a3f5e23'
route: 'dispatch'
review_loop_iteration: 1
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-7-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Appen har ingen varsler. Derfor ser ikke brukeren at noen har skrevet før hen åpner hver samtale, og «Meldinger» viser ikke hvilke samtaler som har nye meldinger.

**Approach:** Lest-status lagres som melding-id i `samtale.giver_lest_til` og `samtale.hjelper_lest_til` (kolonnene fra 0010, ingen ny migrering). Menykroken gir `Menytall(mine_oppdrag, meldinger)`, og «Meldinger» får tallet for uleste. Lista får «N nye meldinger» og uleste først, og samtalen får «Ny» (FR-29, NFR-2, NFR-11, AD-19, AR-32, UX-DR34, UX-DR35).

## Boundaries & Constraints

**Always:** En melding er ulest for mottakeren når den er fra motparten og id-en er større enn `COALESCE(<mottakers>_lest_til, 0)`. Egne meldinger er aldri uleste. GET av samtalen setter seerens `*_lest_til` til høyeste melding-id i samtalen i en egen `with db.begin():` før sida rendres, og verdien synker aldri. «Ny» settes på motpartens meldinger med id over den gamle verdien, bare i denne visningen. Bare GET av samtalen endrer lest-status. `send_melding` og `legg_inn_forste_melding` endrer den ikke, fordi egne meldinger alt er utelukket av `avsender_id`. Menytallet for meldinger er summen over alle samtalene til brukeren, med én spørring, og beregnes ved hver sidelasting (samme vilkår som tallet ved «Mine oppdrag»: bare innlogget, aldri med `med_menytall=False` eller i fragmenter). Tallet vises ikke ved 0, er `aria-hidden`, og den skjulte teksten «, N uleste» gir navnet «Meldinger, 2 uleste». Tekstene følger EXPERIENCE.md: «Du har 2 uleste meldinger.» / «Du har 1 ulest melding.» under `h1`, samme tall som menyen. «2 nye meldinger» / «1 ny melding» er `action-tag` med skjult «Ulest: », og «Ny» er `action-tag` etter avsender og tidspunkt. Lista sorteres med uleste først, deretter som i 7.1. Krav-ID-er står i commits og tester.

**Never:** Ingen ny migrering, ingen polling, websockets eller JS. Lest-status endres aldri av andre GET-er enn samtalen, heller ikke av 422-visningen etter «Send». Merkene og tallet i «Mine oppdrag» endres ikke. Ingen nye farger.

**Beslutninger (anbefalt, delegert av Heidi):** Meldinger som fantes før 7.2 (lest-kolonne NULL), regnes som uleste til samtalen åpnes. Appen vet ikke om de er lest, og det trengs ingen datamigrering. Seed setter lest-status slik at alt er lest, unntatt meldinger merket `ulest`. Nora får en ny melding på «Måke snø i innkjørselen», så Kari har 2 uleste fra Nora. Kari sitt «Takk, Ola!» er ulest for Ola, så han har 1. Heidi bestemte 2026-12-03, etter review (funn 1), at «Send» ikke skal markere som lest: en melding fra motparten som kom mens siden var åpen, skal få «Ny» og telles. T2 og T3 (tilleggsrundene i `docs/tester/`) hører til det åpne punktet for Epic 7 og gjøres ikke her.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| To uleste | Amir har sendt 2 meldinger som Kari ikke har sett | Kari: «Meldinger, 2 uleste», raden står først med «2 nye meldinger», linja «Du har 2 uleste meldinger.» | — |
| Åpne samtalen | Kari åpner den | de 2 har «Ny», menyen på samme side viser ikke dette tallet, og neste lasting har ingen «Ny» | — |
| Egen melding | Kari sender | teller ikke for Kari, gir 1 ulest for Amir | — |
| Samme tidspunkt | 2 meldinger med lik `opprettet`, den første er lest | tallet er 1 | — |
| Flere samtaler | to brukere, tre samtaler med blandet lest-status | sum av uleste fra motparter, bare de | — |
| Tallet 0 / utlogget / feilside | — | intet tall og ingen skjult tekst | — |
| Tredje bruker | GET av andres samtale | 404, lest-status uendret | `FinnesIkke` før skriving |

</frozen-after-approval>

## Code Map

- `app/core/domene.py` -- ny `@dataclass(frozen=True) Menytall(mine_oppdrag: int, meldinger: int)`.
- `app/oppdrag/meldinger.py` -- ny `antall_uleste(db, bruker_id) -> int`: én `COUNT` over `Melding` ⋈ `Samtale` ⋈ `Oppdrag` med vilkåret over for begge rollene. Ny `marker_lest(db, samtale_id, seer_id) -> int`: kaller `samtale_for` (404 før skriving), oppdaterer riktig kolonne til `max(Melding.id)` når den er høyere, og gir den gamle verdien (NULL → 0). `MeldingVisning` får `er_ny: bool`, og `meldinger_i(..., ny_etter: int | None = None)` (None betyr ingen «Ny»). `SamtaleRad` får `uleste: int` (korrelert delspørring). `samtaler_for` sorterer `uleste > 0` først, så som før. `send_melding` (linje 246) og `legg_inn_forste_melding` (linje 296) setter avsenderens kolonne. Oppdater docstringen i modulen.
- `app/oppdrag/service.py:2270` -- `antall_trenger_handling` beholdes. Ny `menytall(db, bruker_id) -> Menytall` kaller den og `meldinger.antall_uleste`.
- `app/__init__.py:41-91` -- standardkroken blir `menytall`. Oppdater typer, docstring og feilteksten.
- `app/core/render.py:197` -- `meny_antall(request)` blir `menytall(request) -> Menytall` (`Menytall(0, 0)` uten innlogging). `render` legger `meny_antall` (= `mine_oppdrag`, så `mine.html` og routes.py:343 er uendret) og `meny_uleste` i konteksten. `med_menytall=False` gir 0 for begge. Oppdater docstringen.
- `app/core/templates/core/makroer.html:59-110` -- `_menyvalg`: «meldinger» med `meny_uleste > 0` gir samme `menytall`-span og `skjult-tekst` «, N uleste». `handlingsmerke(tekst, skjult_foran="Må gjøres: ")`, så «Ulest: » og «» (for «Ny») kan gis. Oppdater kommentarene.
- `app/oppdrag/routes.py:1376-1450` -- `meldinger_side` uendret bortsett fra docstring. `samtale_side`: `with db.begin(): ny_etter = meldinger.marker_lest(...)`, så `_vis_samtale(..., ny_etter=ny_etter)`. `_vis_samtale` sender `ny_etter` videre til `meldinger_i`. POST/422 gir ingen `ny_etter`.
- `app/oppdrag/templates/oppdrag/meldinger.html` -- linja under `h1` med `meny_uleste`, og `m.handlingsmerke(...)` i `samtale-rad__linjer` når `rad.uleste`. `samtale.html` -- `m.handlingsmerke("Ny", skjult_foran="")` i `samtale-melding__meta` når `melding.er_ny`. Oppdater kommentarene.
- `app/core/static/css/app.css:1378-1412` -- kommentaren om `.menytall` nevner begge. Bare nye regler hvis 320 px brekker.
- `app/seed.py:279-310`, `:540-550` -- `Eksempelmelding.ulest: bool = False`, den nye Nora-meldingen (16 t, `ulest=True`) og `ulest=True` på «Takk, Ola!». Etter innsettingen settes hver parts `*_lest_til` til høyeste id under første uleste melding til hen, ellers høyeste id. `README.md:144-154` -- hvem som har uleste, og forklaringen av tallet.
- Tester som må tilpasses: krok-lambdaene i `tests/core/test_render.py:323,374`, `tests/core/test_config.py:151` og spionen `tests/oppdrag/test_mine_oppdrag.py:101` gir `Menytall`. `tests/oppdrag/test_meldinger.py:159` forventer nå tall. E2E `.menytall:visible` (`test_t1.py:181,547,558`, `test_klientatferd.py:825,1019`) må avgrenses til lenken «Mine oppdrag» når brukeren også har uleste. `tests/oppdrag/test_grunnsider.py:41` fjerner spans og bør tåle teksten «uleste».

## Tasks & Acceptance

**Execution:**
- [x] `app/core/domene.py`, `app/oppdrag/meldinger.py`, `app/oppdrag/service.py`, `app/__init__.py` -- `Menytall`, lest-status og menykroken -- AD-19, FR-29
- [x] `app/core/render.py`, `makroer.html`, `meldinger.html`, `samtale.html`, `routes.py`, CSS -- tallet, linja, merkene og «Ny» -- FR-29, NFR-11, UX-DR34/35
- [x] `app/seed.py`, `README.md` -- uleste for Kari (2) og Ola (1) -- NFR-2
- [x] `tests/oppdrag/test_meldinger_regler.py`, `tests/oppdrag/test_meldinger.py`, `tests/core/test_render.py`, `tests/test_seed_og_admin.py` -- hver rad i matrisen mot serveren, testen med to brukere og tre samtaler, `marker_lest` aldri nedover og ikke for tredje bruker, sorteringen, seed-tallene, tilpasning av eksisterende tester -- FR-29, AD-19
- [x] `tests/e2e/test_t1.py` -- `SIDER`: Meldinger med uleste (Kari) og bunnmenyen med to tall ved 320 px uten vannrett rulling -- NFR-11

**Acceptance Criteria:**
- Given Kari etter seed, when hun laster en hvilken som helst side, then «Meldinger» viser 2 med navnet «Meldinger, 2 uleste» i både topp- og bunnmenyen, og Ola ser 1.
- Given Amir (ingen samtaler), when han laster en side, then «Meldinger» har intet tall.
- Given Kari åpner «Meldinger», then samtalen med Nora står først med «2 nye meldinger», og når hun har åpnet den og går tilbake, er linja og tallet borte.

## Implementation Notes

- Spec på ca. 1900 tokens (over 1600). Full spec er beholdt etter delegeringen fra Heidi (anbefalt): menytallet, lista og «Ny» er ett mål, og de bygger på samme lest-status. Godkjent og videreført uten stopp, som for 7.1.

- Implementert av underagent. Avvik fra Code Map: også Noras melding kl. 17 («Ja, det går fint …») er `ulest=True`. Med regelen «høyeste id under første uleste» ville bare den nye meldingen (16 t, «Skal jeg ta med strøsand også?») gitt Kari 1 ulest, og intensjonen krever 2.
- `uv run pytest -q`: 2050 passed, 1 skipped. `-m e2e`: 393 passed (underagenten). Berørte testfiler kjørt på nytt: 234 passed. Ny SQL (CASE i ORDER BY, betinget UPDATE) testes på Postgres først i CI.
- Etter reviewen: Heidi fjernet regelen om lest ved «Send» (funn 1, se Spec Change Log). 5 patcher (funn 2, 3, 8, 9, 10), resten avvist med begrunnelse. Ingenting utsatt. `uv run pytest -q`: 2051 passed, 1 skipped. `-m e2e`: 393 passed.

## Spec Change Log

- **Runde 1 (review, funn 1).** Utløser: «Send» flyttet avsenderens `*_lest_til` til den nye meldingen, så en melding fra motparten som kom mens siden var åpen, ble regnet som lest uten «Ny». Endring: Heidi fjernet regelen i den låste delen. Nå endrer bare GET av samtalen lest-status. Unngått tilstand: meldinger som aldri ble sett, telles ikke. KEEP: resten av implementeringen (Menytall, `marker_lest`, `antall_uleste`, lista, «Ny», seed og testene). Koden ble ikke rullet tilbake, fordi endringen bare fjerner to kall. Det var Heidis valg.

## Review Triage Log

| # | Kilde | Funn | Verdikt | Begrunnelse / rute |
|---|-------|------|---------|--------------------|
| 1 | blind+edge+verif | «Send» flytter avsenderens `*_lest_til` til den nye meldingen, så en melding fra motparten som kom mens siden var åpen, regnes som lest uten «Ny». Det samme gjelder `legg_inn_forste_melding` når interessen meldes på nytt | medium | Ekte: regelen står i den låste delen («send_melding og legg_inn_forste_melding setter avsenderens *_lest_til»), og den strider mot «ulest til mottakeren åpner samtalen». Egne meldinger er alt utelukket med `avsender_id != bruker_id`. intent_gap: spørsmål til Heidi. |
| 2 | blind | Docstringene i `meldinger_i` og `_vis_samtale` sier at det ikke er «Ny» «etter Send» fordi `ny_etter` er None, men redirecten går via `marker_lest` | low | Ekte, direkte retting. Patch (etter svaret på 1). |
| 3 | blind | Menyen leser «Meldinger, 1 uleste» | low | Ekte, «1 ulest» er riktig bøyning (som «1 ny melding»). Direkte retting. Patch. |
| 4 | blind | «Ulest» er definert to steder (`_uleste_vilkar` og delspørringen i `samtaler_for`) | low | Én test holder dem like. Retten er en refaktorering. Avvist. |
| 5 | blind | Antall uleste regnes to ganger per rad i ORDER BY | low | Ubetydelig med få samtaler, og Postgres godtar ikke uttrykk på et alias i ORDER BY, så retten blir mer kode. Avvist. |
| 6 | blind | Forhåndshenting i nettleseren kan markere som lest | false | Appen har ingen `speculationrules`, `prefetch` eller `prerender` (søkt i `app/`), og nettlesere henter ikke vilkårlige lenker på forhånd uten det. |
| 7 | blind+edge | Meldinger fra før 7.2 regnes som uleste etter deploy, og ingen datamigrering eller merknad i README | low | Låst beslutning i specen (ingen datamigrering). Bare testbrukere i produksjon. Avvist. |
| 8 | blind | Tre funksjoner heter `menytall` (render, service og testhjelperen), og testene trenger aliaset `ekte_menytall` | low | Ekte forvirring for utviklere. Direkte omdøping av `render.menytall` til `hent_menytall`. Patch. |
| 9 | blind | To testnavn stemmer ikke med det de sjekker | low | Direkte omdøping. Patch. |
| 10 | blind | Importrekkefølgen i to testfiler og én blank linje for lite i `test_seed_og_admin.py` | low | Direkte retting. Patch. |
| 11 | blind | Ingen HTTP-test viser at det å åpne én samtale bare nullstiller den | low | `marker_lest` oppdaterer `WHERE Samtale.id = …`, og verifikasjonslaget fant ingen hull. Avvist. |
| 12 | blind | Planleggingsfilene er ute av takt (sprintstatus in-progress, specen in-review) | false | Det er workflowen: sprintstatus blir done etter merge, og triageloggen fylles nå. |
| 13 | edge | «database is locked» i `marker_lest` på GET gir 500 | low | Gjelder alle lesinger i SQLite (BEGIN IMMEDIATE), ikke bare denne. En `Konflikt` til samme side kan gi en løkke. Avvist. |
| 14 | edge | En melding som kommer mellom `marker_lest` og `meldinger_i`, får «Ny» men forblir ulest | low | Svært smalt vindu. Den vises igjen ved neste lasting, og retten gir mer kode. Avvist. |
| 15 | edge | En innskutt menykrok som gir `int`, krasjer | false | Bare testene skyter inn kroker, og de er oppdatert. Kontrakten står i `lag_app`. |
| 16 | edge | `_lest_til` i seed stopper ved første uleste, så senere meldinger uten `ulest` blir også uleste | low | Ingen slike data i seed, og docstringen beskriver regelen. Avvist. |

## Verification

**Commands:**
- `uv run pytest -q` -- expected: alle tester grønne (SQLite)
- `uv run pytest -m e2e -q` -- expected: T1 grønn med de nye tilstandene
