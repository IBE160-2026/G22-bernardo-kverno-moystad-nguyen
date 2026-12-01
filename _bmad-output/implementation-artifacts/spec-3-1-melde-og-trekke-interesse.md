---
title: 'Story 3.1: Melde og trekke interesse'
type: 'feature'
created: '2026-11-28'
status: 'done'
baseline_commit: '6b78982674f69975c9198acbc2930cdc436d969a'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-3-context.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G22-bernardo-kverno-moystad-nguyen-2026-11-07/EXPERIENCE.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G22-bernardo-kverno-moystad-nguyen-2026-11-07/DESIGN.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G22-bernardo-kverno-moystad-nguyen-2026-11-07/mockups/key-detaljer.html'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G22-bernardo-kverno-moystad-nguyen-2026-11-07/mockups/key-mine-oppdrag.html'
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G22-bernardo-kverno-moystad-nguyen-2026-11-08/ARCHITECTURE-SPINE.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** En hjelper kan se et oppdrag, men ikke si fra om at hen kan ta det (FR-12), og heller ikke ombestemme seg (FR-13). «Mine oppdrag» har bare «Oppdrag jeg har lagt ut», så hjelperen har ikke noe sted å følge oppdragene sine (FR-18). Det finnes ingen tabell for interesser. `endre_status(ikke_passert=True)` gir dessuten den misvisende «Oppdraget er endret. Last siden på nytt.» når tidspunktet bare er passert (utsatt fra 2.1).

**Approach:** Ny tabell `interesse` med unik `(oppdrag_id, bruker_id)` (migrering 0005). `meld_interesse` og `trekk_interesse` i `oppdrag/service.py` starter med en betinget `UPDATE oppdrag SET versjon = versjon + 1` med id, status `apen`, `NOT utgatt` og (ved melding) en annen eier i `WHERE`. Etterpå settes interessen inn (SAVEPOINT) eller slettes (AD-2). Endres 0 rader, skiller én felles hjelper mellom `FinnesIkke`, tidspunkt passert og `Konflikt`, og `endre_status` bruker den også. Detaljene får skjemaet «Melding til … (valgfritt)» med «Meld interesse», teksten «Du har meldt interesse. …» med «Trekk interessen», eller «Tidspunktet er passert.». «Mine oppdrag» får de to fanene (`?fane=lagt-ut|hjelper`) med antall. Hjelper-fanen viser én situasjon per oppdrag. Seed får tre interesser for Ola og tømmer `interesse` før oppdragene.

**Beslutninger (anbefalt alternativ, delegert av Heidi 2026-11-28):**
- En handling som avvises fordi tidspunktet er passert, gir feilmeldingen «Tidspunktet er passert.» uten «Last siden på nytt». Den samme teksten brukes for valg av hjelper i 3.3. Det lukker det utsatte punktet om `ikke_passert`, og teksten føres i EXPERIENCE § Meldinger.
- `tidligere_hjelper` kommer i en egen migrering i 3.4, ikke i 0005, så tabellen ikke står ubrukt og utestet.
- Specen beholdes samlet (cirka 6 300 tokens), fordi storyen er ett mål.

## Boundaries & Constraints

**Always:** Tekstene er ordrett fra EXPERIENCE.md: «Melding til {navn} (valgfritt)», teller «0 av 500 tegn», «Meld interesse», «Du har meldt interesse. Under Mine oppdrag ser du om {navn} har valgt deg.», «Trekk interessen», «Tidspunktet er passert.», «Interessen din er trukket.», «Teksten kan ha høyst 500 tegn. Nå har den 501.», fanene «Oppdrag jeg har lagt ut» og «Oppdrag jeg hjelper med», situasjonene «Venter på svar», «Tidspunktet er passert» og «Avbrutt» med skjult «Din situasjon: » foran og «.» etter, `<title>` «Mine oppdrag: Oppdrag jeg hjelper med – Nabolagshelten», og tomtilstanden «Du har ikke meldt interesse for noen oppdrag.» med lenken «Se ledige oppdrag». «Utgått» kommer bare fra `utgatt` (AD-3). Den betingede `UPDATE`-en er første skriving i transaksjonen, og sjekken av interessen (finnes eller ikke) kommer etter den (AD-2). Brudd på unik-constraint fanges med `begin_nested()` og blir `Konflikt`. «database is locked» blir `Konflikt` (`laas_gir_konflikt`). Meldingen trimmes og NFC-normaliseres før den telles (AD-10), feltet har `data-maks="500"` uten `maxlength`, og en tom melding lagres som `NULL`. Situasjonen er én ren funksjon i servicen, og malen får bare dataklasser (AD-16). Ingen skjema har gjentatte feltnavn eller feltnavn som begynner med `_` (AD-7). Ingen `ON DELETE CASCADE`: seed og tester sletter `interesse` før `oppdrag`. POST-ruter kjører `with db.begin():`, og services committer aldri (AD-17). Alt virker uten JS (AR-28). Høyst ett `autofocus` per side. Krav-ID-er står i commits og tester.

