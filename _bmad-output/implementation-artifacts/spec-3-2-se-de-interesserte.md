---
title: 'Story 3.2: Se de interesserte'
type: 'feature'
created: '2026-12-01'
status: 'done'
baseline_commit: '0f26b525420fbd371068cb83f2f32defd298fdab'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-3-context.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G22-bernardo-kverno-moystad-nguyen-2026-11-07/EXPERIENCE.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G22-bernardo-kverno-moystad-nguyen-2026-11-07/mockups/key-detaljer.html'
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G22-bernardo-kverno-moystad-nguyen-2026-11-08/ARCHITECTURE-SPINE.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Oppdragsgiveren ser ikke hvem som har meldt interesse (FR-14). Hen kan derfor ikke vurdere dem, og i 3.3 kan hen ikke velge en av dem. «Oppdrag jeg har lagt ut» viser ikke hvor mange som er interessert (FR-18). Ingen ser heller at en interesse ble meldt før oppdragsgiveren endret tidspunkt, godtgjørelse eller postnummer (FR-6).

**Approach:** På eget oppdrag med status Åpen får oppdragsgiveren en seksjon i detaljene, som erstatter oppdragsgiverblokken (den ser ikke oppdragsgiveren selv):
- Overskriften er `h2` «N har meldt interesse».
- Under den står én ikke-lenkerad per interessert, eldste først. Raden har navnet som `h3`, erfaringen, meldingen i «…», eventuelt «Meldt før endring», og «Se profil».
- Uten interesserte står tomtilstanden «Ingen har meldt interesse ennå. Oppdraget vises for alle som ser på {sted}.».

Lista kommer fra `interesserte(db, oppdrag_id, *, eier_id)` i servicen. Den henter navn med en ny `hent_offentlige_brukere` og erfaring med `erfaring` i faste spørringer, og gir bare dataklasser.

«Meldt før endring» er én ren funksjon `meldt_for_endring(opprettet, vesentlig_endret)` (AD-3). Den samme funksjonen gir merket «Oppdraget er endret etter at du meldte interesse» til den interesserte i hjelper-fanen og i detaljene, men bare når situasjonen er «Venter på svar».

Radene i «Oppdrag jeg har lagt ut» får «N har meldt interesse» eller «Ingen har meldt interesse ennå» når status er Åpen. Seed får to oppdrag med flere interesserte og én interesse meldt før en endring.

**Beslutninger (anbefalt alternativ, delegert av Heidi 2026-11-28):**
- Lista vises for status Åpen, også når tidspunktet er passert. EXPERIENCE sier at lista vises da også, og «Velg …» kommer i 3.3. Ved Hjelper valgt, Utført og Avbrutt vises ingen liste (telefonboksen kommer i 3.3).
- «Meldt før endring» er en nøytral merkelapp (fet `ink` med ikon, uten flate, som `.situasjon`). Det er ikke noe oppdragsgiveren må gjøre, så det er ikke et handlingsmerke med «Må gjøres:». «Oppdraget er endret etter at du meldte interesse» står i merkelista i FR-18, og bruker `handlingsmerke`.
- Merket hos den interesserte telles ikke i menyen før 3.5, som samler merkene og teller begge fanene.
- Seed: Nora (20 timer siden, med melding) og Jonas (3 timer siden, uten melding) har interesse for «Måke snø i innkjørselen». «Raking av løv i hagen» får `vesentlig_endret` 12 timer før innlastingen. Olas interesse (24 timer) er da meldt før endringen, og Jonas melder interesse 6 timer før innlastingen, etter endringen. Amir får ingen interesser, så UJ-2 og testene fra 3.1 for Amir står seg.
- Specen beholdes samlet, fordi storyen er ett mål.

## Boundaries & Constraints

**Always:** Tekstene er ordrett fra EXPERIENCE.md:
- «{N} har meldt interesse» (også «1 har meldt interesse»)
- «Ingen har meldt interesse ennå. Oppdraget vises for alle som ser på {postnummer poststed}.» i detaljene
- «Ingen har meldt interesse ennå» i raden i «Mine oppdrag»
- erfaringen som «{fullførte} · {vurdering}» med `fullforte_tekst` og `vurdering_tekst`, for eksempel «1 fullført oppdrag · Ingen vurderinger ennå»
- «Meldt før endring»
- «Oppdraget er endret etter at du meldte interesse», aldri forkortet
- «Se profil»

