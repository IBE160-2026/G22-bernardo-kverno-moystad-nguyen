---
title: 'Story 3.3: Velge hjelper og dele telefonnummer'
type: 'feature'
created: '2026-12-01'
status: 'done'
baseline_commit: '46aa0783f933499b3bb30e3be076400e1609531b'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-3-context.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G22-bernardo-kverno-moystad-nguyen-2026-11-07/EXPERIENCE.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G22-bernardo-kverno-moystad-nguyen-2026-11-07/DESIGN.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G22-bernardo-kverno-moystad-nguyen-2026-11-07/mockups/key-detaljer.html'
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G22-bernardo-kverno-moystad-nguyen-2026-11-08/ARCHITECTURE-SPINE.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Oppdragsgiveren ser de interesserte (3.2), men kan ikke velge en av dem (FR-15). Partene får derfor aldri hverandres telefonnummer (FR-16). `situasjon_hjelper` gir `ValueError` for valgt hjelper. «Oppdrag jeg hjelper med» viser ikke «Du er valgt», «Utført» eller «Avbrutt» for valgt hjelper, og raden for oppdragsgiveren viser ikke «Hjelper: …» (FR-18).

**Approach:**
- **Velge.** Hver interessert får «Velg {navn}» (sekundær). Knappen er en lenke til bekreftelsessiden `GET /oppdrag/{id}/velg?hjelper={bruker_id}`, som `dialog.js` åpner som `bekreft_dialog` med «Velge {navn}?», «Dere får se hverandres telefonnummer.», «Gjelder «{tittel}».», «Ja, velg {navn}» og «Ikke ennå».
- **POST.** `POST /oppdrag/{id}/velg` med feltet `hjelper` kaller `velg_hjelper(db, id, *, eier_id, hjelper_id)`. Den gjør `endre_status(apen → hjelper_valgt, oppdragsgiver_id, ikke_passert=True, valgt_hjelper_id=hjelper_id)` i én betinget `UPDATE`, og sjekker etterpå at hjelperen har meldt interesse (AD-2). Svaret er 303 til detaljene med kvitteringen «Du har valgt {navn}. Avtal detaljene direkte.».
- **Telefonboksen.** Ved Hjelper valgt og Utført viser detaljene telefonboksen for de to partene: motpartens navn, nummeret som `tel:`-lenke og «Avtal detaljene direkte.». Data kommer bare fra `telefon_for_motpart(db, oppdrag, seer_id)` (AD-16).
- **Situasjonene.** `situasjon_hjelper` får radene for valgt hjelper. `hjelper_med` tar også med oppdrag der brukeren er valgt hjelper uten en interesserad. Raden for oppdragsgiveren viser «Hjelper: {navn}».
- **Seed.** Seed får et oppdrag med status Hjelper valgt.

**Beslutninger (anbefalt alternativ, delegert av Heidi 2026-11-28):**
- **Navn.** Navnet er `visningsnavn` (fullt navn) i knappen, dialogen, kvitteringen, telefonboksen og «Hjelper: …», som «Melding til Nora Berg» og «Lagt ut av Nora Berg» (3.1, 3.2). Fornavn finnes ikke som eget felt.
- **Kvitteringen med navn.** `sett_kvittering(request, svar, nokkel, **verdier)` legger nøkkel og verdier i den signerte cookien. `TEKSTER["hjelper_valgt"]` er malen «Du har valgt {navn}. Avtal detaljene direkte.», og `les_kvittering` fyller den inn. Cookies uten verdier virker som før, og malen escaper navnet (NFR-12). Navnet hentes ved valget, ikke fra skjemaet.
- **Passert tidspunkt.** Oppdragsgiveren ser lista uten «Velg …». Teksten «Velg et nytt tidspunkt for å kunne velge hjelper.» står én gang under overskriften, ikke på hver rad. POST når tidspunktet er passert gir «Tidspunktet er passert.», via `_avvis` (3.1).
- **Hjelperen har ikke meldt interesse** (trukket, eller sendt direkte til serveren): `Konflikt` («Oppdraget er endret. Last siden på nytt.»), og alt rulles tilbake. Bekreftelsessiden (GET) gir 404 når brukeren ikke er eier, når status ikke er Åpen, eller når hjelperen ikke har interesse.
- **Telefonnummeret** vises som «410 00 003» (3-2-3 siffer, som eksempelet «912 34 567»), med `href="tel:+4741000003"`. Det vises ikke når motparten er slettet (EXPERIENCE § phone-box).
- **«Hjelper: {navn}»** vises på raden for oppdragsgiveren ved Hjelper valgt og Utført. Ved Avbrutt vises den ikke.
- **«Oppdrag jeg hjelper med»** viser rader der brukeren har interesse eller er valgt hjelper. Det seedede utførte oppdraget «Bytte lyspære i taket» har Nora som hjelper uten interesse, og Nora ser det som «Utført».
- **Seed.** Nytt oppdrag hos Nora: «Sette sammen bokhylle» (annet, 0572, om 2 dager kl. 14, 300 kr, lagt ut for 3 dager siden). Jonas (30 timer siden, med melding) og Sofie (20 timer siden) har interesse, og Jonas er valgt gjennom `velg_hjelper`. Ola, Amir og Kari røres ikke, så testene fra 3.1 og 3.2 står seg.
- Specen beholdes samlet, fordi storyen er ett mål.