**Never:** Lista over interesserte, «Meldt før endring», merket «Oppdraget er endret etter at du meldte interesse» og «N har meldt interesse» i radene (3.2). «Velg», telefonboksen, situasjonene «Du er valgt», «Utført» og «Avbrutt» for valgt hjelper, og «Hjelper: …» (3.3). Tabellen `tidligere_hjelper`, «Du er ikke lenger valgt», «Du trakk deg» og regelen om at en fjernet hjelper ikke kan melde interesse (3.4). Gruppene, «Trenger handling» i hjelper-fanen, at standardfanen velges etter merker, og at menytallet teller hjelper-fanen (3.5). En dialog for å trekke interessen, «Trekk interessen» i radene, en GET-side for `/interesse` og `/trekk-interesse`, `versjon` som skjult felt, `skjema_id` i interesseskjemaet, endring av `utgatt`, `merker_lagt_ut`, `antall_trenger_handling`, `hent_for_visning`, `ledige_oppdrag` eller `OVERGANGER`, regler i JS, `innerHTML` og `|safe`.

## I/O & Edge-Case Matrix

Klokka står fast på tirsdag 24.11.2026 kl. 13:00 norsk tid (`FAST_KLOKKE`), og seed er lastet. Ola (0571) har interesse for «Raking av løv i hagen» (Kari, åpen), «Bære ved opp til tredje etasje» (Kari, utgått) og «Lufte hunden mens jeg er bortreist» (Kari, avbrutt), men ikke for «Mate katten i helgen» (Nora, 0571). Amir (0572) har ingen interesser og ser «Flytte sofa ned i kjelleren» (Nora Berg, 0572).

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Skjemaet | Ola, detaljene for «Mate katten i helgen» | etter blokken «Lagt ut av Nora Berg»: `<textarea name="melding" autocomplete="off" data-maks="500">` med etiketten «Melding til Nora Berg (valgfritt)», telleren «0 av 500 tegn» og «Meld interesse» (primær). Skjemaet har bare `csrf_token` og `melding` | – |
| Melde | Amir, «Flytte sofa», melding « Jeg kan komme etter jobb. » | 303 til `/oppdrag/{id}?fokus=interesse`. Én rad i `interesse` med `melding` «Jeg kan komme etter jobb.» og `opprettet` = `klokke.na()`, og `versjon` + 1. Detaljene viser «Du har meldt interesse. Under Mine oppdrag ser du om Nora Berg har valgt deg.» med fokus (`tabindex="-1"`, `autofocus`) og «Trekk interessen», ikke skjemaet | – |
| Uten melding | tom eller bare mellomrom | interessen lagres med `melding` `NULL` | – |
| For lang | 501 tegn etter trim og NFC («e» + kombinerende akutt teller som ett) | 422 på detaljene med feiloppsummeringen og feltfeilen «Teksten kan ha høyst 500 tegn. Nå har den 501.» (`aria-invalid`, `aria-describedby`). Meldingen beholdes, og `<title>` er «Feil: Flytte sofa ned i kjelleren – Nabolagshelten». Ingenting lagres. 500 tegn godtas | `RegelBrudd` |
| Eget oppdrag | Kari, POST `/oppdrag/{id}/interesse` på «Måke snø i innkjørselen» | 303 til detaljene med «Oppdraget er endret. Last siden på nytt.». Ingen rad, og `versjon` er uendret | `Konflikt` |
| Finnes fra før | Ola sender skjemaet to ganger (dobbeltklikk uten JS, to faner) | den andre gir 303 med «Oppdraget er endret. Last siden på nytt.». Én rad med den første meldingen | `Konflikt` |
| Ikke Åpen | Ola, POST `/interesse` eller `/trekk-interesse` på «Lufte hunden», et utført og et `hjelper_valgt` oppdrag | samme 404 som `/oppdrag/999999`, og ingenting endres (FR-9) | `FinnesIkke` |
| Utgått | Amir, POST `/interesse` på «Bære ved», og tidspunkt lik nå | 303 til detaljene med feilmeldingen «Tidspunktet er passert.», uten «Last siden på nytt». Ingenting endres | `Konflikt` |
| Ugyldig id | id 999999, 0 og 2³¹ | 404, og 0 og 2³¹ stoppes før databasekallet (`_sjekk_id`) | `FinnesIkke` |
| Uten CSRF / sesjon | POST uten `csrf_token` / uten sesjon | 403 / 401-siden med `melding` som skjult felt. Ingenting endres | – |
| Samtidig (AD-2) | to tråder med hver sin tilkobling, samme bruker og oppdrag | nøyaktig én rad. Den andre gir `Konflikt`. Gjelder SQLite og Postgres | `Konflikt` |
| Trekke | Ola, «Trekk interessen» på «Raking av løv i hagen» | 303 til detaljene med «Interessen din er trukket.» i fokus. Raden er slettet, `versjon` + 1, og skjemaet «Meld interesse» er tilbake, tomt | – |
| Melde på nytt | Ola melder interesse etter at han trakk den | ny rad med ny `opprettet` (FR-13) | – |
| Trekke uten interesse | Ola trykker to ganger, eller Amir poster uten interesse | `Konflikt` («Oppdraget er endret. …»). Alt rulles tilbake, også `versjon` | `Konflikt` |
| Trekke, utgått | Ola, POST `/trekk-interesse` på «Bære ved» (fra en side lastet før tidspunktet) | feilmeldingen «Tidspunktet er passert.». Interessen beholdes (FR-13) | `Konflikt` |
| Interessert, utgått | Ola, detaljene for «Bære ved» | «Tidspunktet er passert.» etter oppdragsgiverblokken, uten skjema og knapper | – |
| Annen, utgått | Amir, `/oppdrag/{id}` for «Bære ved» | det samme «Tidspunktet er passert.», uten skjema | – |
| Eier | Kari, sine egne detaljer | uendret fra 2.5: ingen interesseblokk | – |
| Fanene | Ola, `/mine-oppdrag?fane=hjelper` | etter `h1` og linja: `<nav aria-label="Mine oppdrag">` med lenkene «Oppdrag jeg har lagt ut (0)» (`?fane=lagt-ut`) og «Oppdrag jeg hjelper med (3)» (`?fane=hjelper`). Den aktive har `aria-current="page"`, og menyvalget «Mine oppdrag» har `"true"`. `<title>` følger fanen | – |
| Standardfane | `/mine-oppdrag`, `?fane=` og `?fane=x` | «Oppdrag jeg har lagt ut» med `aria-current="page"` | – |
| Situasjoner | Ola, hjelper-fanen | etter tidspunktet: «Bære ved» (lenkerad, «Tidspunktet er passert», klokkeikon), «Raking av løv i hagen» (lenkerad, «Venter på svar», timeglass) og «Lufte hunden» (ikke-lenkerad: tittel og statusmerket «Avbrutt», uten pil og tidspunkt). Alle har skjult «Din situasjon: …». Lenken har `aria-describedby` til merkelinja og tidspunktet | – |
| Tom hjelper-fane | Kari, `?fane=hjelper` | «Du har ikke meldt interesse for noen oppdrag.» og lenken «Se ledige oppdrag» til `/`, uten liste | – |
| XSS | `<script>alert(1)</script>` som melding (422) og i tittelen | står som tekst i tekstfeltet og i raden (NFR-12) | – |
| Seed | `python -m app.seed` to ganger, og `last_eksempeldata` | ingen feil på fremmednøkkelen. Olas tre interesser finnes etterpå, og andre brukeres oppdrag og interesser røres ikke | – |
| Invariant 2.3 (T-6) | Ola, oversikten og «Mate katten i helgen» | kortene og «Lagt ut av Nora Berg» med erfaring er uendret. Et oppdrag med interesse står fortsatt i oversikten | – |
| Invariant 2.4/2.5 (T-6) | Kari, `/mine-oppdrag` | seks lenkerader i samme rekkefølge, merket, snarveiene, en dialog per rad, menytallet 1 og linja. Avbrudd med `fra=mine` gir «Oppdrag jeg har lagt ut» | – |
| Invariant 2.5 (T-6) | `Konflikt` fra redigering og avbrudd, og `endre_status` uten `ikke_passert` | samme tekst med «Last siden på nytt» og samme oppførsel | `Konflikt` |
| Invariant 2.6 (T-6) | «Meld interesse» etter utløpt innlogging, så innlogging på 401-siden | interessen lagres med meldingen. Ingen `_`-felt utenom 401-siden | – |
| Invariant 2.7 (T-6) | bildet på «Mate katten i helgen» etter melding og trekking | vises fortsatt, med ny `?v=` fordi `versjon` øker | – |
| Invariant T1 (T-6) | alle sider i `SIDER` | fortsatt uten «serious» eller «critical» og uten vannrett rulling ved 320 px | – |