Lista er sortert på `interesse.opprettet` og så `interesse.id`. «Meldt før endring» betyr at `vesentlig_endret` ikke er `NULL` og at `interesse.opprettet < oppdrag.vesentlig_endret`. Lista hentes bare med `eier_id` lik oppdragsgiveren, i en spørring der det står i `WHERE`, så andre aldri får radene (FR-9, FR-14). Malen får `Interessert(bruker: OffentligBruker, erfaring: Erfaring, melding: str | None, meldt_for_endring: bool)` og aldri `Bruker` (AD-16). Henting av navn og erfaring tar et fast antall spørringer uansett hvor mange som er interessert. Meldingen vises som tekst (NFR-12). «Se profil» lenker til `profil.vis` og har `aria-describedby` til navnet (`h3` med id), så navnet er unikt (UX-DR7). Raden har ingen pil og ingen lenke rundt (UX-DR9). Seksjonen er `<section aria-labelledby>` med `h2`. En slettet interessert vises som «Slettet bruker» uten erfaring og uten «Se profil» (AD-8, som `brukerkort`). Ingen skjema endres, så AD-7 står som før. Høyst ett `autofocus` per side. Alt virker uten JS. Krav-ID-er står i commits og tester.

**Never:**
- Fra 3.3: «Velg …», dialogen, «Velg et nytt tidspunkt for å kunne velge hjelper.», telefonboksen og «Hjelper: …».
- Fra 3.5: merket «Velg hjelper» i detaljer og rader, gruppene, standardfanen etter merker, og at menytallet teller det nye merket.
- Ingen egen rute eller GET-side for lista, og ingen ny tabell eller migrering.
- Ingen endring av `endre_status`, `meld_interesse`, `trekk_interesse`, `_avvis`, `OVERGANGER`, `antall_trenger_handling` eller `merker_lagt_ut`.
- Ingen `|safe`, ingen `innerHTML` og ingen regler i JS.

## I/O & Edge-Case Matrix