## Boundaries & Constraints

**Always:** Tekstene er ordrett fra EXPERIENCE.md, med fullt navn:
- «Velg {navn}»
- «Velge {navn}?», «Dere får se hverandres telefonnummer.» og «Gjelder «{tittel}».»
- «Ja, velg {navn}» (primær) og «Ikke ennå» (`<button type="button">` i dialogen, lenke på bekreftelsessiden)
- «Du har valgt {navn}. Avtal detaljene direkte.»
- «Avtal detaljene direkte.»
- «Velg et nytt tidspunkt for å kunne velge hjelper.»
- situasjonene «Du er valgt», «Utført», «Avbrutt» og «Ikke valgt»
- «Hjelper: {navn}»

Kvitteringen og situasjonene:
- `<title>` på bekreftelsessiden er «Velge {navn}? – Nabolagshelten».
- Den betingede `UPDATE`-en er første skriving, og sjekken av interessen kommer etter den (AD-2). Statusen endres bare i `endre_status`, som får det valgfrie `valgt_hjelper_id`.
- Telefonnummeret står bare i HTML til oppdragsgiveren og valgt hjelper, ved Hjelper valgt og Utført, og kommer bare fra `telefon_for_motpart` (FR-16, AD-16). Testen for personopplysninger i HTML dekker de nye sidene.
- Avbrudd fra Hjelper valgt (2.5) beholder `valgt_hjelper_id`. Hjelperen åpner da detaljene uten telefonnummer, og ser «Avbrutt» som lenkerad (FR-7).
- Valgt hjelper med «Du er valgt», «Utført» og «Avbrutt» har lenkerad. «Ikke valgt» er fortsatt ikke-lenkerad.
- «Utført» og «Avbrutt» er lik statusen, så bare statusmerket synes, med skjult «Din situasjon: …» (som «Avbrutt» i 3.1).

Skjemaer og sider:
- Dialogenes skjulte felt er bare `hjelper`. Ingen navn gjentas i et skjema, og ingen begynner med `_` (AD-7).
- `bekreft_dialog` får et valgfritt `gjelder`, en egen linje som også står i `aria-describedby`.
- Hver dialog har unik id (`velg-dialog-{bruker_id}`).
- POST-ruta kjører `with db.begin():`, og servicen committer ikke (AD-17).
- «database is locked» gir `Konflikt`. Testen med to samtidige valg kjøres mot SQLite og Postgres.
- Tekst vises som tekst (NFR-12). Alt virker uten JS (AR-28). Høyst ett `autofocus` per side.
- Krav-ID-er står i commits og tester.

**Never:**
- Fra 3.4: «Fjern hjelper», «Trekk meg fra oppdraget», tabellen `tidligere_hjelper` og sletting av interessen.
- Fra Epic 4: «Marker som utført», «Du kan markere oppdraget som utført fra …» og merket «Er jobben gjort?».
- Fra 3.5: merket «Velg hjelper», gruppene og ny menytelling.
- Ingen ny tabell eller migrering. Ingen endring av `OVERGANGER`, `meld_interesse`, `trekk_interesse` eller `antall_trenger_handling`.
- Ingen telefonnummer i lister, i `OffentligBruker` eller i logger.
- Ingen `|safe`, ingen `innerHTML` og ingen regler i JS.

