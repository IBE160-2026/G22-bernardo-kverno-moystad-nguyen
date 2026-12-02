---
title: 'Story 3.5: «Trenger handling», grupper og tall i menyen'
type: 'feature'
created: '2026-12-01'
status: 'done'
baseline_commit: 'e8a988cf86057ec51962c9e396c97ab29439d988'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-3-context.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G22-bernardo-kverno-moystad-nguyen-2026-11-07/EXPERIENCE.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G22-bernardo-kverno-moystad-nguyen-2026-11-07/mockups/key-mine-oppdrag.html'
  - '{project-root}/_bmad-output/planning-artifacts/prds/prd-G22-bernardo-kverno-moystad-nguyen-2026-11-05/prd.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** «Mine oppdrag» er én lang liste per fane, sortert etter tidspunkt (2.4–3.4). Uten varsler ser ikke brukeren med en gang hva som venter. Menytallet teller bare «Tidspunktet er passert» på egne oppdrag (2.4). Merkene «Velg hjelper» og «Hjelperen trakk seg» finnes ikke. Merket «Oppdraget er endret …» (3.2) telles ikke. Standardfanen er alltid «Oppdrag jeg har lagt ut» (FR-18, NFR-11, UX-DR23).

**Approach:**
- **Merkene.** `merker_lagt_ut` får hele merkelista i FR-18 for oppdragsgiveren, så langt den finnes:
  1. «Hjelperen trakk seg»
  2. «Velg hjelper»
  3. «Tidspunktet er passert»

  «Er jobben gjort?» og «Gi tilbakemelding» kommer i Epic 4. Rekkefølgen over er visningsrekkefølgen. `merker_hjelper` beholder «Oppdraget er endret …».
- **Gruppene.** `gruppe_lagt_ut(status, merker)` og `gruppe_hjelper(situasjon, merker)` er rene funksjoner som gir «Trenger handling», «Pågår» eller «Ferdige» etter tabellen i FR-18. `sorter_i_grupper(rader)` gir gruppene i den rekkefølgen, uten tomme grupper. «Trenger handling» og «Pågår» sorteres med tidligste tidspunkt først, og «Ferdige» med nyeste først. Like tidspunkt sorteres som i FR-10.
- **Fanene.** Begge fanene viser gruppene som `h2` med lister.
- **Menytallet.** Tallet er antall oppdrag med minst ett merke i begge fanene. Det kommer fra de samme funksjonene, så lista og tallet aldri spriker.
- **Standardfanen.** Uten `fane` åpnes fanen med «Trenger handling» («lagt ut» hvis begge har det).
- **Detaljene.** I detaljene står «Velg hjelper» rett under «N har meldt interesse».

**Beslutninger (anbefalt alternativ, delegert av Heidi 2026-11-28):**
- **«Hjelperen trakk seg»** vises når status er `apen` og den nyeste raden i `tidligere_hjelper` for oppdraget har `arsak` `trakk_seg` eller `slettet` (spinen, AD-3). Velges en ny hjelper, blir status Hjelper valgt, og merket forsvinner. Det samme skjer ved avbrudd. Fjernes den nye hjelperen etterpå, blir den nyeste raden `fjernet`, og merket kommer ikke tilbake. Merket står også når tidspunktet er passert, sammen med «Tidspunktet er passert» (FR-18 sier at det forsvinner bare ved nytt valg eller avbrudd).
- **«Velg hjelper»:** status `apen`, tidspunktet ikke passert, og minst én interessert. Er tidspunktet passert, står «Tidspunktet er passert» i stedet (FR-18).
- **Hvor merkene står i detaljene.** «Velg hjelper» står under `h2` «N har meldt interesse», i samme rekkefølge i koden (EXPERIENCE § Rader i lister). De andre merkene står der merkene til eieren står i dag (2.5), uten «Velg hjelper».
- **Menykroken** bruker `lagt_ut_av` og `hjelper_med` og teller rader med merker. Det gir noen flere spørringer per side, men én definisjon (AR-13, AD-3). En oppdragsgiver kan ikke ha interesse i eget oppdrag, så ingen oppdrag telles to ganger.
- **Fanene får ingen `h2`.** Gruppenavnene er `h2`. Det er grunnen til at fanene ikke fikk `h2` i 3.1.
- **Rekkefølgen i «Ferdige» ved like tidspunkt** følger FR-10: eldste utlagte først, så id. «Nyeste først» gjelder bare tidspunktet.
- **Seed** endres ikke. Kari får «Velg hjelper» på to oppdrag og «Tidspunktet er passert» på ett (menytallet blir 3, som i mockupen). Ola får «Oppdraget er endret …» (1). Nora får «Hjelperen trakk seg» på «Måke trappa før helgen» fra 3.4. Testene og T1 som har låst menytallet 1 for Kari, oppdateres, fordi denne storyen utvider tellingen (AC i 3.5).
- Specen beholdes samlet, fordi storyen er ett mål.