Klokka står fast på `FAST_KLOKKE` (tirsdag 24.11.2026 kl. 13:00 norsk tid), og seed er lastet. Kari eier «Måke snø i innkjørselen» (Nora og Jonas er interessert), «Raking av løv i hagen» (Ola før endringen, Jonas etter), «Hjelp med nytt nettbrett» (ingen), «Bære ved opp til tredje etasje» (utgått, Ola) og «Lufte hunden» (avbrutt, Ola).

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Lista | Kari, detaljene for «Måke snø» | etter handlingene: `<section aria-labelledby>` med `h2` «2 har meldt interesse». Raden for Nora står først: `h3` «Nora Berg», «1 fullført oppdrag · Ingen vurderinger ennå», meldingen i «…» og «Se profil» (`aria-describedby` til `h3`-en). Så Jonas: «Jonas Dahl», «Ingen fullførte oppdrag ennå · Ingen vurderinger ennå», uten meldingslinje | – |
| Før endring | Kari, «Raking av løv» | Ola først med «Meldt før endring», så Jonas uten | – |
| Lik tid | `opprettet` lik `vesentlig_endret` | ikke «Meldt før endring» (streng `<`) | – |
| Aldri endret | `vesentlig_endret` er `NULL` | ingen rad har merket | – |
| Tom | Kari, «Hjelp med nytt nettbrett» | ingen `h2` («0 har meldt interesse» finnes ikke i EXPERIENCE). Tomtilstanden (`.tomtilstand`) «Ingen har meldt interesse ennå. Oppdraget vises for alle som ser på 0571 Oslo.», uten liste | – |
| Passert | Kari, «Bære ved» | lista med Ola, «1 har meldt interesse», og merket og snarveiene fra 2.5 som før | – |
| Ikke Åpen | Kari, «Lufte hunden» (avbrutt) og et utført oppdrag | ingen seksjon | – |
| Andre | Ola på «Raking av løv», Amir på «Måke snø» | ingen seksjon og ingen andres navn eller meldinger i HTML-en. Interesseblokken fra 3.1 står som før | – |
| Service | `interesserte(db, id, eier_id=annen)` | tom liste, og ingen rader lekker (FR-14) | – |
| XSS | melding `<script>alert(1)</script>` | escapet tekst i raden (NFR-12) | – |
| Slettet interessert | `slettet_tidspunkt` satt på en interessert (i test) | «Slettet bruker», uten erfaring og «Se profil». Meldingen står | – |
| Spørringer | 1 og 5 interesserte | samme antall SQL-setninger | – |
| Rader | Kari, `/mine-oppdrag` | «Måke snø» og «Raking av løv»: «2 har meldt interesse». «Bære ved»: «1 har meldt interesse». «Hjelp med nytt nettbrett»: «Ingen har meldt interesse ennå». Avbrutt og Utført: ingen linje. Linja står etter tidspunktet, og lenken har `aria-describedby` også til den | – |
| Interessert, endret | Ola, hjelper-fanen | «Raking av løv» har situasjonen «Venter på svar» og merket «Oppdraget er endret etter at du meldte interesse» (skjult «Må gjøres: »). «Bære ved» (passert) og «Lufte hunden» (avbrutt) har ikke merket, selv om de endres | – |
| Interessert, detaljer | Ola, «Raking av løv» | «Du har meldt interesse. …», så merket og så «Trekk interessen» | – |
| Etter trekk og ny melding | Ola trekker og melder på nytt på «Raking av løv» | merket er borte, fordi ny `opprettet` er etter `vesentlig_endret` (FR-13) | – |
| Personopplysninger | Kari, detaljene for «Måke snø» og `/mine-oppdrag` | ingen telefonnumre, e-postadresser eller fødselsdatoer i HTML-en | – |
| Seed | `python -m app.seed` to ganger, og `last_eksempeldata` | ingen FK-feil. Interessene og `vesentlig_endret` som over. Olas tre interesser og Amir uten interesser står som i 3.1 | – |
| Invariant 3.1 (T-6) | interesseblokken, hjelper-fanen med tre rader for Ola, fanene og «Tidspunktet er passert.» | uendret | – |
| Invariant 2.4/2.5 (T-6) | Kari, `/mine-oppdrag` | samme rader i samme rekkefølge, merket «Tidspunktet er passert», snarveiene, dialogene, menytallet 1 og linja | – |
| Invariant T1 (T-6) | alle sider i `SIDER` | ingen «serious» eller «critical», og ingen vannrett rulling ved 320 px | – |

</frozen-after-approval>

## Code Map

- `app/oppdrag/service.py`:
  - `OppdragVisning` og `hent_for_visning` (l. 691–760)
  - `OppdragRad` og `lagt_ut_av` (l. 714, 961), som får antallet interesserte
  - `HjelperRad`, `situasjon_hjelper`, `hjelper_med` og `VENTER_PA_SVAR`, der `hjelper_med` må hente `Interesse.opprettet` og `Oppdrag.vesentlig_endret`
  - `har_interesse` og `interessevalg`
  - `erfaring(db, bruker_ids)` (l. 1163), som henter alle i én spørring
  - Docstringen øverst lister funksjonene.
- `app/identity/service.py`:
  - `OffentligBruker` (l. 446), `visningsnavn` og `hent_offentlig_bruker` (l. 467), som er mønsteret for `hent_offentlige_brukere(db, ider) -> dict[int, OffentligBruker]` i én spørring
  - `poststed`
- `app/core/domene.py` -- `Erfaring`, `fullforte_tekst`, `vurdering_tekst`, `INGEN_FULLFORTE` og `INGEN_VURDERINGER`. Jinja-filtrene `fullforte` og `vurdering` finnes.
- `app/oppdrag/routes.py`:
  - `_vis_detaljer`: henter `oppdragsgiver` bare for andre enn eieren, så eieren får `interesserte` her
  - `mine_oppdrag`