</frozen-after-approval>

## Code Map

- `app/oppdrag/service.py` -- `KONFLIKT` (l. 77), `TIDSPUNKTET_ER_PASSERT` (merket, l. 81), `detaljer_url` (l. 101), `utgatt`/`ikke_utgatt` (l. 106–118), `endre_status` (l. 129–170, der delen etter 0 rader er l. 166–169), mønsteret med `begin_nested` og `IntegrityError` i `opprett_oppdrag` (l. 470–479), `OppdragVisning` (l. 513), `OppdragRad` (l. 536), `hent_for_visning` (l. 549, uendret), `merker_lagt_ut`/`lagt_ut_av`/`antall_trenger_handling` (l. 771–815, uendret) og `erfaring` (l. 893). Docstringen øverst lister funksjonene.
- `app/oppdrag/models.py` -- `Oppdrag` og `Oppdragsbilde`. Docstringen beskriver tabellene. `Interesse` legges til her.
- `migrations/versions/0003_oppdrag.py`, `0004_oppdragsbilde.py` -- mønsteret: navngitte constraints, `UtcDateTime`, docstring med «Bare et tillegg …» og `down_revision`.
- `app/core/db.py` -- `NAVNEKONVENSJON` (l. 27, `uq` bruker bare første kolonne, så unik-constrainten får navnet satt eksplisitt) og `laas_gir_konflikt` (l. 99).
- `app/oppdrag/routes.py` -- `mine_oppdrag` (l. 226–249, `aktiv_meny` uten `underside`), `_SKJEMASTIER` (l. 474), `_tilbake_fra_detaljer` (l. 477, sammenligner hele adressen med spørrestrengen, så `?fokus=interesse` ville gitt «Tilbake» til siden selv), `_sjekk_id` (l. 490), `detaljer` (l. 495–536, må deles i `_vis_detaljer`, så 422 kan rendre den) og `send_avbryt` (l. 707, mønsteret for POST og kvittering).
- `app/oppdrag/templates/oppdrag/detaljer.html` -- handlingene for eier (l. 37–55) og blokken «Lagt ut av» (l. 56–61). Interesseblokken kommer etter den.
- `app/oppdrag/templates/oppdrag/mine.html` -- `h2` «Oppdrag jeg har lagt ut» (l. 27) erstattes av fanene, og raden (l. 28–50) og tomtilstanden (l. 52–58) er mønsteret for hjelper-fanen.
- `app/oppdrag/templates/oppdrag/skjema.html` -- telleren for beskrivelsen (l. 50–53: `data-maks`, `data-teller`, `data-varsel`). `skjema.js` kobler seg på alle `[data-maks][data-teller]` og virker uendret.
- `app/core/kvittering.py` -- `TEKSTER` (l. 22) og `FEILMELDINGER` (l. 30). `nokkel_for_feilmelding` avviser ukjente tekster.
- `app/core/templates/core/makroer.html` -- `meldinger` (l. 21–55) viser «Last siden på nytt» for alle feilmeldinger. `feltfeil`, `statusmerke` og `handlingsmerke` gjenbrukes.
- `app/core/render.py` -- `tilbake_url` (l. 128), `fokusmal` (l. 148) og `render` (l. 205, `underside`).
- `app/core/domene.py` -- grensene (l. 39–52) og `normaliser_tekst`/`antall_tegn` (l. 77–91).
- `app/core/static/css/app.css` -- `.tekstknapp` (l. 620), `.tomtilstand` (l. 712), `.teller` (l. 767), `.merkelinje` (l. 968), `.listerad` (l. 1168–1230) og `.handlinger` (l. 1437).
- `app/seed.py` -- `EKSEMPELOPPDRAG` (l. 104–148), `legg_inn_eksempeloppdrag` (l. 248), `bytt_ut_eksempeloppdrag` (l. 304–314, sletter bildene først) og `last_eksempeldata` (l. 317, tømmer alle tabellene i `Base.metadata` baklengs, så `interesse` kommer med av seg selv).
- `tests/conftest.py` -- docstringen (l. 11) lover `lag_interesse` i 3.1. `lag_oppdrag` (l. 194) og `lag_bilde` (l. 228) er mønsteret.
- `tests/oppdrag/test_mine_oppdrag.py` -- `test_tom_viser_h2_og_tomtilstanden` (l. 213) og `test_menyen_og_siderammen_med_tallet` (l. 360, «fanene finnes ikke ennå») må endres.
- `tests/oppdrag/test_status.py` (l. 79, `test_passert_tidspunkt_gir_konflikt`), `test_samtidighet.py` (fixturen sletter oppdraget i `finally`), `tests/core/test_migrering.py` (l. 76, l. 259), `tests/core/test_arkitektur.py` (l. 191–225, `_`-felt), `tests/profil/test_profil.py` (l. 129, alle GET-ruter) og `tests/test_seed_og_admin.py`.
- `tests/e2e/test_t1.py` -- `SIDER` (l. 425), `mine_oppdrag` (l. 125) og `oppdrag_detaljer_andre` (l. 118, Ola på «Mate katten i helgen», som nå viser skjemaet). `tests/e2e/test_klientatferd.py`.
- `README.md` -- l. 49 og l. 67–89 (seed og hva testbrukerne kan prøve).