## Boundaries & Constraints

**Always:**
- **Ordrette tekster:** gruppene «Trenger handling», «Pågår» og «Ferdige» (EXPERIENCE). Merkene «Velg hjelper», «Hjelperen trakk seg», «Tidspunktet er passert» og «Oppdraget er endret etter at du meldte interesse», aldri forkortet. Menyteksten «Mine oppdrag, N trenger handling» og linja «N oppdrag trenger at du gjør noe.» (fra 2.4, uendret) viser det nye tallet.
- **Én rad per oppdrag:**
  - Et oppdrag står i nøyaktig én gruppe, og en gruppe uten oppdrag vises ikke.
  - I hjelper-fanen avgjør situasjonen gruppen. «Ikke valgt», «Du er ikke lenger valgt», «Du trakk deg», «Tidspunktet er passert», «Utført» og «Avbrutt» står under «Ferdige» når raden ikke har merke.
  - Situasjoner er ikke merker.
- **Menytallet:**
  - Et oppdrag med flere merker telles én gang.
  - Tallet regnes ved hver sidelasting gjennom menykroken, og ingenting lagres om hva brukeren har sett (AD-3).
  - Tallet vises ikke ved 0.
- **Lenkeradene** har fortsatt `aria-describedby` til merkelinja (UX-DR9). Snarveiene på rader med «Tidspunktet er passert» (2.5), «N har meldt interesse», «Hjelper: …» og situasjonene står som før.
- **Fanene:**
  - Valgt fane (`?fane=`) styres som før.
  - Tom fane viser tomtilstanden fra 3.1/2.4, uten grupper.
  - Den aktive fanen har `aria-current="page"`.
  - `<title>` følger fanen.
- **Ren beregning:** merker, grupper og tall er rene funksjoner i servicen, og malen får bare dataklasser (AD-16).
- Alt virker uten JS. Krav-ID-er står i commits og tester.

**Never:**
- Fra Epic 4: «Er jobben gjort?» og «Gi tilbakemelding».
- Ingen lagring av «sett».
- Ingen ny tabell eller migrering.
- Ingen endring av reglene for melde, trekke, velge, fjerne eller trekke seg.
- Ingen `|safe` og ingen regler i JS.

## I/O & Edge-Case Matrix