- `app/oppdrag/templates/oppdrag/detaljer.html` -- handlingene for eieren og «Lagt ut av …». Lista kommer etter handlingene for eieren, der oppdragsgiverblokken står for andre. Interesseblokken fra 3.1 («meldt») får merket mellom teksten og «Trekk interessen».
- `app/oppdrag/templates/oppdrag/mine.html` -- lenkeraden i «lagt ut» (`listerad__fakta` med tidspunktet) og hjelper-raden (`merkelinje` med `statusmerke` og `situasjonsmerke`).
- `app/core/templates/core/makroer.html` -- `brukerkort(bruker, erfaring, lenke=True)` (l. 183) kan få et valgfritt `beskrevet_av` til «Se profil». `handlingsmerke` og `situasjonsmerke`.
- `app/core/static/css/app.css` -- `.listerad` (ikke-lenkerad uten pil), `.situasjon`, `.tomtilstand`, `.handlingsmerke` og `.merkelinje`.
- `app/seed.py` -- `EKSEMPELOPPDRAG`, `Eksempelinteresse` (`dager_siden`, som kan bli timer) og `legg_inn_eksempeloppdrag` (l. 276–340). `vesentlig_endret` settes på oppdraget etter innsettingen. Docstringen og README beskriver interessene.
- `tests/conftest.py` -- `lag_interesse(oppdrag, bruker=..., melding=..., opprettet=...)` og `lag_oppdrag`.
- Testene som må tåle den nye seeden:
  - `tests/oppdrag/test_interesse.py` og `test_interesse_regler.py`, for eksempel `test_eier_ser_ingen_interesseblokk` og `test_ikke_valgt_i_hjelper_fanen` på «Måke snø»
  - `test_mine_oppdrag.py` (radene, `test_ingen_personopplysninger`)
  - `tests/test_seed_og_admin.py`
- `tests/e2e/test_t1.py` -- `SIDER` (l. 494), `oppdrag_detaljer` (Kari publiserer et nytt oppdrag uten interesserte) og `mine_oppdrag_hjelper`.

## Tasks & Acceptance

**Execution:**
- [x] `app/identity/service.py` -- `hent_offentlige_brukere(db, ider)`: én spørring som gir `OffentligBruker` med samme regler for slettet som `hent_offentlig_bruker` -- FR-14, AD-8, AD-16
- [x] `app/oppdrag/service.py`:
  - `meldt_for_endring(opprettet, vesentlig_endret) -> bool` (ren funksjon)
  - `Interessert` og `interesserte(db, oppdrag_id, *, eier_id)`, med eldste først og et fast antall spørringer
  - `antall_interesserte` i `OppdragRad` (`int | None`, `None` når status ikke er `apen`), fra én gruppert spørring i `lagt_ut_av`
  - `HjelperRad.merker` med «Oppdraget er endret etter at du meldte interesse» (konstant `ENDRET_ETTER_INTERESSE`) bare når situasjonen er «Venter på svar» og `meldt_for_endring`
  - `interessen_er_endret(db, oppdrag_id, bruker_id) -> bool` til detaljene
  - Docstringen oppdateres

  -- FR-6, FR-14, FR-18, AD-3, AD-16
- [x] `app/oppdrag/routes.py`:
  - `_vis_detaljer` gir `interesserte` til eieren når status er `apen`, ellers ingenting, og `interessen_endret` til den interesserte
  - `mine_oppdrag` er uendret utover det `lagt_ut_av` gir

  -- FR-14, FR-9
- [x] `app/oppdrag/templates/oppdrag/detaljer.html`, `app/core/templates/core/makroer.html` -- seksjonen med lista og tomtilstanden etter handlingene for eieren. Merket i «meldt»-blokken. `brukerkort` får `beskrevet_av`. Kommentaren øverst oppdateres -- FR-6, FR-14, UX-DR7, UX-DR9, UX-DR21
- [x] `app/oppdrag/templates/oppdrag/mine.html` -- linja med antall etter tidspunktet med person-ikon og id i `aria-describedby`. `handlingsmerke` for `rad.merker` i hjelper-raden -- FR-18, UX-DR9, UX-DR10
- [x] `app/core/static/css/app.css` -- avstand for seksjonen og radene for interesserte, sitatet, og merkelappen «Meldt før endring». Ingen vannrett rulling ved 320 px -- NFR-6, NFR-7
- [x] `app/seed.py`, `README.md` -- interessene og `vesentlig_endret` fra Beslutninger. Docstringen og README forteller hva Kari og Ola ser -- NFR-2
- [x] `EXPERIENCE.md` -- «Meldt før endring» som nøytral merkelapp i tabellen over interessertlista, og at lista bare vises ved status Åpen. Fjern [ASSUMPTION] fra «Ingen har meldt interesse ennå» i raden -- planleggingsdokumentene holdes oppdatert
- [x] `tests/oppdrag/test_interesserte.py` (ny), `tests/oppdrag/test_interesse_regler.py`, `tests/identity/` og testene som må tåle seeden:
  - servicetester av `meldt_for_endring` (før, lik, etter og `NULL`), `interesserte` (rekkefølge, annen eier gir tom liste, slettet, antall spørringer med 1 og 5), `hent_offentlige_brukere`, `antall_interesserte`, og merket i `hjelper_med` for hver situasjon
  - HTTP-tester for hver rad i matrisen, også personopplysninger og XSS

  -- FR-6, FR-14, FR-18, NFR-12, AD-3, AD-16
