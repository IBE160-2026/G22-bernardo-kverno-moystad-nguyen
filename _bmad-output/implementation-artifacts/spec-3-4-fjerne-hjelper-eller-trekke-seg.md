---
title: 'Story 3.4: Fjerne hjelper eller trekke seg'
type: 'feature'
created: '2026-12-01'
status: 'done'
baseline_commit: 'fe557e918d92730458bf02130245594278c636d8'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-3-context.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G22-bernardo-kverno-moystad-nguyen-2026-11-07/EXPERIENCE.md'
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G22-bernardo-kverno-moystad-nguyen-2026-11-08/ARCHITECTURE-SPINE.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Etter 3.3 står et oppdrag fast med status Hjelper valgt hvis planene endrer seg. Oppdragsgiveren kan ikke fjerne hjelperen, og hjelperen kan ikke trekke seg (FR-17). Appen husker heller ikke hvem som har vært valgt. En fjernet hjelper kan derfor melde interesse igjen (FR-12), og «Mine oppdrag» kan ikke vise «Du er ikke lenger valgt» eller «Du trakk deg» (FR-18).

**Approach:**
- **Tabellen.** Ny tabell `tidligere_hjelper(id, oppdrag_id, bruker_id, arsak, tidspunkt)` i migrering 0006. `arsak` er `fjernet | trakk_seg | slettet` (CHECK), og tabellen har ingen unik-constraint og ingen CASCADE.
- **Overgangen.** Én overgang `hjelper_valgt → apen`, `hjelperen_gar(db, id, *, hjelper_id, arsak, eier_id=None)`, gjør dette:
  1. leser den valgte hjelperen
  2. kjører én betinget `UPDATE` med status, `valgt_hjelper_id = hjelper_id` og eventuelt eier i `WHERE`, og `valgt_hjelper_id = NULL` og `versjon + 1` i `SET`
  3. skriver deretter raden i `tidligere_hjelper` og sletter den valgte hjelperens interesse (AD-2), mens de andre interessene beholdes

  `fjern_hjelper` (eier, `fjernet`) og `trekk_seg` (valgt hjelper, `trakk_seg`) kaller den. FR-4 i Epic 4 kaller den med `slettet`.
- **Detaljene.** Oppdragsgiveren får «Fjern hjelper», og valgt hjelper får «Trekk meg fra oppdraget». Begge har en dialog med en bekreftelsesside som reserve, som «Velg» i 3.3.
- **Meld interesse.** `meld_interesse` avviser en fjernet hjelper etter `UPDATE`-en, og detaljene viser «Du er ikke lenger valgt til dette oppdraget» i stedet for skjemaet.
- **Hjelper-fanen.** `hjelper_med` tar med oppdrag der brukeren har en rad i `tidligere_hjelper`. Situasjonen er «Du er ikke lenger valgt» eller «Du trakk deg», etter den nyeste raden, til brukeren har ny interesse eller er valgt igjen.

**Beslutninger (anbefalt alternativ, delegert av Heidi 2026-11-28):**
- **Dialogtekstene.** EXPERIENCE har én setning med spørsmål og forklaring. Den deles som i «Avbryt oppdrag» (2.5):
  - Spørsmål (`h2`): «Fjerne {navn} som hjelper på «{tittel}»?» / «Trekke deg fra «{tittel}»?»
  - Forklaring: «Oppdraget blir åpent igjen, og telefonnumrene skjules.»
  - Knappene: «Ja, fjern {navn}» / «Nei, behold {navn}» og «Ja, trekk meg» / «Nei, jeg blir».

  Navnet er `visningsnavn` (fullt navn), som i 3.3. Dialogen har ikke `gjelder`, fordi tittelen står i spørsmålet.