## I/O & Edge-Case Matrix

Klokka står fast på `FAST_KLOKKE`, og seed er lastet. Kari eier «Måke snø i innkjørselen». Nora (41000004) og Jonas (41000006) er interessert, og Kari har 41000001. Nora eier «Sette sammen bokhylle» med Jonas valgt og Sofie interessert. Amir og Ola er ikke interessert i «Måke snø».

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Knappene | Kari, «Måke snø» | hver rad har «Velg Nora Berg» / «Velg Jonas Dahl» (`knapp--sekundar`, lenke til `/oppdrag/{id}/velg?hjelper={id}` med `data-dialog`) etter «Se profil», og en `bekreft_dialog` per rad | – |
| Bekreftelsessiden | Kari, GET `/oppdrag/{id}/velg?hjelper={jonas}` | `h1` «Velge Jonas Dahl?», «Dere får se hverandres telefonnummer.», «Gjelder «Måke snø i innkjørselen».», skjemaet med `csrf_token` og `hjelper`, «Ja, velg Jonas Dahl» og lenken «Ikke ennå» til detaljene | – |
| Bekreftelsessiden ugyldig | annen bruker, status ikke Åpen, `hjelper` uten interesse, manglende eller ikke-tall `hjelper`, og id 999999 | 404 | `FinnesIkke` |
| Velge | Kari, POST `velg` med `hjelper`=Jonas | 303 til detaljene med kvitteringen «Du har valgt Jonas Dahl. Avtal detaljene direkte.». Status `hjelper_valgt`, `valgt_hjelper_id` = Jonas, `versjon` + 1. Interessene til Jonas og Nora står. Oppdraget er borte fra oversikten | – |
| Ikke eier | Ola, POST `velg` på «Måke snø» | 404, ingenting endres | `FinnesIkke` |
| Ikke interessert | Kari, POST med `hjelper`=Amir, eller en ukjent id | «Oppdraget er endret. Last siden på nytt.», alt rulles tilbake (status Åpen, `versjon` uendret) | `Konflikt` |
| Ugyldig felt | `hjelper` mangler, er tomt eller ikke et tall, eller er 0 eller 2³¹ | 404, ingenting endres | `FinnesIkke` |
| Dobbeltklikk / to faner | Kari velger Jonas, så Nora | den andre gir «Oppdraget er endret. …». Jonas er fortsatt valgt | `Konflikt` |
| Samtidig (AD-2) | to tråder velger hver sin hjelper | nøyaktig én `valgt_hjelper_id`, og den andre gir `Konflikt`. SQLite og Postgres | `Konflikt` |
| Passert | Kari, «Bære ved» (utgått, Ola interessert) | lista uten «Velg …», med «Velg et nytt tidspunkt for å kunne velge hjelper.» under overskriften. POST `velg` gir «Tidspunktet er passert.» | `Konflikt` |
| Uten CSRF / sesjon | POST uten `csrf_token` / uten sesjon | 403 / 401-siden med `hjelper` som skjult felt. Etter innlogging som Kari er Jonas valgt | – |
| Telefonboks, eier | Kari etter valget | telefonboksen etter handlingene: «Jonas Dahl», lenken «410 00 006» med `href="tel:+4741000006"` (minst 48 px høy) og «Avtal detaljene direkte.». Ingen liste over interesserte | – |
| Telefonboks, hjelper | Jonas på «Sette sammen bokhylle» | «Lagt ut av Nora Berg» som før, og telefonboksen med «Nora Berg» og «410 00 004» | – |
| Andre | Sofie (Ikke valgt) og Amir på «Sette sammen bokhylle» | 404 (FR-9). Ingen telefonnummer noe sted | `IngenTilgang` |
| Utført | seed «Bytte lyspære i taket»: Kari og Nora | telefonboksen med motparten (FR-16) | – |
| Avbrutt fra Hjelper valgt | Kari avbryter etter valget | status `avbrutt`, `valgt_hjelper_id` beholdt, ingen telefonboks. Jonas åpner detaljene uten telefonnummer | – |
| Slettet motpart | `slettet_tidspunkt` satt på Jonas (i test) | ingen telefonboks, og ingen telefonnummer i HTML | – |
| Hjelper-fanen | Jonas | «Sette sammen bokhylle»: lenkerad med «Du er valgt». Sofie: ikke-lenkerad med «Ikke valgt». Nora: «Bytte lyspære i taket» som lenkerad, med bare statusmerket «Utført» og skjult «Din situasjon: Utført.». Etter avbrudd ser Jonas «Avbrutt» som lenkerad | – |
| Rader | Kari etter valget, og Nora | raden for «Måke snø» viser «Hjelper: Jonas Dahl» i stedet for «N har meldt interesse». «Bytte lyspære» viser «Hjelper: Nora Berg». Raden for et avbrutt oppdrag viser ingenting | – |
| XSS | navn eller tittel med `<script>` | escapet i knappen, dialogen, kvitteringen og telefonboksen | – |
| Gammel kvittering | cookie med bare nøkkel (`oppdrag_avbrutt`) | vises som før | – |
| Invariant 3.1/3.2 (T-6) | Ola og Amir: interesse, fanene, lista, «Meldt før endring», antallet i radene | uendret. Tallene for Kari og Ola er som i 3.2 | – |
| Invariant 2.5 (T-6) | avbrudd fra Åpen, `Konflikt` med «Last siden på nytt» | uendret | – |
| Invariant T1 (T-6) | alle sider i `SIDER` | ingen «serious» eller «critical», og ingen vannrett rulling ved 320 px | – |