Klokka står fast på `FAST_KLOKKE`, og seed er lastet med forløpene fra 3.1–3.4.

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Kari, lagt ut | `/mine-oppdrag` | «Trenger handling»: «Bære ved» («Tidspunktet er passert», med snarveiene), «Måke snø» og «Raking av løv» («Velg hjelper»), sortert etter tidspunkt med tidligste først. «Pågår»: «Hjelp med nytt nettbrett». «Ferdige»: «Lufte hunden» (Avbrutt) og «Bytte lyspære» (Utført), med nyeste tidspunkt først. Linja «3 oppdrag trenger at du gjør noe.» og menytallet 3 | – |
| Standardfane | Ola uten `fane` (merke bare i hjelper-fanen) | hjelper-fanen åpnes med `aria-current="page"`. Kari uten `fane`: «lagt ut». En bruker med merker i begge: «lagt ut». En bruker uten merker: «lagt ut». `?fane=lagt-ut` overstyrer alltid | – |
| Ola, hjelper | `?fane=hjelper` | «Trenger handling»: «Raking av løv» («Venter på svar» og merket «Oppdraget er endret …»). «Ferdige»: «Bære ved» («Tidspunktet er passert») og «Lufte hunden» («Avbrutt»), med nyeste tidspunkt først. Ingen «Pågår». Menytallet 1 | – |
| Velg hjelper | eget åpent oppdrag, ikke passert, 1 interessert | merket i raden og i detaljene rett under «1 har meldt interesse» | – |
| Velg hjelper, uten | 0 interesserte, passert, Hjelper valgt eller Avbrutt | ikke merket. Passert gir «Tidspunktet er passert» | – |
| Hjelperen trakk seg | Nora, «Måke trappa» etter 3.4 (Åpen, ingen andre interessert) | merket «Hjelperen trakk seg» og «Trenger handling». Med en ny interessert: begge merkene, «Hjelperen trakk seg» først | – |
| Trakk seg, så nytt valg | Nora velger en ny hjelper | merket er borte, og raden står under «Pågår» | – |
| Trakk seg, så fjernet | ny hjelper valgt og så fjernet | nyeste rad er `fjernet`, så ikke «Hjelperen trakk seg» | – |
| Trakk seg, avbrutt | Nora avbryter | merket er borte, og raden står under «Ferdige» | – |
| Trakk seg, passert | tidspunktet passerer etterpå (`sett_na`) | «Hjelperen trakk seg» og «Tidspunktet er passert» | – |
| Fjernet | bare `fjernet`-rader | ikke merket | – |
| Flere merker, én telling | et oppdrag med «Hjelperen trakk seg» og «Velg hjelper» | menytallet øker med 1 | – |
| Situasjoner i grupper | én rad for hver situasjon i FR-18 | «Venter på svar» og «Du er valgt» uten merke gir «Pågår». Med merke gir de «Trenger handling». De seks andre gir «Ferdige» | – |
| Lagt ut i grupper | status Åpen eller Hjelper valgt uten merke gir «Pågår». Utført eller Avbrutt uten merke gir «Ferdige». Med merke gir det «Trenger handling» | som venstre kolonne | – |
| Like tidspunkt | to rader med samme tidspunkt i hver gruppe | eldste utlagte først, så id, også i «Ferdige» | – |
| Tom gruppe | ingen rader i «Pågår» | ingen overskrift «Pågår» | – |
| Tom fane | Kari i hjelper-fanen | tomtilstanden, uten grupper | – |
| Menyen | Kari på `/` og på `/profil` | «Mine oppdrag» med tallet 3 og skjult «, 3 trenger handling». Amir (ingen merker): ikke noe tall | – |
| Endret tidspunkt | Kari endrer tidspunktet på «Bære ved» fram i tid | «Tidspunktet er passert» blir «Velg hjelper» (Ola er interessert), og menytallet er fortsatt 3. Olas situasjon blir «Venter på svar» og står under «Pågår» eller «Trenger handling», etter merket «Oppdraget er endret …» | – |
| Invariant 2.4–3.4 (T-6) | radene, snarveiene, dialogene, fanene, situasjonene, «Hjelper: …» og telefonboksen | uendret innenfor gruppene | – |
| Invariant T1 (T-6) | alle sider i `SIDER` | ingen «serious» eller «critical», og ingen vannrett rulling ved 320 px | – |

</frozen-after-approval>

## Code Map

- `app/oppdrag/service.py`:
  - `merker_lagt_ut(status, tidspunkt, *, na)` (2.4), som får `antall_interesserte` og `hjelperen_trakk_seg`
  - `OppdragRad`/`lagt_ut_av` (har `antall_interesserte` og `hjelper`). `lagt_ut_av` må hente om den nyeste raden i `tidligere_hjelper` per oppdrag er `trakk_seg`/`slettet`, i én spørring for alle oppdragene
  - `merker_hjelper`, `HjelperRad`, `hjelper_med` og `situasjon_hjelper` (situasjonskonstantene)
  - `antall_trenger_handling` (menykroken, koblet i `lag_app()`)
  - `TIDSPUNKTET_ER_PASSERT`
  - Docstringen øverst