- **Kvitteringer.** «{navn} er fjernet. Oppdraget er åpent igjen.» (kvittering med verdi, som `hjelper_valgt` i 3.3) og «Du har trukket deg fra oppdraget.». Begge gir 303 til detaljene. Oppdraget er Åpent, så også den som trakk seg kan se det.
- **«Trekk meg fra oppdraget»** ser ut som en lenke (`tekstknapp`, EXPERIENCE: «(lenke)»), men er en lenke til bekreftelsessiden med `data-dialog`, som «Avbryt oppdrag». «Fjern hjelper» er sekundær og står i handlingene for eieren sammen med «Avbryt oppdrag», før telefonboksen (plasseringen fra 3.3). «Trekk meg fra oppdraget» står etter telefonboksen for valgt hjelper.
- **Fjernet hjelper melder interesse direkte** (forbi skjemaet): `Konflikt` («Oppdraget er endret. Last siden på nytt.»), og alt rulles tilbake. Det er konvensjonen for handlinger uten felt. «Fjernet» betyr at det finnes minst én rad med `arsak='fjernet'` for brukeren og oppdraget (spinen). Regelen gjelder også om brukeren senere trakk seg.
- **Lenke i hjelper-fanen.** «Du er ikke lenger valgt» og «Du trakk deg» er lenkerader når status er Åpen (FR-9: «som for andre innloggede»), og ellers ikke-lenkerader.
- **Prioritet i situasjonen.** Valgt hjelper går foran interesse, og interesse går foran en rad i `tidligere_hjelper` (den nyeste). En som trakk seg og meldte interesse på nytt, ser «Venter på svar» (FR-18: «til en ny interesse er meldt»).
- **Seed.** To nye forløp, begge gjennom servicene, så Kari, Ola og Amir ikke røres:
  - Sofie melder interesse for Noras «Henge opp gardiner», Nora velger henne og fjerner henne. Sofie ser «Du er ikke lenger valgt».
  - Jonas melder interesse for Noras «Måke trappa før helgen», blir valgt og trekker seg. Han ser «Du trakk deg».
- Specen beholdes samlet, fordi storyen er ett mål.

## Boundaries & Constraints

**Always:**
- **Ordrette tekster** fra EXPERIENCE.md med fullt navn:
  - «Fjern hjelper» og «Trekk meg fra oppdraget»
  - dialogtekstene og knappene over
  - «{navn} er fjernet. Oppdraget er åpent igjen.» og «Du har trukket deg fra oppdraget.»
  - «Du er ikke lenger valgt til dette oppdraget»
  - situasjonene «Du er ikke lenger valgt» og «Du trakk deg»
- **Bekreftelsessidene:** `<title>` er spørsmålet med « – Nabolagshelten».
- **Transaksjonen (AD-2):**
  - Statusen endres bare i `endre_status`. Den får det som trengs for `valgt_hjelper_id` i `WHERE` og for å sette den til `NULL`, uten å endre andre kallere.
  - Den betingede `UPDATE`-en er første skriving. Skrivingen til `tidligere_hjelper`, slettingen av interessen og sjekken av «fjernet» i `meld_interesse` kommer etter den.
- **Feil og samtidighet:** «database is locked» gir `Konflikt`. Dobbel innsending og to faner gir `Konflikt` for den andre. En test med samtidige forespørsler (fjerne mot trekke seg) kjøres mot SQLite og Postgres.
- **Telefonnumrene** er borte etter overgangen (`telefon_for_motpart` gir `None` ved Åpen).
- **Avbrudd fra Hjelper valgt** er uendret: `valgt_hjelper_id` beholdes, og ingen rad skrives (FR-7).
- **Slettet bruker:** «Avbryt oppdrag» skriver ikke `tidligere_hjelper`. `arsak='slettet'` finnes i CHECK, men skrives først i Epic 4.
- **Seed og tester** sletter `tidligere_hjelper` før `oppdrag`. `last_eksempeldata` tar den med gjennom metadataen.
- **Skjemaer:** dialogenes skjemaer har bare `csrf_token`. Ingen navn gjentas, og ingen begynner med `_` (AD-7). Hver dialog har unik id.
- **POST-rutene** kjører `with db.begin():`, og servicen committer ikke (AD-17).
- Alt virker uten JS (AR-28). Tekst vises som tekst (NFR-12). Krav-ID-er står i commits og tester.

