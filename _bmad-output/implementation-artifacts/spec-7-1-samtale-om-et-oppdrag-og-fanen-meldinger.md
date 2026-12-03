---
title: 'Story 7.1 – Samtale om et oppdrag og fanen «Meldinger»'
type: 'feature'
created: '2026-12-03'
status: 'done'
baseline_commit: '90deb4907070973e0c3f09ff91517edfe0e4d424'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-7-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Oppdragsgiveren og de som melder interesse, kan ikke snakke sammen i appen. Spørsmål før valget krever telefonnummer, som først vises etter at hjelperen er valgt, og meldingen ved «Meld interesse» kan ikke besvares.

**Approach:** Hver interessert får én samtale per oppdrag med oppdragsgiveren (tabellene `samtale` og `melding`, AD-19). Samtalen opprettes ved første «Meld interesse», og meldingen derfra blir første melding. Et fjerde menyvalg, «Meldinger», viser alle samtalene med oppdragets tittel og miniatyr. Siden `/meldinger/{id}` viser meldingene og skrivefeltet. Detaljene får lenkene «Skriv til …» (FR-28, FR-29, FR-4, FR-9, FR-12–FR-14, FR-17, AD-19, AR-32, UX-DR34, UX-DR35).

## Boundaries & Constraints

**Always:** Bare de to partene ser en samtale. Alle andre, også andre interesserte på samme oppdrag, får samme 404 som for en samtale som ikke finnes. `kan_skrive` gjelder både visningen og POST, og POST sjekker den i samme transaksjon som den skriver. En melding er 1–1000 tegn etter `domene.normaliser_tekst`. Feilene er «Skriv en melding.» og «Teksten kan ha høyst 1000 tegn. Nå har den N.». Ved feil vises 422 med «Feil: » i `<title>`, og teksten beholdes. `skjema_id` er unik, så dobbel innsending gir én melding (`Duplikat` → 303 til samtalen). Meldinger vises eldste først, med «Du» eller fullt navn og tidspunkt, og med `white-space: pre-line`, aldri `|safe`. Meldingstekst logges aldri. En melding øker ikke `oppdrag.versjon`. Tekster, fokus, sidetitler og komponentene `samtale-rad` og `melding` følger EXPERIENCE.md og DESIGN.md (se epic-7-context.md § UX). Ved kontosletting slettes alle samtaler der brukeren er part, med alle meldingene, før resten av FR-4-tabellen. Krav-ID-er står i commits og tester.

**Never:** Ingen uleste, «Ny», tall ved «Meldinger», sortering etter uleste eller endring av menykroken (`Menytall`). Det hører til 7.2. Lest-kolonnene kommer i migreringen, men 7.1 leser dem ikke og skriver ikke til dem. Ingen polling, websockets eller JS som kreves. Ingen `ON DELETE CASCADE`. Ingen samtale uten interesse. Trukket interesse, fjernet hjelper og avbrudd sletter ikke samtalen. `meldinger.py` importerer ikke `service.py` på modulnivå.

**Beslutninger (anbefalt, delegert av Heidi):** Migreringen lager samtaler for eksisterende data: én per rad i `interesse`, med en ikke-tom interessemelding som første melding (`skjema_id` NULL), og én for `valgt_hjelper_id` på oppdrag som mangler den. Da fungerer lenkene også for oppdrag som fantes før. Grunnen til at det ikke kan skrives, beregnes ved lesing: avbrutt → «avbrutt». Valgt hjelper ved Hjelper valgt/Utført → kan skrive. Interesse ved Åpen → kan skrive. Ellers: rad i `tidligere_hjelper` → «ikke lenger hjelper», status Hjelper valgt/Utført → «annen hjelper valgt», ellers → «trukket». Uten 7.2 sorteres lista etter nyeste melding, eller etter når samtalen ble opprettet hvis den ikke har meldinger.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Meld interesse med melding | Amir, Åpent oppdrag, «Kan jeg ta det lørdag?» | Samtale + første melding fra Amir | — |
| Meld interesse uten melding / på nytt | tom tekst, eller etter trekk | Samtale uten melding / samme samtale gjenbrukes | — |
| Send | part som kan skrive, gyldig tekst | 303 `?fokus=ny`, ny melding har fokus | — |
| Dobbel innsending | samme `skjema_id` to ganger | én melding | `Duplikat` → 303 til samtalen |
| Tom / 1001 tegn | — | 422, feil ved feltet, teksten beholdt | ingenting lagres |
| Kan ikke skrive | trukket/annen valgt/ikke lenger/avbrutt | Lesbar, grunnteksten i stedet for feltet | POST → `Konflikt`: 303 til samtalen med «Oppdraget er endret. Last siden på nytt.», ingenting lagres |
| Tredje bruker | annen interessert eller fremmed | 404 på GET og POST | `FinnesIkke` |
| `<script>` i tekst | melding eller tittel | vises som tekst i samtale og liste | — |
| Miniatyr | oppdrag med bilde, seer uten innsyn (ikke valgt, status ikke Åpen) | ingen `<img>` | — |