## Tasks & Acceptance

**Execution:**
- [x] `migrations/versions/0005_interesse.py` (ny), `app/oppdrag/models.py` -- tabellen `interesse`: `id` (PK), `oppdrag_id` (FK `oppdrag.id`), `bruker_id` (FK `bruker.id`), `melding` `String(500)` NULL, `opprettet` `UtcDateTime` NOT NULL, `UniqueConstraint("oppdrag_id", "bruker_id", name="uq_interesse_oppdrag_id_bruker_id")` og `ix_interesse_bruker_id`. Ingen CASCADE. Bare et tillegg, så en tilbakerulling av koden er trygg -- FR-12, AD-1, AD-2, AD-13
- [x] `app/core/domene.py` -- `MELDING_MAKS = 500` -- FR-12, AD-10
- [x] `app/core/kvittering.py`, `app/core/templates/core/makroer.html` -- kvitteringen `interesse_trukket` og feilmeldingen `passert` («Tidspunktet er passert.»). «Last siden på nytt» vises bare for `konflikt` -- FR-13, §4.0, EXPERIENCE § Meldinger
- [x] `app/oppdrag/service.py` -- `_avvis(db, oppdrag_id, *, na, ...)`: lesingen etter 0 rader, med `FinnesIkke` (finnes ikke, eller ikke Åpen og brukeren er ikke part, FR-9), feilmeldingen om passert tidspunkt (status `apen` og `utgatt`) eller `Konflikt(KONFLIKT)`. `endre_status` bruker den, og oppførselen er ellers uendret. `meld_interesse(db, id, *, bruker_id, melding)`, `trekk_interesse(db, id, *, bruker_id)` (se Design Notes), `har_interesse`, `interessevalg(oppdrag, har_interesse, *, na) -> "meld" | "meldt" | "passert" | None`, `HjelperRad(id, tittel, status, tidspunkt, situasjon, lenke)`, `situasjon_hjelper(status, tidspunkt, valgt_hjelper_id, bruker_id, *, na)` og `hjelper_med(db, bruker_id)`, sortert som `lagt_ut_av`. Docstringen oppdateres -- FR-8, FR-12, FR-13, FR-18, NFR-5, AD-2, AD-3
- [x] `app/oppdrag/routes.py` -- `POST /oppdrag/{id:int}/interesse` (`oppdrag.meld_interesse`): 303 til `?fokus=interesse`, og ved `RegelBrudd` 422 med `_vis_detaljer`. `POST /oppdrag/{id:int}/trekk-interesse` (`oppdrag.trekk_interesse`): 303 med `interesse_trukket`. `detaljer` godtar bare `fokus=interesse` og gir `interessevalg`, `oppdragsgiver` og `melding_maks` til malen. `_tilbake_fra_detaljer` regner en adresse med samme sti som siden selv, og `_SKJEMASTIER` får de to nye stiene. `mine_oppdrag` leser `fane` (`lagt-ut` | `hjelper`, alt annet gir `lagt-ut`), gir begge antallene, radene for aktiv fane og tittelen, med `underside=True`. Docstringen oppdateres -- FR-12, FR-13, FR-18, UX-DR23, AR-28
- [x] `app/oppdrag/templates/oppdrag/detaljer.html` -- interesseblokken etter «Lagt ut av»: skjemaet (`novalidate`, `feltfeil`, teller med `data-varsel`), teksten med «Trekk interessen» som `<button class="tekstknapp">` i et eget POST-skjema, eller «Tidspunktet er passert.» -- FR-12, FR-13, UX-DR25
- [x] `app/oppdrag/templates/oppdrag/mine.html` -- fanene etter `meldinger()`, som `<nav class="faner" aria-label="Mine oppdrag">` med lenker. Hjelper-fanen har lenkerader og ikke-lenkerader med situasjonen (`<span class="situasjon">` med ikon og skjult tekst), og tomtilstanden. Kommentaren øverst oppdateres -- FR-18, UX-DR10, UX-DR23
- [x] `app/core/static/css/app.css` -- `.faner` etter DESIGN.md § tabs (like brede, minst 48 px, teksten brytes, aktiv fet med 4 px `--color-primary` under, inaktiv med 1 px `--color-border`, kant i forced-colors), `.situasjon` (fet `ink` med ikon, uten flate), og avstand rundt interesseblokken. Ingen vannrett rulling ved 320 px -- UX-DR23, NFR-6, NFR-7
- [x] `app/seed.py` -- `EKSEMPELINTERESSER` (Olas tre, med melding på «Raking av løv i hagen» og `opprettet` mellom utleggingen og tidspunktet), lagt inn etter oppdragene. `bytt_ut_eksempeloppdrag` sletter `interesse` for testbrukernes oppdrag før oppdragene. Docstringen oppdateres -- NFR-2, AD-1
- [x] `README.md`, `EXPERIENCE.md`, `deferred-work.md` -- README: Olas interesser, at Amir kan melde interesse på «Flytte sofa ned i kjelleren», og at oppdrag laget for hånd på testkontoene forsvinner ved ny seed. EXPERIENCE: «Trekk interessen» som `button-text` (`<button>`) i tabellen over detaljene, raden «Annen innlogget | Åpen, passert», teksten «Tidspunktet er passert.», og raden for fokus etter «Meld interesse». De to utsatte punktene (`ikke_passert` og seed) får `resolution` -- planleggingsdokumentene holdes oppdatert
- [x] `tests/conftest.py`, `tests/oppdrag/test_interesse_regler.py` (ny), `test_interesse.py` (ny), `test_status.py`, `test_mine_oppdrag.py`, `tests/core/test_migrering.py`, `tests/test_seed_og_admin.py` -- `lag_interesse`. Servicetester av `meld_interesse`, `trekk_interesse`, `_avvis`, `interessevalg` og `situasjon_hjelper` (alle fire radene for «Har interesse» og `sett_na` på begge sider av tidspunktet). HTTP-tester for hver rad i matrisen, med og uten CSRF. Feilmeldingen om passert i `endre_status`. En test av hvert `<form>` på detaljene og «Mine oppdrag» (unike navn, ingen `_`). Ingen personopplysninger i hjelper-fanen. Tabellen og unik-constrainten. Seed to ganger. De to testene fra 2.4 får fanene -- FR-8, FR-12, FR-13, FR-18, NFR-5, NFR-12, AD-2, AD-3, AD-7, AD-16
- [x] `tests/oppdrag/test_samtidighet.py` -- to tråder melder interesse for samme bruker og oppdrag: nøyaktig én rad, og den andre gir `Konflikt`. `finally` sletter `interesse` før oppdraget -- AD-2, §4.0
- [x] `tests/e2e/test_t1.py`, `tests/e2e/test_klientatferd.py` -- `SIDER`: `meld-interesse-feil`, `har-meldt-interesse`, `interesse-passert`, `interesse-trukket`, `mine-oppdrag-hjelper` og `mine-oppdrag-hjelper-tom` (skjemaet dekkes av `oppdrag-detaljer-andre`). Klienttester: telleren i «Melding til …», fokus på teksten etter «Meld interesse» og på kvitteringen etter «Trekk interessen», begge uten JS, `aria-disabled` under sending, og fanene med tastatur og tilbakeknappen -- NFR-6, NFR-7, SM-5, UX-DR23