**Never:**
- Fra 3.5: merket «Hjelperen trakk seg», merket «Velg hjelper», gruppene og ny menytelling.
- Fra Epic 4: FR-4 (slette konto, `arsak='slettet'` skrives), «Marker som utført» og «Er jobben gjort?».
- Ingen endring av `OVERGANGER` (`hjelper_valgt → apen` finnes) eller av `velg_hjelper` utover det delte `endre_status`.
- Ingen GET-ruter som endrer noe. Ingen `|safe`, ingen `innerHTML` og ingen regler i JS.

## I/O & Edge-Case Matrix

Klokka står fast på `FAST_KLOKKE`, og seed er lastet. «Sette sammen bokhylle» (Nora) har Jonas valgt og Sofie interessert (3.3). I tillegg er Sofie fjernet fra «Henge opp gardiner», og Jonas har trukket seg fra «Måke trappa før helgen», begge Åpne.

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Knappene, eier | Nora, «Sette sammen bokhylle» | i handlingene for eieren, før telefonboksen (som i 3.3): «Fjern hjelper» (`knapp--sekundar`, lenke til `/oppdrag/{id}/fjern-hjelper` med `data-dialog`) og «Avbryt oppdrag». Dialogen «Fjerne Jonas Dahl som hjelper på «Sette sammen bokhylle»?» med forklaringen, «Ja, fjern Jonas Dahl» og «Nei, behold Jonas Dahl» | – |
| Knappene, hjelper | Jonas, samme oppdrag | etter telefonboksen: «Trekk meg fra oppdraget» (`tekstknapp`, lenke til `/oppdrag/{id}/trekk-meg` med `data-dialog`). Dialogen «Trekke deg fra «Sette sammen bokhylle»?», «Ja, trekk meg» og «Nei, jeg blir» | – |
| Bekreftelsessidene | GET av begge uten JS | `h1` med spørsmålet, forklaringen, POST-knappen og en lenke tilbake til detaljene. 404 for andre enn den rette parten og ved annen status enn Hjelper valgt | `FinnesIkke` |
| Fjerne | Nora, POST `fjern-hjelper` | 303 til detaljene med «Jonas Dahl er fjernet. Oppdraget er åpent igjen.». Status `apen`, `valgt_hjelper_id` `NULL`, `versjon` + 1. Én rad (`fjernet`, Jonas, `klokke.na()`). Jonas sin interesse er slettet, og Sofie sin står. Lista viser Sofie, og oppdraget er i oversikten igjen. Ingen telefonboks | – |
| Trekke seg | Jonas, POST `trekk-meg` | 303 til detaljene med «Du har trukket deg fra oppdraget.». Det samme med `trakk_seg`. Jonas ser skjemaet «Meld interesse» igjen | – |
| Fjernet ser detaljene | Sofie, «Henge opp gardiner» | «Du er ikke lenger valgt til dette oppdraget» etter «Lagt ut av …», uten skjema og knapper | – |
| Fjernet melder direkte | Sofie, POST `/oppdrag/{id}/interesse` | «Oppdraget er endret. …». Ingen interesse, og `versjon` er uendret | `Konflikt` |
| Trakk seg melder | Jonas, «Måke trappa» | skjemaet vises, og meldingen lagres (FR-12). Hjelper-fanen viser «Venter på svar» | – |
| Begge, sist gjelder | rader `trakk_seg` (eldre) og `fjernet` (nyere) for samme bruker og oppdrag, og omvendt | situasjonen er etter den nyeste raden. Melding avvises i begge tilfeller, fordi en `fjernet`-rad finnes | – |
| Hjelper-fanen | Sofie og Jonas | Sofie: «Henge opp gardiner» som lenkerad med «Du er ikke lenger valgt». Jonas: «Måke trappa» som lenkerad med «Du trakk deg». Velger Nora en annen på «Henge opp gardiner», blir Sofies rad ikke-lenkerad (FR-9) | – |
| Feil part | Sofie eller Kari, POST `fjern-hjelper` / `trekk-meg` | 404, ingenting endres | `FinnesIkke` |
| Feil status | Åpen, Utført eller Avbrutt, POST begge | `Konflikt` for parten (status endret), og 404 for andre. Ingenting endres | `Konflikt` / `FinnesIkke` |
| Dobbeltklikk / to faner | Nora fjerner to ganger, eller Nora fjerner og Jonas trekker seg samtidig | den første teller, og den andre får «Oppdraget er endret. …». Nøyaktig én rad i `tidligere_hjelper`. SQLite og Postgres | `Konflikt` |
| Uten CSRF / sesjon | POST uten `csrf_token` / uten sesjon | 403 / 401-siden, og etter innlogging utføres handlingen | – |
| Avbrudd fra Hjelper valgt | Nora avbryter «Sette sammen bokhylle» | som 3.3: `valgt_hjelper_id` beholdt, og ingen rad i `tidligere_hjelper` | – |
| Rader | Nora etter fjerning | raden viser «1 har meldt interesse» i stedet for «Hjelper: …» | – |
| XSS | navn eller tittel med `<script>` | escapet i dialogene, bekreftelsessidene og kvitteringen | – |
| Seed | `python -m app.seed` to ganger, og `last_eksempeldata` | ingen FK-feil. Forløpene over finnes. Kari, Ola og Amir er som i 3.3 | – |
| Invariant 3.1–3.3 (T-6) | melde, trekke, lista, velge og telefonboksen | uendret. Tallene for Kari, Ola og Amir er som i 3.3 | – |
| Invariant T1 (T-6) | alle sider i `SIDER` | ingen «serious» eller «critical», og ingen vannrett rulling ved 320 px | – |