- `app/oppdrag/models.py` -- `TidligereHjelper` (3.4).
- `app/oppdrag/routes.py`:
  - `mine_oppdrag`: standardfanen og gruppene
  - `_vis_detaljer`: «Velg hjelper» skilt ut fra `merker`, og `passert_merke`
- `app/oppdrag/templates/oppdrag/mine.html` -- radene i begge faner, flyttet inn i en løkke over grupper. Behold markup og id-er for radene. En makro for raden per fane gjør løkken enkel.
- `app/oppdrag/templates/oppdrag/detaljer.html` -- `h2` «N har meldt interesse» (3.2), «Velg et nytt tidspunkt …» (3.3) og merkene for eieren (2.5).
- `app/core/templates/core/base.html` eller menymakroen -- tallet fra menykroken (2.4). Ingen endring er ventet utover tallet.
- `app/core/static/css/app.css` -- avstand for gruppeoverskriftene.
- Testene som har låst Karis menytall eller rekkefølgen i «Mine oppdrag»: `tests/oppdrag/test_mine_oppdrag.py`, `test_mine_oppdrag_regler.py`, `test_avbryte.py`, `test_grunnsider.py`, `test_interesse.py`, `test_interesserte.py`, `test_velge.py`, `tests/e2e/test_t1.py` og `tests/e2e/test_klientatferd.py`.

## Tasks & Acceptance

**Execution:**
- [x] `app/oppdrag/service.py`:
  - konstantene `VELG_HJELPER`, `HJELPEREN_TRAKK_SEG` og gruppenavnene
  - `merker_lagt_ut` med alle tre merkene i fast rekkefølge
  - `hjelperen_trakk_seg` beregnet i `lagt_ut_av`
  - `gruppe_lagt_ut`, `gruppe_hjelper` og `sorter_i_grupper` (rene funksjoner)
  - `antall_trenger_handling` fra `lagt_ut_av` og `hjelper_med`
  - `standardfane(lagt_ut, hjelper) -> str`
  - Docstringen oppdateres

  -- FR-18, NFR-11, AR-13, AD-3
- [x] `app/oppdrag/routes.py` -- `mine_oppdrag` med standardfanen og gruppene. `_vis_detaljer` gir «Velg hjelper» separat -- FR-18, UX-DR23
- [x] `app/oppdrag/templates/oppdrag/mine.html`, `detaljer.html`, `app/core/static/css/app.css` -- gruppene som `h2` med lister i begge faner, og «Velg hjelper» under «N har meldt interesse». Kommentarene oppdateres -- FR-18, UX-DR9, UX-DR26
- [x] `README.md` -- statusseksjonen sier at Epic 2 og 3 er ferdige. Delen om hva testbrukerne kan prøve, nevner gruppene, menytallet (Kari 3, Ola 1) og standardfanen -- README virker på en ren maskin
- [x] `EXPERIENCE.md`:
  - fjern [ASSUMPTION] fra plasseringen av snarveiene hvis den er bekreftet
  - skriv at «Hjelperen trakk seg» også står etter at tidspunktet er passert
  - `epic-3-context.md` får «Fra 3.5 (i koden)»

  -- planleggingsdokumentene holdes oppdatert
- [x] `tests/oppdrag/test_trenger_handling.py` (ny), `tests/oppdrag/test_mine_oppdrag_regler.py`, og testene som har låst det gamle tallet eller den gamle rekkefølgen:
  - en test per rad i situasjonstabellen i FR-18 (gruppe og lenke)
  - en test per merke så langt («Velg hjelper», «Tidspunktet er passert», «Hjelperen trakk seg», «Oppdraget er endret …»), med `sett_na` på begge sider av tidspunktet
  - en test av gruppene for lagt ut, sorteringen med like tidspunkt, standardfanen, og menytallet med flere merker på samme oppdrag og i begge fanene
  - HTTP-tester for hver rad i matrisen

  -- FR-18, NFR-11, UX-DR23