- [x] `tests/test_seed_og_admin.py` -- seed to ganger med de nye interessene, og `vesentlig_endret` på «Raking av løv» -- NFR-2
- [x] `tests/e2e/test_t1.py` -- `SIDER`:
  - `oppdrag-detaljer-interesserte`: Kari på «Måke snø»
  - `oppdrag-detaljer-meldt-for-endring`: Kari på «Raking av løv»
  - `har-meldt-interesse-endret`: Ola på «Raking av løv»
  - `oppdrag-detaljer` dekker tomtilstanden, og `mine-oppdrag` og `mine-oppdrag-hjelper` dekker de nye linjene og merket

  -- NFR-6, NFR-7, SM-5

**Acceptance Criteria:**
- Gitt Kari med seed, når hun åpner «Måke snø i innkjørselen» fra «Mine oppdrag», så står «2 har meldt interesse» med Nora og Jonas i den rekkefølgen, med erfaring, Noras melding og «Se profil». «Se profil» for Nora går til profilen hennes.
- Gitt en skjermleser på Karis detaljer, når den hopper mellom overskrifter, så kommer «2 har meldt interesse» som nivå 2 og hvert navn som nivå 3. «Se profil» leses med navnet som beskrivelse.
- Gitt at Kari endrer tidspunktet på «Måke snø» etter at Nora og Jonas har meldt interesse, når lista vises, så har begge «Meldt før endring». Når Nora åpner hjelper-fanen, har raden merket «Oppdraget er endret etter at du meldte interesse».

## Implementation Notes

## Spec Change Log

## Review Triage Log

Runde 1 (2026-12-01). EC = Edge Case Hunter, BH = Blind Hunter, VG = Verification Gap (ingen funn).

| # | Kilde | Funn | Vurdering | Rute |
|---|-------|------|-----------|------|
| 1 | EC | Eier på utgått åpent oppdrag uten interesserte får «… Oppdraget vises for alle som ser på …» | low: usant, fordi `ledige_oppdrag` skjuler utgåtte. Rettingen er å ikke vise tomtilstanden ved `passert` | patch |
| 2 | EC | Raden «Ingen har meldt interesse ennå» på åpent oppdrag med merket «Tidspunktet er passert» | low: samme grunn som #1 (teksten lover interesse som `meld_interesse` avviser). Linja skjules ved 0 og passert | patch |
| 3 | BH | `interesserte` hopper over rader med `if rad.bruker_id in brukere` | low: død kode (FK), og den kan gi annet tall i `h2` enn i «Mine oppdrag». Rettingen er å slette den | patch |
| 4 | BH | `test_antall_interesserte` har en meningsløs assert og kaller `lagt_ut_av` tre ganger | low: rettes direkte | patch |
| 5 | BH | Specen er ikke i diffen, og sprint-status sier `in-progress` | false: specen ble holdt utenfor med vilje, og status settes i steg 5 | reject |
| 6 | BH | Menykroken (`antall_trenger_handling` via `lagt_ut_av`) kjører nå en ekstra gruppert COUNT per side | low: én billig spørring. 3.5 skriver om tellingen. Rettingen gir et nytt flagg | reject |
| 7 | BH | Merket hos den interesserte telles ikke i menyen, og det står ingen steder | false: står i Beslutninger og Never i specen, og AC i 3.5 i epics.md dekker tellingen | reject |
| 8 | BH | EXPERIENCE beskriver «Velg hjelper» som om det fantes | false: EXPERIENCE beskriver hele produktet, og 3.5 bygger merket | reject |
| 9 | BH | `_vis_detaljer` leser interesseraden to ganger | low: én ekstra spørring på detaljene | reject |
| 10 | BH | Regelen «bare ved Åpen» for lista står bare i ruta | low: ingen konkret skade. Eieren står i `WHERE`, så det lekker ikke | reject |
| 11 | BH | Ingen ende-til-ende-test for endring av godtgjørelse og postnummer | low: hvilke felt som setter `vesentlig_endret` er testet i 2.5, og `meldt_for_endring` er testet her | reject |
| 12 | BH | Konstant-sjekken gjentas i parametriseringen, uten `ids=` | low: kosmetisk | reject |
| 13 | BH | SQL-telleren er duplisert i to testfiler | low: å flytte den til `conftest` er mer enn en direkte retting | reject |
| 14 | BH | «Meldt før endring» høres ikke når man tabber til «Se profil» | low: merkelappen står i lesefølgen etter `h3`, og spec og EXPERIENCE sier at `aria-describedby` går til navnet | reject |
| 15 | BH | Seed setter `vesentlig_endret` uten å øke `versjon` | false: `versjon` er bare en lås mot samtidige endringer, og ingen kode antar at de to følger hverandre | reject |
| 16 | BH | `brukerkort` kalles to ganger per rad | low: design, ingen skade | reject |