</frozen-after-approval>

## Code Map

- `app/oppdrag/service.py`:
  - `endre_status` (l. ~207, har `valgt_hjelper_id` fra 3.3) og `_avvis`
  - `velg_hjelper` og `kan_velges` (l. ~461–511), som er mønsteret for de nye funksjonene
  - `meld_interesse` (sjekk av fjernet etter `UPDATE`-en, før innsettingen) og `interessevalg` (nytt valg `"fjernet"`)
  - `situasjon_hjelper`, `kan_apnes`, `SITUASJONER_MED_LENKE`, `HjelperRad` og `hjelper_med` (l. ~1236–1380, `outerjoin` på interesse og `or_` med valgt hjelper), som også må ta med rader i `tidligere_hjelper` og bruke den nyeste
  - `telefon_for_motpart`
  - Docstringen øverst
- `app/oppdrag/models.py` og `migrations/versions/0005_interesse.py` -- mønsteret for `TidligereHjelper` og 0006: navngitte constraints, `UtcDateTime`, CHECK som i `Oppdrag` (`_i_lista`) og «Bare et tillegg …».
- `app/core/kvittering.py` -- `TEKSTER` med malverdier (3.3): `hjelper_fjernet` og `trukket_seg`.
- `app/oppdrag/routes.py`:
  - `velg`/`send_velg` (3.3) og `avbryt`/`send_avbryt`, som er mønsteret for GET-bekreftelse og POST
  - `_vis_detaljer` gir `kan_fjerne`, `kan_trekke_seg` og `interessevalg`
  - `_SKJEMASTIER` får `fjern-hjelper` og `trekk-meg`
- `app/oppdrag/templates/oppdrag/velg.html` og `avbryt.html` -- mønsteret for `fjern_hjelper.html` og `trekk_meg.html`.
- `app/oppdrag/templates/oppdrag/detaljer.html` -- telefonboksen (3.3), handlingene for eieren og interesseblokken (3.1) med det nye valget «fjernet».
- `app/core/templates/core/makroer.html` -- `bekreft_dialog` og `situasjonsmerke`, som får ikoner for de to nye situasjonene.
- `app/seed.py` -- forløpene gjennom `meld_interesse`/direkte `Interesse`, `velg_hjelper`, `fjern_hjelper` og `trekk_seg`. `bytt_ut_eksempeloppdrag` sletter `tidligere_hjelper` før oppdragene. Docstringen og README.
- `tests/oppdrag/test_samtidighet.py`, `tests/profil/test_profil.py` (AR-24 med de nye GET-rutene), `tests/core/test_migrering.py`, `tests/test_seed_og_admin.py`, `tests/e2e/test_t1.py` og `tests/e2e/test_klientatferd.py`.