</frozen-after-approval>

## Code Map

- `app/oppdrag/service.py`:
  - `endre_status` (l. ~198), som får `valgt_hjelper_id: int | None = None` i `.values()`
  - `_avvis`, som gir «Tidspunktet er passert.» når `ikke_passert` er sann og status er `apen`
  - `situasjon_hjelper` (ValueError for valgt hjelper), `SITUASJONER_MED_LENKE`, `HjelperRad` og `hjelper_med` (join på `Interesse`), som må ta med `valgt_hjelper_id == bruker_id`. Bruk `outerjoin` og `or_`, og `Interesse.opprettet` kan være `NULL`
  - `OppdragRad` og `lagt_ut_av`, som får hjelperens navn med `hent_offentlige_brukere`
  - `interesserte` og `Interessert`
  - `hent_for_visning` (valgt hjelper får allerede se)
  - `AVBRYTBAR` og `avbryt_oppdrag`
  - Docstringen øverst lister funksjonene
- `app/identity/models.py` -- `Bruker.telefon` (8 siffer). Identity eier tabellen. `telefon_for_motpart` i oppdrag-servicen kan lese `Bruker.telefon` gjennom en ny smal funksjon i `app/identity/service.py`, `hent_telefon(db, bruker_id) -> str | None` (slettet gir `None`), så oppdrag ikke spør på `bruker` direkte.
- `app/core/kvittering.py` -- `TEKSTER`, `_sett`/`_les`/`sett_kvittering`/`les_kvittering`. Nyttelasten blir `nokkel` (str) eller `[nokkel, {verdier}]`, og `_les` godtar begge.
- `app/core/templates/core/makroer.html`:
  - `bekreft_dialog(id, sporsmal, forklaring, handling, bekreft, angre, skjulte={})`, som får `gjelder=None`
  - `brukerkort`, `statusmerke` og `situasjonsmerke` (ikon for «Du er valgt»)
- `app/oppdrag/routes.py`:
  - `avbryt`/`send_avbryt` (l. ~829–890), mønsteret for bekreftelsessiden og POST
  - `_SKJEMASTIER` (`velg` legges til)
  - `_vis_detaljer` (gir `telefon` og `passert`)
  - `_sjekk_id`, som brukes også for `hjelper`