**Acceptance Criteria:**
- Gitt Amir med seed, når han åpner «Flytte sofa ned i kjelleren» fra oversikten, skriver en melding og velger «Meld interesse», så står «Du har meldt interesse. Under Mine oppdrag ser du om Nora Berg har valgt deg.» med fokus. Under «Mine oppdrag» står «Oppdrag jeg hjelper med (1)» med raden «Venter på svar». Etter «Trekk interessen» står «Interessen din er trukket.», og fanen viser «(0)» og tomtilstanden.
- Gitt en skjermleser på hjelper-fanen, når fokus kommer til fanen, så leses «Oppdrag jeg hjelper med (3)», gjeldende side. Når fokus kommer til raden «Raking av løv i hagen», leses tittelen og så «Status: Åpen. Din situasjon: Venter på svar.» og tidspunktet.
- Gitt `uv run pytest` lokalt og jobben `test-postgres` i CI, når testen med to samtidige meldinger kjøres, så finnes nøyaktig én interesse i begge databasene.

## Implementation Notes

## Spec Change Log

## Review Triage Log

Runde 1 (2026-12-01). EC = Edge Case Hunter, BH = Blind Hunter, VG = Verification Gap.

| # | Kilde | Funn | Vurdering | Rute |
|---|-------|------|-----------|------|
| 1 | BH, VG-1, VG-annet | «Tilbake» etter et nytt forsøk etter 422 eller innlogging på 401-siden (Referer `/oppdrag/{id}/interesse`) går til «Mine oppdrag» for en som ikke er eier, ikke til oversikten, og stiene er ikke testet | low: `_SKJEMASTIER` gir alltid `oppdrag.mine`. Design Notes sier at det faller tilbake til oversikten. Rettingen er direkte | patch |
| 2 | VG-2, BH | «Ikke valgt» (ikke-lenkerad med synlig situasjon) bygges aldri av `hjelper_med` i en test | low: gap, verifisert av VG. Regelen om at raden ikke er en lenke (FR-9) er ikke låst før 3.3 gjør den mulig | patch |
| 3 | EC, BH, VG-annet | `situasjon_hjelper` gir `ValueError` når brukeren er valgt hjelper, og `mine_oppdrag` kaller `hjelper_med` for begge faner, så det kan bli 500 | false nå: ingen rute og ingen seed lager interesse der brukeren er valgt hjelper (`valgt_hjelper_id` settes bare på utførte seed-oppdrag uten interesse). Story 3.3 legger til radene i samme epic-kjøring | reject |
| 4 | EC | Kappløp i 422-grenen: tidspunktet passerer mellom sjekken og den nye lesingen | low: et vindu på millisekunder, og rettingen gir nye grener | reject |
| 5 | EC | Slettet oppdragsgiver med åpent oppdrag viser «Melding til Slettet bruker» | false: ingen kode setter `slettet_tidspunkt` før 4.5, og FR-4 sletter da egne åpne oppdrag | reject |
| 6 | EC | `_avvis` gir PASSERT i `endre_status` med `ikke_passert` og `fra` uten `apen` | false: ingen kaller `endre_status` med `ikke_passert=True` i dag. Velg hjelper (3.3) går fra `apen` | reject |
| 7 | EC | Eier som poster «Meld interesse» på eget passert oppdrag får PASSERT, ikke KONFLIKT | low: rekkefølgen følger Design Notes for `_avvis`, og eieren ser aldri skjemaet | reject |
| 8 | EC, BH | Begge listene bygges ved hver lasting, men bare antallet brukes for den inaktive fanen | low: noen få rader per bruker. En COUNT-spørring gir mer kode | reject |
| 9 | BH | «Tilbake» etter melde/trekke husker ikke at brukeren kom fra hjelper-fanen | low: følger Design Notes (fallback til oversikten). Rettingen trenger en ny parameter (`fra`) | reject |
| 10 | BH | Linja «N oppdrag trenger at du gjør noe.» står også over hjelper-fanen | low: linja forklarer menytallet, som gjelder hele siden. 3.5 endrer tellingen | reject |
| 11 | BH | Interessert bruker får 404 på en utdatert handling når oppdraget er avbrutt | false som feil: matriseraden «Ikke Åpen» krever 404 (FR-9). Rettingen ville endret specen | reject |
| 12 | BH | «Tidspunktet er passert.» står både i `service.PASSERT` og i `FEILMELDINGER` | false: HTTP-testene for passert går gjennom `nokkel_for_feilmelding`, så hvis tekstene glir fra hverandre feiler testene. Samme mønster som `KONFLIKT` | reject |
| 13 | BH | Ingen samtidighetstest for avbrudd mot melding, eller melding mot trekking | low: begge starter med en betinget `UPDATE` av samme rad, så de serialiseres. Specen krever én test | reject |
| 14 | BH | FK fra `interesse` til `oppdrag` uten CASCADE gjør at sletting av oppdrag i 4.5 feiler hvis interessene ikke slettes først | medium, fremtidig: gjelder 4.5, ikke denne storyen | defer |
| 15 | BH | Planleggingsdokumentene er ikke oppdatert (sprint-status, specen mangler i diffen) | false: specen ble holdt utenfor diffen med vilje, og sprint-status oppdateres i steg 5 | reject |
| 16 | BH | `.situasjon` bruker `6px` og `0.1em`, og `.faner__fane` mangler hover og egen `:focus-visible` | low: den globale `:focus-visible` (app.css l. 185) gjelder fanene. Resten er utseende | reject |
| 17 | BH | Ingen test av at GET på `/interesse` og `/trekk-interesse` ikke gir 200 | low: ingen GET-rute er registrert, og rettingen er bare en ekstra test | reject |