## Tasks & Acceptance

**Execution:**
- [x] `migrations/versions/0006_tidligere_hjelper.py` (ny), `app/oppdrag/models.py` -- `tidligere_hjelper`:
  - kolonnene `id`, `oppdrag_id` (FK), `bruker_id` (FK), `arsak` (`String`, CHECK `ck_tidligere_hjelper_arsak`) og `tidspunkt` (`UtcDateTime`)
  - `ix_tidligere_hjelper_bruker_id`
  - ingen unik-constraint og ingen CASCADE

  -- FR-12, FR-17, AR-12, AD-2, AD-13
- [x] `app/core/kvittering.py` -- `hjelper_fjernet` og `trukket_seg` -- FR-17
- [x] `app/oppdrag/service.py`:
  - `hjelperen_gar`, `fjern_hjelper(db, id, *, eier_id) -> str` (navn til kvitteringen) og `trekk_seg(db, id, *, hjelper_id)`
  - `kan_fjerne`/`kan_trekke_seg` til bekreftelsessidene (404-reglene)
  - `er_fjernet(db, id, bruker_id)`
  - sjekken i `meld_interesse`
  - `"fjernet"` i `interessevalg`
  - situasjonene `DU_ER_IKKE_LENGER_VALGT` og `DU_TRAKK_DEG` med lenkeregelen
  - `hjelper_med` med `tidligere_hjelper` (nyeste rad, prioriteten fra Beslutninger)
  - Docstringen oppdateres

  -- FR-12, FR-16, FR-17, FR-18, AD-2, AD-3
- [x] `app/oppdrag/routes.py`:
  - GET/POST `/oppdrag/{id:int}/fjern-hjelper` (`oppdrag.fjern_hjelper`, `oppdrag.send_fjern_hjelper`)
  - GET/POST `/oppdrag/{id:int}/trekk-meg` (`oppdrag.trekk_meg`, `oppdrag.send_trekk_meg`)
  - `_vis_detaljer` og `_SKJEMASTIER`
  - Docstringen oppdateres

  -- FR-17, UX-DR18, AR-28
- [x] `app/oppdrag/templates/oppdrag/fjern_hjelper.html`, `trekk_meg.html` (nye), `detaljer.html`, `app/core/templates/core/makroer.html`, `app/core/static/css/app.css` -- knappene med dialoger (plassert som i Beslutninger), «Du er ikke lenger valgt til dette oppdraget» og ikonene for situasjonene. Ingen vannrett rulling ved 320 px -- FR-12, FR-17, FR-18, UX-DR18, UX-DR25, NFR-6
- [x] `app/seed.py`, `README.md` -- de to forløpene, og slettingen av `tidligere_hjelper` før oppdragene. README forteller hva Sofie, Jonas og Nora ser og kan prøve -- NFR-2, AD-1
- [x] `EXPERIENCE.md` -- fjern [ASSUMPTION] fra dialogtekstene for å fjerne og trekke seg, og skriv hvordan de er delt i spørsmål og forklaring. `epic-3-context.md` får «Fra 3.4 (i koden)» -- planleggingsdokumentene holdes oppdatert
- [x] `tests/oppdrag/test_fjerne_og_trekke_seg.py` (ny), `tests/oppdrag/test_fjerne_regler.py` (ny), `tests/core/test_migrering.py` og testene som må tåle seeden:
  - servicetester av `hjelperen_gar` (alle avvisningene, at den andre interessen står, at telefonen er borte), `er_fjernet`, `situasjon_hjelper` og `hjelper_med` med nyeste rad og prioritet, og avvisningen i `meld_interesse`
  - HTTP-tester for hver rad i matrisen, med og uten CSRF
  - tabellen, CHECK og at den er uten unik-constraint
  - en test av hvert `<form>` på detaljene og bekreftelsessidene (unike navn, ingen `_`)

  -- FR-12, FR-17, FR-18, NFR-5, NFR-12, AD-2, AD-7