- `app/oppdrag/templates/oppdrag/avbryt.html` -- mønsteret for den nye `velg.html`.
- `app/oppdrag/templates/oppdrag/detaljer.html` -- lista fra 3.2 (`.listerad__handlinger` med «Se profil»), handlingene for eieren og «Lagt ut av …». Telefonboksen står etter handlingene for eieren og etter «Lagt ut av …» for valgt hjelper.
- `app/oppdrag/templates/oppdrag/mine.html` -- linja med antall interesserte (3.2) får en `elif` for «Hjelper: …», og hjelper-raden.
- `app/core/static/css/app.css` -- `.telefonboks` etter DESIGN.md § phone-box (lenken minst 48 px høy). Knappene i `.listerad__handlinger` brytes ved 320 px.
- `app/core/static/js/dialog.js` -- virker for alle `a[data-dialog]`. Ingen endring er ventet.
- `app/seed.py` -- `EKSEMPELOPPDRAG`, `EKSEMPELINTERESSER` (`timer_siden`) og `legg_inn_eksempeloppdrag`. Valget skjer gjennom `velg_hjelper` etter interessene. Det utførte oppdraget setter fortsatt `valgt_hjelper_id` selv, fordi tidspunktet er passert. Kommentaren der oppdateres.
- `tests/profil/test_profil.py` -- `test_ar24_ingen_get_rute_viser_telefon_epost_eller_fodselsdato` (l. ~126) går gjennom alle GET-ruter. `oppdrag.velg` trenger `?hjelper=`, og et oppdrag Kari eier med en interessert. Testen må bevise at bare partene ser nummeret.
- `tests/oppdrag/test_samtidighet.py` -- mønsteret med to tråder og `finally`-opprydding (slett `interesse` før oppdraget).
- `tests/e2e/test_t1.py` (`SIDER`), `tests/e2e/test_klientatferd.py` (dialogen for avbrudd er mønsteret).

## Tasks & Acceptance

**Execution:**
- [x] `app/core/kvittering.py`, `app/core/render.py` om nødvendig -- kvittering med verdier, og nøkkelen `hjelper_valgt` -- FR-15, NFR-12
- [x] `app/identity/service.py` -- `hent_telefon(db, bruker_id)` (slettet gir `None`) -- FR-16, AD-16
- [x] `app/oppdrag/service.py`:
  - `endre_status(..., valgt_hjelper_id=None)`
  - `velg_hjelper(db, id, *, eier_id, hjelper_id) -> str`, som gir hjelperens visningsnavn til kvitteringen
  - `kan_velges(db, id, *, eier_id, hjelper_id) -> OffentligBruker` til bekreftelsessiden (404-reglene)
  - `Telefonkort(navn, nummer, href)` og `telefon_for_motpart(db, oppdrag, seer_id) -> Telefonkort | None`
  - `telefon_visning`
  - situasjonene for valgt hjelper i `situasjon_hjelper` og `SITUASJONER_MED_LENKE`
  - `hjelper_med` med valgt hjelper uten interesse
  - `OppdragRad.hjelper` (`str | None`)
  - Docstringen oppdateres

  -- FR-7, FR-15, FR-16, FR-18, AD-2, AD-3, AD-16
- [x] `app/oppdrag/routes.py`:
  - GET `/oppdrag/{id:int}/velg` (`oppdrag.velg`) og POST på samme sti (`oppdrag.send_velg`)
  - `_vis_detaljer` gir `telefon` og om «Velg» kan vises
  - `_SKJEMASTIER`
  - Docstringen oppdateres

  -- FR-15, FR-16, UX-DR18, AR-28