- [x] `tests/e2e/test_t1.py`, `tests/e2e/test_klientatferd.py`:
  - `SIDER`: `mine-oppdrag` (Kari med tre grupper), `mine-oppdrag-hjelper` (Ola med «Trenger handling» og «Ferdige»), `mine-oppdrag-trakk-seg` (Nora med «Hjelperen trakk seg») og den tomme fanen
  - klienttesten for radflaten og navigering mellom overskrifter (`h2` for gruppene) fungerer

  -- NFR-6, NFR-7, SM-5, UX-DR23

**Acceptance Criteria:**
- Gitt Kari med seed, når hun logger inn, så viser menyen «Mine oppdrag» med 3 og den skjulte teksten «, 3 trenger handling». «Mine oppdrag» åpner «Oppdrag jeg har lagt ut» med «3 oppdrag trenger at du gjør noe.», og under «Trenger handling» står tre rader i rekkefølgen etter tidspunkt.
- Gitt Ola med seed, når han trykker «Mine oppdrag», så åpnes «Oppdrag jeg hjelper med», fordi bare den fanen har «Trenger handling», og «Raking av løv i hagen» står der med merket.
- Gitt Nora etter at Jonas trakk seg, når hun åpner «Mine oppdrag», så står «Måke trappa før helgen» under «Trenger handling» med «Hjelperen trakk seg». Når hun velger en ny hjelper, flytter oppdraget seg til «Pågår».

## Implementation Notes

## Spec Change Log

## Review Triage Log

Review-runde 1 (2026-12-02): Blind Hunter, Edge Case Hunter og Verification Gap. Ingen intent_gap eller bad_spec, så ingen tilbakeløkke.

| # | Lag | Funn | Verdikt | Begrunnelse | Rute |
|---|---|---|---|---|---|
| 1 | VG, BH, EC | `send_avbryt` og «Behold oppdraget» med `fra=mine`, og «Tilbake» på eget oppdrag, går til `/mine-oppdrag` uten fane, så `standardfane` kan gi hjelper-fanen | medium | Bekreftet i `routes.py`: Ola med eget utgått oppdrag og merke i hjelper-fanen havnet i hjelper-fanen etter avbrudd, uten raden. Kari-testene fanget det ikke | patch: `_mine_lagt_ut` gir `?fane=lagt-ut` i de tre eier-målene, med testen `test_eier_kommer_tilbake_til_lagt_ut_etter_siste_merke`. Sju tester med den gamle adressen er oppdatert |
| 2 | BH | Menykroken kjører `lagt_ut_av` og `hjelper_med` på nytt på «Mine oppdrag» | low | Er riktig, men specen har valgt dette (Beslutninger: «noen flere spørringer per side, men én definisjon»). Å gjenbruke radene krever ny tilstand per forespørsel | avvist |
| 3 | BH | Parameteren `hjelperen_trakk_seg` i `merker_lagt_ut` skygger for funksjonen med samme navn | false | Ingen kode i `merker_lagt_ut` trenger funksjonen, så ingenting går galt | avvist |
| 4 | BH | Statussjekken i `_vis_detaljer` står to ganger | low | Sjekken skal bare spare spørringen, men kunne leses som en egen regel som kan gli fra `hjelperen_trakk_seg` | patch: kommentaren forklarer det |
| 5 | BH | README sier at Epic 3 er ferdig før merge | false | README følger med i PR-en som gjør Epic 3 ferdig (oppgaven i specen). Sprint-status settes til `done` ved merge | avvist |
| 6 | BH | Specen er ikke med i diffen, så dekningen av matrisen kan ikke sjekkes | false | Specen finnes. Matrisen er gått gjennom i steg 3 mot testene som kjørte | avvist |
| 7 | BH | T1 dekker ikke detaljene med «Hjelperen trakk seg» og «Velg hjelper» | low | `SIDER` manglet Noras detaljer med merket, og DoD krever nye tilstander i T1 | patch: `oppdrag-detaljer-trakk-seg` og en sjekk av «Velg hjelper» i `oppdrag-detaljer-interesserte` |
| 8 | BH | Docstringen og koden i `sorter_i_grupper` sier forskjellige ting | false | En stabil sortering på tidspunkt av input sortert etter FR-10 beholder rekkefølgen ved like tidspunkt, slik docstringen sier. Testen for like tidspunkt dekker det | avvist |
| 9 | BH | `Any` i typene, og AD-16 sitert i docstringen til `Gruppe` | low | Bare kosmetisk | avvist |
| 10 | BH | `"hjelper"` står hardkodet i `mine.html`, og ikonet i tomtilstanden er duplisert | low | Begge fantes før (3.1) og er bare kosmetiske | avvist |
| 11 | BH | `interesserte__merke` har ingen CSS-regel | false | `.merkelinje` gir avstanden. Klassen er en krok, og T1 er grønn | avvist |
| 12 | BH | To docstringer teller situasjonene ulikt («sju» og «seks») | low | Den ene teller rader i tabellen, den andre situasjoner. Bare kosmetisk | avvist |
| 13 | BH | `test_standardfanen_for_de_andre` parametriserer en fane som er lik for alle | low | Testen sjekker likevel hver bruker. Bare kosmetisk | avvist |
| 14 | BH | `?fane=HJELPER` og gjentatt `fane` er ikke testet | false | En ukjent verdi gir `standardfane`, og `?fane=x` er testet | avvist |
| 15 | EC | Kroken og ruta leser `klokke.na()` hver for seg, så tallet kan sprike ved et tidspunkt | low | Skjer bare hvis tidspunktet passeres mellom to lesinger i samme forespørsel (millisekunder). Løsningen krever nye parametre gjennom kroken | avvist |
| 16 | EC | `merker_lagt_ut(hjelperen_trakk_seg=True)` ved en annen status enn Åpen | false | Begge kallene regner verdien med `hjelperen_trakk_seg`, som krever `apen` | avvist |
| 17 | EC | `hjelper_med` filtrerer ikke bort egne oppdrag, så et oppdrag kan telles to ganger | false | `meld_interesse` avviser eget oppdrag (FR-12), og valg krever interesse. Specen nevner dette | avvist |
| 18 | EC | Påstanden «lista og tallet spriker aldri» holder ikke ved et tidspunkt | low | Samme rotårsak og vurdering som #15 | avvist |