- [x] `tests/oppdrag/test_samtidighet.py` -- Nora fjerner og Jonas trekker seg samtidig: nøyaktig én rad og én `Konflikt` -- AD-2, §4.0
- [x] `tests/profil/test_profil.py`, `tests/test_seed_og_admin.py` -- AR-24 med de nye GET-rutene. Seed to ganger med de nye forløpene -- AD-16, NFR-2
- [x] `tests/e2e/test_t1.py`, `tests/e2e/test_klientatferd.py`:
  - `SIDER`: `fjern-hjelper-bekreft`, `fjern-hjelper-dialog`, `hjelper-fjernet` (kvitteringen), `trekk-meg-dialog`, `trukket-seg`, `ikke-lenger-valgt` (Sofie på detaljene) og `mine-oppdrag-hjelper-tidligere` (Jonas med «Du trakk deg»)
  - klienttester: begge dialogene åpnes med fokus på spørsmålet, angre-valget lukker og gir fokus tilbake, og bekreftelsen virker med og uten JS

  -- NFR-6, NFR-7, NFR-8, SM-5

**Acceptance Criteria:**
- Gitt Nora med seed, når hun fjerner Jonas fra «Sette sammen bokhylle» med dialogen, så står «Jonas Dahl er fjernet. Oppdraget er åpent igjen.» med fokus, telefonboksen er borte, og lista viser Sofie med «Velg Sofie Lie». Når Jonas åpner hjelper-fanen, står «Du er ikke lenger valgt». I detaljene står «Du er ikke lenger valgt til dette oppdraget».
- Gitt Jonas som valgt hjelper, når han trekker seg og så melder interesse på nytt, så viser hjelper-fanen først «Du trakk deg» og så «Venter på svar».
- Gitt `uv run pytest` lokalt og jobben `test-postgres` i CI, når fjerning og tilbaketrekking sendes samtidig, så finnes nøyaktig én rad i `tidligere_hjelper` i begge databasene.

## Implementation Notes

## Spec Change Log

## Review Triage Log

Runde 1 (2026-12-01). EC = Edge Case Hunter, BH = Blind Hunter, VG = Verification Gap.