- [x] `app/oppdrag/templates/oppdrag/velg.html` (ny), `detaljer.html`, `mine.html`, `app/core/templates/core/makroer.html` -- «Velg {navn}» med dialogen per rad, «Velg et nytt tidspunkt …», telefonboksen, «Hjelper: {navn}», `gjelder` i `bekreft_dialog` og ikonet for «Du er valgt». Kommentarene oppdateres -- FR-15, FR-16, FR-18, UX-DR18, UX-DR20, UX-DR25
- [x] `app/core/static/css/app.css` -- `.telefonboks` og knappene i interessertraden. Ingen vannrett rulling ved 320 px -- UX-DR20, NFR-6
- [x] `app/seed.py`, `README.md` -- «Sette sammen bokhylle» med Jonas valgt og Sofie interessert. README forteller at Kari kan velge Nora eller Jonas på «Måke snø», og hva Nora, Jonas og Sofie ser -- NFR-2
- [x] `EXPERIENCE.md` -- fjern [ASSUMPTION] fra «Velg et nytt tidspunkt for å kunne velge hjelper.» og «Hjelper: Amir». Skriv at teksten står én gang under overskriften, og at det brukes fullt navn. `deferred-work.md` får ingen nye punkter med mindre noe utsettes -- planleggingsdokumentene holdes oppdatert
- [x] `tests/oppdrag/test_velge.py` (ny), `tests/oppdrag/test_interesse_regler.py`, `tests/core/test_kvittering.py` (eller tilsvarende), `tests/identity/`, og testene som må tåle den nye seeden:
  - servicetester av `velg_hjelper` (alle avvisningene, rulling tilbake), `endre_status` med `valgt_hjelper_id`, `telefon_for_motpart` (eier, hjelper, andre, Åpen, Avbrutt, slettet), `telefon_visning`, `situasjon_hjelper` (alle radene, også valgt hjelper, og `sett_na` på begge sider av tidspunktet), `hjelper_med` og kvitteringen med verdier
  - HTTP-tester for hver rad i matrisen, med og uten CSRF
  - en test av hvert `<form>` på detaljene og bekreftelsessiden (unike navn, ingen `_`)

  -- FR-7, FR-15, FR-16, FR-18, NFR-5, NFR-12, AD-2, AD-7, AD-16
- [x] `tests/oppdrag/test_samtidighet.py` -- to tråder velger hver sin hjelper: nøyaktig én valgt, den andre gir `Konflikt` -- AD-2, §4.0
- [x] `tests/profil/test_profil.py` -- AR-24-testen med `oppdrag.velg`. En test av at telefonnumrene bare finnes i HTML for partene ved Hjelper valgt og Utført -- FR-16, AD-16
- [x] `tests/test_seed_og_admin.py` -- seed to ganger med Hjelper valgt -- NFR-2
- [x] `tests/e2e/test_t1.py`, `tests/e2e/test_klientatferd.py`:
  - `SIDER`: `velg-hjelper-bekreft` (bekreftelsessiden), `velg-hjelper-dialog` (dialogen åpen), `hjelper-valgt-eier` (kvitteringen og telefonboksen), `hjelper-valgt-hjelper` (Jonas) og `oppdrag-detaljer-passert-med-interesserte`
  - klienttester: dialogen åpnes med fokus på spørsmålet, «Ikke ennå» lukker den og gir fokus tilbake, «Ja, velg …» med og uten JS, og `tel:`-lenken er minst 48 px høy

  -- NFR-6, NFR-7, NFR-8, SM-5

**Acceptance Criteria:**
- Gitt Kari med seed, når hun trykker «Velg Jonas Dahl» på «Måke snø i innkjørselen» og bekrefter med «Ja, velg Jonas Dahl», så står «Du har valgt Jonas Dahl. Avtal detaljene direkte.» med fokus, telefonboksen viser «410 00 006», og oppdraget er borte fra oversikten for Ola (0571).
- Gitt Jonas etter valget, når han åpner «Oppdrag jeg hjelper med», så står «Måke snø i innkjørselen» som lenkerad med «Du er valgt». I detaljene viser telefonboksen Kari og «410 00 001». Nora ser «Ikke valgt» uten lenke.
- Gitt `uv run pytest` lokalt og jobben `test-postgres` i CI, når testen med to samtidige valg kjøres, så finnes nøyaktig én valgt hjelper i begge databasene.

## Implementation Notes