## Design Notes

- **Gruppene.**

  ```python
  def gruppe_hjelper(situasjon: str, merker: tuple[str, ...]) -> str:
      if merker:
          return TRENGER_HANDLING
      return PAGAR if situasjon in (VENTER_PA_SVAR, DU_ER_VALGT) else FERDIGE
  ```

  `gruppe_lagt_ut` gjør det samme: med merker blir det «Trenger handling». Status `apen` eller `hjelper_valgt` gir «Pågår», og ellers blir det «Ferdige».
- **Sorteringen** bruker `(tidspunkt, opprettet, id)` i «Trenger handling» og «Pågår». I «Ferdige» brukes `(-tidspunkt, opprettet, id)`. Radene trenger `opprettet` (hentes allerede i spørringen, men står ikke i dataklassen), eller så sorteres stabilt to ganger. En stabil sortering på tidspunkt med nyeste først av en liste som allerede er sortert på `(opprettet, id)`, gir det samme.
- **Nyeste rad i `tidligere_hjelper` per oppdrag:** en korrelert subquery `select(arsak).where(oppdrag_id == Oppdrag.id).order_by(tidspunkt.desc(), id.desc()).limit(1).scalar_subquery()` i spørringen i `lagt_ut_av`. 3.4 har trolig en tilsvarende hjelper for hjelper-fanen. Bruk den hvis den finnes.
- **Standardfanen.** `lagt-ut` hvis «lagt ut» har en rad med merker, ellers `hjelper` hvis den har det, ellers `lagt-ut`.

## Verification

**Commands:**
- `uv run pytest` -- forventet: alle grønne, også invariantene fra 2.4–3.4 med det nye tallet.
- `uv run pytest -m e2e` -- forventet: T1 grønn for alle sider i `SIDER`, og klienttestene grønne.

**Manual checks (if no CLI):**
- [ ] Tastatursjekk av gruppene (overskriftsnavigering), menytallet og standardfanen. **Utsatt til story 6.1** (retro T-5).