## Design Notes

- **Melde (AD-2).** Valideringen først. Ved feil i meldingen sjekkes de samme vilkårene uten å skrive, så 404 og `Konflikt` går foran 422, som i `rediger_oppdrag`. `na` leses én gang og brukes både i `UPDATE`-en og i `_avvis`:

  ```python
  rad = db.execute(update(Oppdrag).where(
      Oppdrag.id == id, Oppdrag.status == "apen",
      Oppdrag.oppdragsgiver_id != bruker_id, ikke_utgatt(na))
      .values(versjon=Oppdrag.versjon + 1))
  if rad.rowcount != 1:
      raise _avvis(db, id, bruker_id=bruker_id, na=na)
  try:
      with db.begin_nested():
          db.add(Interesse(...)); db.flush()
  except IntegrityError:
      raise Konflikt(KONFLIKT, detaljer_url(id)) from None
  ```

  `trekk_interesse` har den samme `UPDATE`-en uten eiervilkåret, og så `DELETE … WHERE oppdrag_id, bruker_id`. 0 slettede rader gir `Konflikt`, og ruta ruller tilbake `versjon`.
- **`_avvis`** gir `FinnesIkke` når raden mangler, eller når status ikke er `apen` og brukeren verken er eier eller valgt hjelper (FR-9). En 303 til detaljer brukeren ikke kan se, ville gitt 404 og latt feilmeldingscookien ligge igjen. Er status `apen` og tidspunktet passert, gir den feilmeldingen om passert tidspunkt («Tidspunktet er passert.»). Ellers gir den `Konflikt(KONFLIKT)`. Det gjelder også eget oppdrag og en interesse som finnes fra før, som etter konvensjonen for handlinger uten felt og etter UJ-1 («bare første teller», som triage #3 i 2.5).
- **«Trekk interessen» (punkt 1 fra epic-konteksten).** Handlingen er en POST, så den er `<button type="submit" class="tekstknapp">` i et eget skjema og ser ut som en lenke. Det er det EXPERIENCE § button-text sier, og `.tekstknapp` brukes allerede på `<button>` i dialogene. «(lenke)» i tabellen over detaljene og «lenken» i epics.md gjelder utseendet. EXPERIENCE-tabellen rettes, så kildene ikke motsier hverandre.
- **Fokus etter «Meld interesse».** EXPERIENCE gir ingen kvittering, og knappen erstattes av teksten. 303 går derfor til `?fokus=interesse` (hvitlistet, som `?fokus=tidspunkt` i 2.5), og teksten får `tabindex="-1"` og `autofocus`. Uten interesse ignoreres parameteren. «Tilbake» regner adressen med samme sti som siden selv og faller tilbake til oversikten.
- **Navnet** i «Melding til …» og «… om … har valgt deg.» er `OffentligBruker.visningsnavn` (fullt navn), som i «Lagt ut av Nora Berg» (2.3).
- **Annen bruker på et utgått oppdrag.** EXPERIENCE-tabellen har ikke raden. FR-8 avviser nye interesser, og oppdraget kan nås med en lenke. Derfor vises det samme «Tidspunktet er passert.» uten skjema, og raden føres inn i EXPERIENCE.
- **Utsatt punkt `ikke_passert` (punkt 2).** `_avvis` gjør skillet ett sted, og `endre_status` bruker den, så 3.3 får riktig tekst uten ny kode. Testen i `test_status.py` sjekker også teksten.
- **Feltnavn (punkt 3, AD-7).** Interesseskjemaet har `csrf_token` og `melding`, og «Trekk interessen» bare `csrf_token`. Dialogene for avbrudd er uendret (`fra` bare i «Mine oppdrag»). En ny test går gjennom hvert `<form>` på disse sidene og sjekker at navnene er unike og ikke begynner med `_`, så regelen også holder i 3.3–3.5.
- **Bare `interesse` i 0005.** Epic-konteksten sier én migrering for `interesse` og `tidligere_hjelper`. 3.1 skriver ikke `tidligere_hjelper`, så tabellen ville stått uten skriver og test til 3.4. 3.4 legger den til i 0006 og legger fjernet-sjekken (FR-12) inn i `meld_interesse`, etter `UPDATE`-en. Migreringer bare legger til, så to er like trygge som én.
- **Situasjonen.** `situasjon_hjelper` dekker de fire radene for «Har interesse» i FR-18, også «Ikke valgt», så hver rad fra `interesse` får nøyaktig én situasjon. «Ikke valgt» kan ikke oppstå i appen før 3.3, så den testes bare i servicen nå. `valgt_hjelper_id == bruker_id` gir `ValueError` til 3.3 legger til radene for valgt hjelper. «Avbrutt» er lik statusen, så bare statusmerket synes, og «Din situasjon: Avbrutt.» står som skjult tekst (EXPERIENCE § situation-label og AC). «Tidspunktet er passert» har ikke noe ikon i mockupen og får klokkeikonet.
- **Uten grupper og merker i hjelper-fanen.** Radene sorteres som `lagt_ut_av` til 3.5 lager gruppene. Hjelper-fanen har ingen merker før 3.2, så regelen om standardfane gir alltid «Oppdrag jeg har lagt ut», og 3.5 kobler den til merkene. Fanene har ingen `h2`, fordi gruppene blir `h2` i 3.5.
- **`versjon` og bildet.** Melde og trekke øker `versjon` (AD-2), og `bildeversjon` bygger på den, så bildet får ny `?v=` og lastes på nytt. Det koster en ekstra nedlasting og ingenting annet.
- **Seed.** Olas tre interesser gir alle tre situasjonene i 3.1. Amir og «Mate katten i helgen» har ingen interesser, så sidene i T1 fra Epic 2 og UJ-2 (Amir melder interesse) virker som før. Interesser fra flere og «Meldt før endring» kommer i 3.2.

## Verification

**Commands:**
- `uv run pytest` -- forventet: alle tester er grønne, også `test_arkitektur.py` (rutenavnene `oppdrag.meld_interesse` og `oppdrag.trekk_interesse`, ingen `_`-felt), FR-3-testen (401 for de to nye POST-rutene), `test_modellene_og_migreringene_stemmer`, de nye testene for interesse, faner og samtidighet (SQLite), og invariantene fra 2.3–2.7. Postgres-varianten kjøres av jobben `test-postgres` i CI.
- `uv run pytest -m e2e` -- forventet: T1 er grønn for alle sider i `SIDER` ved 360 og 1280 px og uten vannrett rulling ved 320 px. Klienttestene er grønne, også de fra 1.5 og 2.2–2.7.

**Manual checks (if no CLI):**
- [ ] Tastatursjekk av «Meld interesse» med teller og feil, fokus etter melding, «Trekk interessen», fanene og hjelper-fanen, med og uten JS, i cirka fem minutter (DoD, T2). **Utsatt til story 6.1** (retro T-5): den autonome kjøringen har ingen manuell tester, og T1 og klienttestene dekker de automatiske kravene. Storyen kan settes `done` med denne utsettelsen.