- **«Avbryt oppdrag» ved Hjelper valgt.** Detaljene viser «Avbryt oppdrag» (med dialogen) for oppdragsgiveren også ved Hjelper valgt (`kan_avbrytes`), etter EXPERIENCE § Oppdragsdetaljer og FR-7. Ellers kunne Kari bare avbryte etter valget ved å skrive adressen selv. Telefonboksen står etter denne knappen («etter handlingene»).
- **Slettet hjelper.** `kan_velges` gir 404 og `velg_hjelper` gir `Konflikt` også når hjelperen er slettet (AD-8). Knappen «Velg …» vises ikke for en slettet interessert, som «Se profil».
- **Ukjent id i `hjelper`.** `UPDATE`-en med `valgt_hjelper_id` bryter fremmednøkkelen før sjekken av interessen. Kallet til `endre_status` kjører derfor i `begin_nested()`, og `IntegrityError` blir `Konflikt` (AD-17).
- **`kan_apnes`.** «Avbrutt» er både en situasjon uten lenke (interesse, ingen valgt hjelper) og med lenke (valgt hjelper). `SITUASJONER_MED_LENKE` har «Du er valgt» og «Utført», og `kan_apnes(situasjon, er_valgt_hjelper=...)` avgjør lenken.
- **Testfiler.** Servicetestene står i `tests/oppdrag/test_velge_regler.py` (mønsteret `*_regler.py`), HTTP-testene i `tests/oppdrag/test_velge.py`, kvitteringen i `tests/core/test_kvittering.py` og `hent_telefon` i `tests/identity/test_offentlige_brukere.py`.

## Spec Change Log

## Review Triage Log

Runde 1 (2026-12-01; reviewerne stoppet på kontoens timegrense og ble gjenopptatt etter 19:50). EC = Edge Case Hunter, BH = Blind Hunter, VG = Verification Gap.

| # | Kilde | Funn | Vurdering | Rute |
|---|-------|------|-----------|------|
| 1 | EC, BH | `velg_hjelper` sjekker interessen etter at SAVEPOINT-en er sluppet, så en kaller uten full tilbakerulling beholder UPDATE-en | low: ruta ruller tilbake (`with db.begin()`), og seed avbryter. Rettingen er å flytte tre linjer inn i blokken | patch |
| 2 | BH | Seed setter `valgt_hjelper_id` direkte på det utførte oppdraget, selv om `endre_status` nå tar den | low: direkte skriving forbi AD-2. Rettingen er direkte | patch |
| 3 | VG | «Avbryt oppdrag» ved Hjelper valgt er ikke testet med GET-bekreftelse og dialog | gap, verifisert av VG | patch |
| 4 | BH | T1 mangler «Mine oppdrag» med «Hjelper: …» og hjelper-fanen med «Du er valgt» | low: ny markup (ikon, linje) uten axe-sjekk. Rettingen er to sider i `SIDER` | patch |
| 5 | EC, BH | `situasjon_hjelper` gir `ValueError` ved Åpen når brukeren er valgt hjelper, fordi `endre_status` ikke kan nullstille `valgt_hjelper_id` | false nå: ingen overgang `hjelper_valgt → apen` finnes før 3.4. Spec 3.4 nullstiller kolonnen i samme `UPDATE` | reject |
| 6 | EC, BH | `tel:`-href bygges av rått nummer, som kan være ugyldig | false: alle skrivinger går gjennom `normaliser_telefon` og valideringen (8 siffer), også seed | reject |
| 7 | EC | Seed-data med `valgt` sammen med utført, avbrutt eller passert stopper seed | false: hypotetisk data som ikke finnes | reject |
| 8 | BH | `endre_status` godtar `hjelper_valgt` uten `valgt_hjelper_id`, og det finnes ingen CHECK | low: bare `velg_hjelper` og seed kaller den, og begge setter den | reject |
| 9 | BH | Bekreftelsessiden vises når tidspunktet er passert, men POST feiler | low: «Velg …» vises ikke da, så siden nås bare med URL. POST gir «Tidspunktet er passert.» | reject |
| 10 | BH | Dialogen sier ikke at interessen er «Meldt før endring» | low: lista viser merkelappen rett over knappen. Ikke i intent | reject |
| 11 | BH | Telefonboksen har ingen overskrift, og id-en er hardkodet | low: én boks per side. Specen og EXPERIENCE krever ingen overskrift | reject |
| 12 | BH | e2e-testene avhenger av rekkefølgen | false: `autouse`-fixturen i `tests/e2e/conftest.py` nullstiller tilstanden med `/_test/tilstand` før hver test | reject |
| 13 | BH | Ingen samtidighetstest for valg mot `trekk_interesse`, avbrudd eller redigering | low: alle starter med en betinget `UPDATE` av samme rad og serialiseres. Specen krever valg mot valg | reject |
| 14 | BH | Ingen arkitekturtest for at `hent_telefon` har bare én kaller | low: AR-24 og testen av partene sjekker HTML. En ny arkitekturtest er mer enn en direkte retting | reject |
| 15 | BH | `TELEFON_SYNLIG` og `HJELPER_SYNLIG` er like, og `hent_for_visning` kalles to ganger i GET `/velg` | low: to krav (FR-16 og FR-18) som kan skilles senere. Én ekstra lesing | reject |
| 16 | BH | Specen er ikke i diffen, og DESIGN.md for phone-box og [ASSUMPTION] i EXPERIENCE for Epic 4 er ikke oppdatert | false: specen ble holdt utenfor med vilje. DESIGN beskriver phone-box. Tekstene for Epic 4 hører til Epic 4 | reject |