</frozen-after-approval>

## Code Map

- `app/oppdrag/models.py` -- legg til `Samtale` og `Melding`. Bruk `UtcDateTime`, eksplisitte navn på unik-constraint med flere kolonner (`uq_samtale_oppdrag_id_hjelper_id`), og `skjema_id String(64)` unik og nullable.
- `migrations/versions/0010_samtale_melding.py` -- ny. `render_as_batch`, SQLite og Postgres, med backfill (se beslutningene). Mønsteret finnes i `0009_ki_bruk.py`.
- `app/oppdrag/meldinger.py` -- ny. Reglene i AD-19: `finn_eller_lag_samtale`, `samtale_for(db, samtale_id, seer_id)`, `kan_skrive`, grunntekstene, `send_melding`, `samtaler_for(db, bruker_id)` (lista med siste melding kuttet ved 120 tegn, miniatyrversjon bare med innsyn etter FR-9), `samtale_id_for(db, oppdrag_id, hjelper_id)` og `slett_samtaler_for(db, bruker_id)`. Innsynsregelen er status Åpen, eller at seeren er oppdragsgiveren eller valgt hjelper, som i `hent_for_visning` (service.py:1452). `bildeversjon` (service.py:1379) trengs til URL-en. Importer `service` lokalt i funksjonen, eller flytt `bildeversjon` hvis det trengs.
- `app/oppdrag/service.py` -- `meld_interesse`: kall `finn_eller_lag_samtale` og legg inn en ikke-tom melding etter at interessen er satt inn, i samme transaksjon. `behandle_slettet_konto`: kall `slett_samtaler_for` først. `_slett_egne_apne_og_avbrutte`: slett meldingene og samtalene til oppdragene før `Oppdrag`. Gjelder alle steder som sletter `Oppdrag`-rader.
- `app/oppdrag/routes.py` -- `GET /meldinger` (`oppdrag.meldinger`) og `GET`/`POST /meldinger/{samtale_id:int}` (`oppdrag.samtale`, `oppdrag.send_melding`). Mønsteret med `skjema_id`, `RegelBrudd` → 422 og `Duplikat` fra `send_ny`. `_vis_detaljer` (linje 682) får samtale-id-ene og om det kan skrives, til lenkene.
- `app/oppdrag/templates/oppdrag/meldinger.html`, `samtale.html` -- nye. `detaljer.html`: lenker ved interesseblokken (linje 269–304), per interessert-rad ved «Se profil» og ved telefonboksene (linje 131, 195).
- `app/core/render.py` -- `"meldinger"` i `MENYVALG`. `app/core/templates/core/makroer.html`: menyvalget og snakkeboble-ikonet i `meny`/`_menyvalg` (linje 67–93), uten menytall.
- `app/core/static/css/*.css` -- `.meny--bunn .meny__liste` `repeat(4, …)`, `.samtale-rad`, `.melding`, egne meldinger (`surface-input` og stripe til venstre). Ingen vannrett rulling ved 320 px.
- `app/profil/templates/profil/slett.html` -- «Samtalene dine slettes, også meldingene fra den andre.» i «Dette slettes».
- `app/seed.py` -- samtaler i `legg_inn_eksempeloppdrag`. `bytt_ut_eksempeloppdrag` sletter meldinger og samtaler før interessene. `last_eksempeldata` tømmer nye tabeller av seg selv. Oppdater docstringen. `README.md` § Testbrukere: hvem som har samtaler.
- `tests/conftest.py` -- fabrikkene `lag_samtale` og `lag_melding`.