## Design Notes

- **Hvor lista står.** EXPERIENCE plasserer lista nederst for oppdragsgiveren (tabellen over detaljene), etter «Rediger» og «Avbryt oppdrag» som i mockupen. Oppdragsgiverblokken vises ikke for eieren, så det er ingen konflikt med «Lagt ut av …».
- **Hvorfor `interesserte` tar `eier_id`.** Ruta sjekker allerede `er_eier`, men regelen i FR-14 skal holde også om en senere rute glemmer det. Derfor står eieren i `WHERE`:

  ```python
  rader = db.execute(
      select(Interesse.bruker_id, Interesse.melding, Interesse.opprettet, Oppdrag.vesentlig_endret)
      .join(Oppdrag, Oppdrag.id == Interesse.oppdrag_id)
      .where(Interesse.oppdrag_id == oppdrag_id, Oppdrag.oppdragsgiver_id == eier_id)
      .order_by(Interesse.opprettet, Interesse.id)
  ).all()
  ```

  Etterpå kommer `hent_offentlige_brukere` og `erfaring` med alle id-ene, til sammen tre spørringer.
- **Antallet i radene.** `select(Interesse.oppdrag_id, func.count()).group_by(...)` for brukerens oppdrag, i én spørring ved siden av den i `lagt_ut_av`. Status som ikke er `apen` gir `None`, så malen ikke viser noen linje.
- **Merket hos den interesserte.** `hjelper_med` henter `Interesse.opprettet` og `Oppdrag.vesentlig_endret`. Merket regnes etter situasjonen, så «Tidspunktet er passert», «Ikke valgt» og «Avbrutt» aldri får det (FR-18: «bare når situasjonen er Venter på svar»). 3.5 flytter dette inn i én funksjon for merker i begge fanene. Til da er det et felt i `HjelperRad`.
- **`brukerkort` og `aria-describedby`.** Makroen brukes også i oppdragsgiverblokken. Et valgfritt `beskrevet_av=None` lar den virke som før der.

## Verification

**Commands:**
- `uv run pytest` -- forventet: alle grønne, også `test_arkitektur.py`, testene for personopplysninger og invariantene fra 2.3–3.1. Postgres kjøres av `test-postgres` i CI.
- `uv run pytest -m e2e` -- forventet: T1 grønn for alle sider i `SIDER` ved 360 og 1280 px og uten vannrett rulling ved 320 px. Klienttestene er grønne.

**Manual checks (if no CLI):**
- [ ] Tastatursjekk av lista (overskrifter, «Se profil») og merket i hjelper-fanen. **Utsatt til story 6.1** (retro T-5): den autonome kjøringen har ingen manuell tester, og T1 og HTTP-testene dekker de automatiske kravene.