## Design Notes

- **`velg_hjelper` (AD-2).**

  ```python
  na = klokke.na()  # endre_status leser selv; _avvis gir PASSERT
  endre_status(db, id, fra="apen", til="hjelper_valgt", oppdragsgiver_id=eier_id,
               ikke_passert=True, valgt_hjelper_id=hjelper_id)
  if not har_interesse(db, id, hjelper_id):
      raise Konflikt(KONFLIKT, detaljer_url(id))  # ruta ruller tilbake
  return hent_offentlige_brukere(db, [hjelper_id])[hjelper_id].visningsnavn
  ```

  Eieren kan ikke ha interesse i eget oppdrag (`meld_interesse`), så eieren kan heller ikke velge seg selv.
- **Feltet `hjelper`.** Feltet leses som tekst. Er det ikke et heltall i området (`_sjekk_id`), gir det `FinnesIkke` før databasen, både for GET (`?hjelper=`) og POST. Samme 404 som for andre ugyldige id-er.
- **`telefon_for_motpart`.** Den returnerer `None` med mindre status er `hjelper_valgt` eller `utfort`, og seeren er eier eller valgt hjelper. Motparten er den andre av de to. Er motparten slettet, eller mangler nummeret, blir det også `None`. Malen får bare `Telefonkort`.
- **Kvitteringen med verdier.** Nyttelasten signeres som før. `les_kvittering` gjør `TEKSTER[nokkel].format(**verdier)` når verdier finnes, og ukjente nøkler gir `None` som før. Navnet kan inneholde `{`, så det settes inn med `str.format` på malen, ikke formateres to ganger. Jinja escaper teksten.
- **Hjelper-fanen.** Spørringen:

  ```python
  select(...).select_from(Oppdrag)
  .outerjoin(Interesse, (Interesse.oppdrag_id == Oppdrag.id) & (Interesse.bruker_id == bruker_id))
  .where(or_(Interesse.id.is_not(None), Oppdrag.valgt_hjelper_id == bruker_id))
  ```

  Ett oppdrag gir høyst én rad (unik interesse).
- **Telefonboksen** står der handlingene står for eieren (etter «Rediger»/«Avbryt oppdrag»). For valgt hjelper står den etter «Lagt ut av …», før knappene fra 3.4.
- **Seed.** `velg_hjelper` krever at tidspunktet ikke er passert. «Sette sammen bokhylle» ligger fram i tid, så valget går gjennom servicen, som i appen.

## Verification

**Commands:**
- `uv run pytest` -- forventet: alle grønne, også `test_arkitektur.py` (rutenavnene `oppdrag.velg` og `oppdrag.send_velg`), FR-3 (401 for POST), AR-24, samtidighet (SQLite) og invariantene fra 2.3–3.2. Postgres kjøres av `test-postgres` i CI.
- `uv run pytest -m e2e` -- forventet: T1 grønn for alle sider i `SIDER` ved 360 og 1280 px og uten vannrett rulling ved 320 px. Klienttestene er grønne.

**Manual checks (if no CLI):**
- [ ] Tastatursjekk av «Velg …», dialogen, bekreftelsessiden og telefonboksen. **Utsatt til story 6.1** (retro T-5).