## Tasks & Acceptance

**Execution:**
- [x] `app/oppdrag/models.py`, `migrations/versions/0010_samtale_melding.py` -- tabellene og backfill -- AD-19
- [x] `app/oppdrag/meldinger.py` -- reglene -- AD-19, FR-28, FR-29
- [x] `app/oppdrag/service.py` -- opprettelse ved interesse og FR-4-sletting -- FR-12, FR-4
- [x] `app/oppdrag/routes.py` + maler + CSS + meny -- sidene, lenkene og fire menyvalg -- FR-28, FR-29, NFR-11, UX-DR34/35
- [x] `app/profil/templates/profil/slett.html` -- tilleggsteksten -- FR-4
- [x] `app/seed.py`, `README.md` -- samtaler før valget (med interessemelding), med valgt hjelper, én der det ikke kan skrives, én på oppdrag med bilde -- DoD
- [x] `tests/conftest.py`, `tests/oppdrag/test_meldinger_regler.py`, `tests/oppdrag/test_meldinger.py`, `tests/profil/test_slette_konto.py`, `tests/core/` (meny) -- hver rad i matrisen mot serveren, tredje bruker, dobbel innsending, sletting også i feil-til-slutt-testen, migrering opp/ned -- FR-28, FR-29, FR-4
- [x] `tests/e2e/test_t1.py` -- `SIDER`: meldinger (med samtaler, tom) og samtale (kan skrive, kan ikke skrive, med feil) -- NFR-11

**Acceptance Criteria:**
- Given innlogget bruker, when hen åpner en side, then menyen har Oppdrag · Mine oppdrag · Meldinger · Profil, og «Meldinger» har `aria-current` på `/meldinger` og på en samtale.
- Given Kari med to interesserte, when hun åpner detaljene, then hver rad har «Skriv til {navn}» til riktig samtale. Amir ser «Skriv til Kari» under interesseteksten, eller «Se samtalen med Kari» når han ikke kan skrive.
- Given Amir sletter kontoen, then alle samtaler der han er part, med alle meldingene, er borte, og testen som feiler til slutt viser at ingenting er slettet.
- Given en bruker uten samtaler, when hen åpner «Meldinger», then tomtilstanden og «Se ledige oppdrag» vises.

## Implementation Notes

- Spec på ca. 2300 tokens (over 1600). Full spec er beholdt etter delegeringen fra Heidi (anbefalt): 7.2 er allerede skilt ut, og resten av 7.1 er ett mål på tvers av lagene. Godkjent og videreført uten stopp, som for Epic 2 og 3.

- Implementert av underagent. CSS-klassene heter `.samtale-melding` og `.samtale-rad`, fordi `.melding` alt brukes til kvitteringer og feil.
- Etter egen gjennomgang: backfill i 0010 hopper over samtaler der oppdragsgiveren eller hjelperen er en gravstein (FR-4), med test i `test_migrering.py`.
- Oppdragsgiveren på et avbrutt oppdrag får ingen lenke i detaljene (lista over interesserte vises ikke). Samtalene nås gjennom «Meldinger».
- `uv run pytest -q`: 2019 passed, 1 skipped. T1 (`-m e2e`): 387 passed (underagenten). Postgres testes første gang i CI.
- Etter reviewen: 11 patcher (funn 2, 3, 5, 6, 7, 11, 12, 15, 16, 17, 18), 1 utsatt (funn 1), resten avvist. `uv run pytest -q`: 2023 passed, 1 skipped. `-m e2e`: 387 passed. Migrering opp/ned/opp uten feil.

## Spec Change Log

## Review Triage Log