| # | Kilde | Funn | Vurdering | Rute |
|---|-------|------|-----------|------|
| 1 | VG | «Tilbake» etter «Ja, trekk meg» uten JS (Referer `/trekk-meg`) er ikke testet | gap, verifisert av VG. En lenke som peker på `/trekk-meg`, ville gitt 404 | patch |
| 2 | VG-annet, BH | `test_ingen_knapper_ved_utfort_og_apen` hopper over alle 404 og kan bestå uten å sjekke noe | low: rettingen er direkte (assert forventet status) | patch |
| 3 | BH | T1 mangler `trekk-meg-bekreft` (bekreftelsessiden uten JS) | low: DoD sier at alle nye sider står i `SIDER` | patch |
| 4 | BH | `tidligere_hjelper.oppdrag_id` har ingen indeks, så Postgres skanner tabellen ved FK-sjekk og oppslag per oppdrag | low: migreringen er ikke publisert, så indeksen kan legges i 0006 nå uten ny migrering | patch |
| 5 | EC, BH | En nyeste rad med `slettet` gir `ValueError` i `situasjon_hjelper`, og 500 for hele hjelper-fanen | false nå: ingen kode skriver `slettet` før FR-4 i Epic 4. Medium når 4.5 kommer | defer |
| 6 | VG | `downgrade()` i 0006 kjøres aldri i en test | low: ingen migrering har en slik test, og AD-13 bygger på at migreringer bare legger til. Bør tas samlet | defer |
| 7 | EC | `hjelperen_gar` leser ikke hjelperen selv (det gjør `fjern_hjelper`) | low: oppførselen er lik. `UPDATE`-en har `valgt_hjelper_id` i `WHERE` | reject |
| 8 | BH | Ruta gjentar reglene for knappene i stedet for å kalle servicen | low: ingen konkret skade nå. Testene dekker både knappene og 404-reglene | reject |
| 9 | BH | Standardverdier for nøkkelord (`status=None`, `har_interesse=True`) kan gi feil svar | low: alle kallere sender dem i dag. Design | reject |
| 10 | BH | Fjerne eller trekke seg etter at tidspunktet er passert er ikke spesifisert | low: FR-17 har ingen tidsbetingelse. Åpen + passert vises med reglene fra 3.1–3.3 | reject |
| 11 | BH | Spørringen i `hjelper_med` med korrelert underspørring kan bli dyr | low: datamengden i appen er liten | reject |
| 12 | BH | `Eksempelforlop.arsak` er en vanlig `str` | low: to oppføringer i seed | reject |
| 13 | BH | Rekkefølgen på importene og duplisert `NORA`/`JONAS` i e2e | low: kosmetisk | reject |
| 14 | BH | Navnene `kan_fjerne`/`kan_trekke_seg` og ulike navnemønstre for GET-handlerne | low: kosmetisk | reject |
| 15 | BH | «Du er ikke lenger valgt til dette oppdraget» mangler punktum | low: teksten er ordrett som i EXPERIENCE og PRD | reject |

## Design Notes

- **`hjelperen_gar` (AD-2).**

  ```python
  na = klokke.na()
  endre_status(db, id, fra="hjelper_valgt", til="apen", oppdragsgiver_id=eier_id,
               valgt_hjelper=hjelper_id, nullstill_valgt_hjelper=True)
  db.add(TidligereHjelper(oppdrag_id=id, bruker_id=hjelper_id, arsak=arsak, tidspunkt=na))
  db.execute(delete(Interesse).where(Interesse.oppdrag_id == id, Interesse.bruker_id == hjelper_id))
  ```

  For `fjern_hjelper` leses `valgt_hjelper_id` først (en lesing er ikke en skriving). Står den ikke lenger i `WHERE`, endres 0 rader, og `_avvis` svarer. For `trekk_seg` er `hjelper_id` den innloggede, og eier er ikke med. `_avvis` gir `FinnesIkke` når brukeren ikke er part, og ellers `Konflikt`. Parameternavnene i `endre_status` velges fritt, så lenge de andre kallerne ikke endres.
- **Nyeste rad.** `tidspunkt` og så `id`, med høyeste først. Et vindu eller en korrelert subquery i `hjelper_med` gir én rad per oppdrag, slik at hjelper-fanen ikke får dubletter.
- **`er_fjernet`** er `EXISTS` på `arsak='fjernet'`. Den brukes både av `meld_interesse` og av `interessevalg`, så detaljene og servicen bruker samme regel.
- **Seed.** `Sette sammen bokhylle` fra 3.3 røres ikke, slik at testene for telefonboksen fra 3.3 står seg. Forløpene skrives gjennom servicene, med `klokke.na()` fra seed. `tidspunkt` for radene blir da innlastingstidspunktet. Det holder for situasjonene.

## Verification

**Commands:**
- `uv run pytest` -- forventet: alle grønne, også `test_arkitektur.py` (de fire rutenavnene), FR-3 (401 for begge POST), AR-24, `test_modellene_og_migreringene_stemmer`, samtidighet (SQLite) og invariantene fra 2.3–3.3. Postgres kjøres av `test-postgres` i CI.
- `uv run pytest -m e2e` -- forventet: T1 grønn for alle sider i `SIDER`, og klienttestene grønne.

**Manual checks (if no CLI):**
- [ ] Tastatursjekk av «Fjern hjelper», «Trekk meg fra oppdraget», dialogene og bekreftelsessidene. **Utsatt til story 6.1** (retro T-5).