| # | Kilde | Funn | Verdikt | Begrunnelse / rute |
|---|-------|------|---------|--------------------|
| 1 | blind | T2/T3-tilleggsrunder mangler i `docs/tester/` | medium | Ekte, men ligger i epicens DoD og står åpent i issues.md for Epic 7. Defer til slutten av epicen. |
| 2 | blind | Notatet om `repeat(3, …)` i epic-7-context.md er utdatert | low | Direkte retting. Patch. |
| 3 | blind | Backfill i 0010 hopper over tidligere hjelpere (`tidligere_hjelper`) | medium | Ekte: Jonas på et gammelt oppdrag får ingen samtale, mens nye data gir det. Patch: backfill fra `tidligere_hjelper` også. |
| 4 | blind | `samtalelenker` kjører 1 + 2N spørringer | low | Ekte, men få interesserte per oppdrag, og retten gir mer kode. Avvist. |
| 5 | blind+edge | «Siste melding» er `max(id)` i lista, men `(opprettet, id)` i samtalen | medium | Ekte for seed og migrering med tilbakedaterte tidspunkt. Patch: lista velger siste etter `(opprettet, id)`. |
| 6 | blind+verif | `slett_samtaler_for_oppdrag` i `_slett_egne_apne_og_avbrutte` gjør aldri noe | low | Ekte: `slett_samtaler_for` har alt slettet dem. Direkte sletting av kallet. Patch. |
| 7 | blind | `+ 3` er hardkodet i `ANTALL_SAMTALER_I_SEED` | low | Direkte retting: regn det ut fra `EKSEMPELOPPDRAG`. Patch. |
| 8 | blind | Seed-meldinger sjekkes ikke mot reglene | low | Retten krever nye vakter, og ingen møter det i dag. Avvist. |
| 9 | blind | Motpart `None` gir tom tekst i `_vis_samtale` | false | `hent_offentlig_bruker` gir «Slettet bruker» for en gravstein, og brukerrader slettes aldri (AD-8). |
| 10 | blind | Tallene i README testes ikke | low | Ingen brukerskade. Avvist. |
| 11 | blind | `Duplikat` sender til samtalen uten `?fokus=ny` | low | Ekte: fokus går tapt etter dobbeltklikk. Direkte retting. Patch. |
| 12 | blind | Innloggingstesten godtar 303 eller 401 | low | Direkte retting til den faktiske oppførselen. Patch. |
| 13 | blind | Ingen samtidighetstest for sending mens hjelperen går | low | Låsen `FOR UPDATE` på oppdraget serialiserer mot `hjelperen_gar`. Testen gir mer kode. Avvist. |
| 14 | blind | CSS-kommentaren motsier regelen | false | `.tekstknapp` har `margin-left: -0.875rem`. Regelen nuller den for lenkene etter den første, som kommentaren sier. |
| 15 | blind | `samtale_url` skrives to steder | low | Patch: en test som sammenligner med `url_path_for`. |
| 16 | blind | `lufte_jonas` har feil navn | low | Kosmetisk, men direkte retting. Patch. |
| 17 | blind | To docstring-linjer i `service.py` er for lange | low | Direkte retting. Patch. |
| 18 | verif | Plassene «slutt» og «passert» for lenken i detaljene har ingen test | medium | Forhåndsverifisert. Patch: to tester. |
| 19 | verif+edge | Oppdragsgiveren får ingen lenke på et avbrutt oppdrag eller til en hjelper som har trukket seg | low | Samsvarer med epicen («ved telefonboksen»). Samtalene nås fra «Meldinger». Retten gir nye grener. Avvist. |
| 20 | edge | Postgres: sending samtidig med kontosletting kan gi FK-feil | low | Veldig sjelden. Slettingen ruller tilbake og kan prøves igjen. Retten krever ny låsing. Avvist. |
| 21 | edge | `RegelBrudd` etterfulgt av at `kan_skrive` blir usann gir 422 uten skjema | low | Kappløp. Siden viser grunnen. Avvist. |
| 22 | edge | Gjenbrukt `skjema_id` fra en annen samtale gir stille tap | low | Skjema-id-en er tilfeldig per skjema, så det skjer bare ved bevisst gjenbruk av egen id. Avvist. |
| 23 | edge | Rekkefølgen i `kan_skrive` gir «ikke lenger hjelper» der «annen hjelper valgt» også stemmer | low | Begge tekstene er sanne, og rekkefølgen er en låst beslutning i specen. Avvist. |
| 24 | edge | Seed krasjer hvis valgt hjelper også står i `EKSEMPELINTERESSER` | low | Tenkt framtidig tilfelle. Seed kjører i dag. Avvist. |

## Verification

**Commands:**
- `uv run pytest -q` -- expected: alle tester grønne (SQLite)
- `uv run alembic upgrade head && uv run alembic downgrade -1 && uv run alembic upgrade head` -- expected: ingen feil
- `uv run pytest -m e2e -q` -- expected: T1 grønn med de nye sidene
