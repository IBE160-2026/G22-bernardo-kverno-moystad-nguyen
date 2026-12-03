---
title: 'Story 4.2: Gi tilbakemelding'
type: 'feature'
created: '2026-12-02'
status: 'done'
baseline_commit: '03cc239f8a38f42a77510cb6c5fed6c2d0a407af'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-4-context.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G22-bernardo-kverno-moystad-nguyen-2026-11-07/EXPERIENCE.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G22-bernardo-kverno-moystad-nguyen-2026-11-07/mockups/key-tilbakemelding.html'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Et utført oppdrag (4.1) kan ikke vurderes. Partene får ikke gitt hverandre stjerner og en kommentar, og erfaringen blir ikke dokumentert. Merket «Gi tilbakemelding» finnes ikke (FR-20, FR-18).

**Approach:**
- Ny tabell `tilbakemelding` (migrering 0007) med unik-constraint `(oppdrag_id, giver_id)`. Tabellen eies av `oppdrag`.
- `gi_tilbakemelding` sjekker feltene, status, part og motpart på serveren og setter inn raden i `begin_nested()`.
- Detaljene ved Utført viser to partene skjemaet med stjerner, eller den gitte tilbakemeldingen.
- «Gi tilbakemelding» blir et merke i `merker_lagt_ut` og `merker_hjelper`.

**Beslutninger (anbefalt alternativ, delegert av Heidi 2026-12-02):**
- **Tabellen:** `id`, `oppdrag_id`, `giver_id`, `mottaker_id`, `vurdering` (CHECK 1–5), `kommentar` (høyst 500, `NULL` når tom) og `opprettet`. Indekser på `mottaker_id` og `giver_id` (profilen i 4.3 og slettingen i 4.5). Ingen `ON DELETE CASCADE`.
- **Mottakeren** regnes ut på serveren som den andre parten, aldri fra skjemaet. Skjemaet har bare `csrf_token`, `vurdering` og `kommentar` (AD-7). Et ekstra felt `mottaker` ignoreres.
- **URL:** `POST /oppdrag/{id}/tilbakemelding` (`oppdrag.send_tilbakemelding`). Uten dialog («Send» er bekreftelsen).
  - Svaret er 303 til detaljene med kvitteringen «Takk! Tilbakemeldingen er lagt til i {navn}s profil.».
  - Feltfeil gir 422 med detaljene, feiloppsummeringen og det brukeren valgte og skrev.
  - Stien regnes som siden selv i `_tilbake_fra_detaljer`, som POST-stiene for interessen.
- **Avvisning:**
  - En som ikke er part, får 404 (som `_avvis`).
  - En part får `Konflikt` («Oppdraget er endret. Last siden på nytt.») når status ikke er Utført, når hen allerede har gitt tilbakemelding (også den andre av to samtidige), og når motparten er slettet.
- **Navnet** er `visningsnavn` med fullt navn, som i 3.3: «Hvordan gikk det med Jonas Dahl?». Eieform kommer fra den nye funksjonen `domene.eieform`: «Jonas Dahls», og navn som slutter på s, x eller z får apostrof («Lars'»).
- **Den gitte tilbakemeldingen** står under `h2` «Din tilbakemelding til {navn}» som en ikke-lenkerad, som i mockupen:
  - vurderingen («4 av 5 stjerner»)
  - kommentaren i «…»
  - metalinja «Fra {giver} · 9. nov. · {mottaker} var hjelper|oppdragsgiver»

  Datoen kommer fra den nye funksjonen `tid.vis_dag_maned` (filteret `dag_maned`), med år når det ikke er i år.
- **Stjernene** virker uten JS. Fylte stjerner og teksten «N av 5 stjerner» under styres med CSS (`:has(:checked)`). Teksten og «Dårlig»/«Veldig bra» har `aria-hidden`, fordi radioknappene bærer navnene.
- **Plassering:** skjemaet eller den gitte tilbakemeldingen står etter telefonboksen, for begge parter.
- **Snittet** i `erfaring` fylles ikke ennå. Det hører til 4.3.
- **Seed:**
  - «Bytte lyspære i taket» får tilbakemelding begge veier gjennom `gi_tilbakemelding`: Kari til Nora med 5 stjerner og en kommentar, og Nora til Kari med 4 stjerner uten kommentar.
  - Sofies «Sette opp skriver» blir utført med Jonas (for 4 dager siden, `utfort_av`), uten tilbakemelding. Det gjenbruker et oppdrag, så det blir fortsatt 15 (NFR-2). Teknologihjelp har fortsatt et åpent oppdrag («Hjelp med nytt nettbrett»).
  - Sofie og Jonas får menytallet 2. Testene som har låst noe annet, oppdateres.

## Boundaries & Constraints

**Always:**
- **Ordrette tekster:**
  - skjemaet: `legend` «Hvordan gikk det med {navn}?», radioknappene «1 av 5 stjerner, dårlig», «2 av 5 stjerner», «3 av 5 stjerner», «4 av 5 stjerner» og «5 av 5 stjerner, veldig bra», «Kommentar (valgfritt)», hjelpeteksten «Kommentaren vises i {navn}s profil.» og knappen «Send»
  - feilene «Velg antall stjerner.» og «Teksten kan ha høyst 500 tegn. Nå har den N.»
  - merket «Gi tilbakemelding»
- **Skjemaet:**
  - Stjernene er én radiogruppe med navnet `vurdering`, i en `fieldset`, og hver har en trykkflate på 48 × 48 px.
  - Kommentaren har teller (`data-maks`, `skjema.js`).
  - Et trykk på en stjerne lagrer ingenting.
- **Merket «Gi tilbakemelding»** står ved Utført for oppdragsgiveren og valgt hjelper så lenge de ikke har gitt tilbakemelding, men ikke når motparten er slettet. Det gir «Trenger handling» og menytall, og forsvinner når tilbakemeldingen er gitt (FR-18).
- **Teknikk:**
  - Tekst vises som tekst (NFR-12).
  - Tilbakemeldinger kan ikke endres eller slettes av brukerne.
  - Ruta eier transaksjonen (AD-17), og «database is locked» gir `Konflikt`.
  - Alt virker uten JS, og en innsending etter utløpt innlogging virker som i 2.6.
  - Krav-ID-er står i commits og tester.

**Never:**
- Ingen profilside, ingen snitt og ingen liste over mottatte tilbakemeldinger (4.3).
- Ingen sletting av konto (4.5).
- Ingen endring av reglene for Utført.
- Ingen `|safe`, og ingen regler i JS.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Skjema | Utført, part, ikke gitt | `legend`, fem stjerner, kommentar med teller og hjelpetekst, «Send». Ingen stjerne er valgt | – |
| Gyldig | 4 stjerner og en kommentar | 303, kvitteringen, raden lagret med riktig mottaker. Skjemaet er erstattet av «Din tilbakemelding til …» med «4 av 5 stjerner», kommentaren og metalinja | – |
| Uten kommentar | 5 stjerner, tom eller bare mellomrom | `kommentar` er `NULL`, og raden har ingen kommentarlinje | – |
| Uten stjerner | `vurdering` mangler, er 0, 6 eller «x» | 422, «Velg antall stjerner.», kommentaren beholdt, ingenting lagret | `RegelBrudd` |
| For lang | 501 tegn (500 godtas) | 422, «Teksten kan ha høyst 500 tegn. Nå har den 501.», stjernene beholdt | `RegelBrudd` |
| Begge feil | ingen stjerner, 501 tegn | begge feilene i oppsummeringen | `RegelBrudd` |
| Ikke part | annen bruker på Utført | 404, ingenting lagret | `FinnesIkke` |
| Feil status | part ved Åpen, Hjelper valgt eller Avbrutt | ingenting lagret | `Konflikt` |
| Gitt før | andre innsending, eller to samtidige | én rad. Den andre får «Oppdraget er endret. Last siden på nytt.» | `Konflikt` |
| Slettet motpart | motparten har `slettet_tidspunkt` | ikke skjema og ikke merket. POST avvises | `Konflikt` |
| Forfalsket mottaker | ekstra felt `mottaker=<annen id>` | ignoreres, og mottakeren er den andre parten | – |
| XSS | kommentaren `<script>alert(1)</script>` | vises som tekst | – |
| Mine oppdrag | Utført, ikke gitt | «Gi tilbakemelding» under «Trenger handling» i begge faner, og telt i menyen. Etter innsendingen: «Ferdige» | – |
| Seed | `last_eksempeldata` | «Bytte lyspære» har to tilbakemeldinger og ingen merker. «Sette opp skriver» er Utført uten tilbakemelding, med merket hos Sofie og Jonas | – |
| Invariant 2.4–4.1 (T-6) | grupper, merker, «Marker som utført», telefonboks | uendret utenom det nye merket og tallene | – |
| Invariant T1 (T-6) | alle sider i `SIDER` | ingen «serious» eller «critical», og ingen vannrett rulling ved 320 px | – |

</frozen-after-approval>

## Code Map

- `app/oppdrag/models.py` -- ny `Tilbakemelding` etter `Interesse` (navngitt `UniqueConstraint`, `CheckConstraint`). `migrations/versions/0006_tidligere_hjelper.py` er mønster for 0007.
- `app/oppdrag/service.py`:
  - `GI_TILBAKEMELDING`
  - `merker_lagt_ut` og `merker_hjelper`. `lagt_ut_av` og `hjelper_med` må hente «har gitt» med en `exists` per oppdrag og om motparten er slettet, med et fast antall spørringer.
  - `melding_for_lang` (samme tekst), `domene.MELDING_MAKS`, `laas_gir_konflikt`, `_avvis` med `bruker_id`, og `opprett_oppdrag` som mønster for `begin_nested()` og `IntegrityError`.
- `app/identity/service.py` -- `hent_offentlige_brukere` (har `slettet`) og `SLETTET_BRUKER`.
- `app/core/domene.py` -- `eieform`. `app/core/tid.py` -- `vis_dag_maned`, ved siden av `vis_dato`. `app/core/render.py` -- filteret `dag_maned`.
- `app/core/kvittering.py` -- `tilbakemelding_gitt` med `{navn}` (eieform).
- `app/oppdrag/routes.py`:
  - `_vis_detaljer` (skjema eller gitt tilbakemelding, `vurdering` og `kommentar` ved 422) og `_tilbake_fra_detaljer`
  - ny POST etter `send_utfort`, etter mønsteret i `send_meld_interesse` (422)
- `app/oppdrag/templates/oppdrag/detaljer.html` -- blokken etter telefonboksen for begge parter. Interesseskjemaet er mønster for teller, feltfeil og oppsummering (`m.feltfeil`).
- `app/core/static/css/app.css` -- stjernene (DESIGN.md `star-rating`: 48 px, `primary` og `border`).
- `app/seed.py` -- `EKSEMPELOPPDRAG` («Sette opp skriver»), tilbakemeldingene etter `EKSEMPELFORLOP`, og at `bytt_ut_eksempeloppdrag` sletter `Tilbakemelding` før oppdragene (l. 468). Docstringen og `README.md` oppdateres.
- Tester:
  - `tests/conftest.py`: fabrikken `lag_tilbakemelding`
  - nye `tests/oppdrag/test_tilbakemelding.py` (HTTP) og `test_tilbakemelding_regler.py` (service)
  - `test_samtidighet.py`, `test_seed_og_admin.py`, `test_oversikt.py` (`SOFIES_TRE`), `test_utfort.py` og `test_trenger_handling.py` (Sofie og Jonas)
  - `tests/core/test_migrering.py` og `tests/e2e/test_t1.py` / `test_klientatferd.py`

## Tasks & Acceptance

**Execution:**
- [x] `app/oppdrag/models.py`, `migrations/versions/0007_tilbakemelding.py` -- tabellen med constraints og indekser. `downgrade` sletter den -- FR-20, AD-2, AR-12
- [x] `app/core/domene.py`, `app/core/tid.py`, `app/core/render.py` -- `eieform`, `vis_dag_maned` og `dag_maned`
- [x] `app/oppdrag/service.py`:
  - `TilbakemeldingVisning` (dataklasse med vurdering, kommentar, giver- og mottakernavn, rolle og dato)
  - `gi_tilbakemelding(db, id, *, giver_id, vurdering, kommentar) -> str` (gir mottakerens navn)
  - `gitt_tilbakemelding(db, id, giver_id) -> TilbakemeldingVisning | None`
  - merket i begge merkefunksjonene, og docstringen

  -- FR-18, FR-20, AD-2, AD-3, AD-16
- [x] `app/core/kvittering.py`, `app/oppdrag/routes.py`, `detaljer.html`, `app.css` -- skjemaet, 422, POST, kvitteringen og den gitte tilbakemeldingen -- FR-20, UX-DR17, UX-DR22, NFR-12
- [x] `app/seed.py`, `README.md` -- de to utførte oppdragene, og hva Kari, Nora, Sofie og Jonas ser -- NFR-2
- [x] `EXPERIENCE.md` og `epic-4-context.md` -- «Fra 4.2 (i koden)», og overskriften «Din tilbakemelding til …» som låst (var en antakelse i mockupen) -- planleggingsdokumentene holdes oppdatert
- [x] Tester:
  - én per rad i matrisen, og hver avvisning direkte mot serveren med «ingen endring» sjekket i databasen
  - samtidighet (to tråder, én rad) mot SQLite og Postgres
  - migreringen opp og ned
  - innsending etter utløpt innlogging
  - unike feltnavn i skjemaet

  -- FR-20, NFR-5, NFR-12
- [x] `tests/e2e/test_t1.py`, `test_klientatferd.py`:
  - `SIDER`: skjemaet (Jonas på «Sette opp skriver»), skjemaet med begge feilene, og den gitte tilbakemeldingen (Kari på «Bytte lyspære»)
  - piltastene velger stjerne og oppdaterer teksten
  - «Send» uten stjerner gir feilen

  -- NFR-6, NFR-7, SM-5

**Acceptance Criteria:**
- Gitt Jonas med seed, når han åpner «Sette opp skriver», velger 5 stjerner, skriver en kommentar og trykker «Send», så står kvitteringen «Takk! Tilbakemeldingen er lagt til i Sofie Lies profil.» og «Din tilbakemelding til Sofie Lie». Merket er borte hos ham, men står fortsatt hos Sofie.
- Gitt Kari med seed, når hun åpner «Bytte lyspære i taket», så står den gitte tilbakemeldingen til Nora og ikke noe skjema.

## Spec Change Log

## Review Triage Log

## Design Notes

T8 erstattet valideringsrekkefølgen nedenfor. Tilgang, status, tidligere innsending og aktiv mottaker sjekkes før feltvalidering. Mottakeren låses mot sletting mens tilbakemeldingen lagres. Se [T8](spec-t8-herding.md).

- **Rekkefølgen i `gi_tilbakemelding`:**
  1. Feltfeilene samles først i én `RegelBrudd` (vurdering, så kommentar).
  2. Så leses oppdraget. Den som ikke er part, får `FinnesIkke` ved en annen status enn Åpen, og ellers `Konflikt`.
  3. Så sjekkes status og slettet motpart, og raden settes inn i `begin_nested()`. `IntegrityError` blir `Konflikt`.

  Status Utført er endelig, så en lesing før innsettingen gir ingen kappløpsfeil.
- **Stjernene uten JS:**

  ```css
  .stjerner__valg:has(input:checked) .stjerne,
  .stjerner__valg:has(~ .stjerner__valg input:checked) .stjerne { fill: var(--color-primary); }
  .stjerner:has(#vurdering-4:checked) .stjerner__valgt--4 { display: block; }
  ```

## Verification

**Commands:**
- `uv run pytest` -- forventet: alle grønne
- `uv run pytest -m e2e` -- forventet: T1 og klienttestene grønne

**Resultat 2026-12-02:** 1 825 tester besto mot SQLite. Mot PostgreSQL 17 besto 1 823, og to SQLite-spesifikke tester ble hoppet over. Begge kjøringene verifiserte migrering 0007 opp og ned og samtidig innsending. Alle 322 Chromium-tester besto.

**Automatisk dekning:**

- [HTTP-tester](../../tests/oppdrag/test_tilbakemelding.py) dekker begge seed-flytene, feltfeil og beholdte verdier, avvisning uten dataskriving, utfylt skjema ved utløpt sesjon, beregnet mottaker, escaping og menytall for begge parter.
- [Servicetester](../../tests/oppdrag/test_tilbakemelding_regler.py), [samtidighetstesten](../../tests/oppdrag/test_samtidighet.py) og [migreringstesten](../../tests/core/test_migrering.py) dekker 500-tegnsgrensen, constraints, én rad etter to samtidige innsendinger og migrering opp og ned.
- T-6 er dekket av regresjonstestene for Mine oppdrag, fullføring og telefonboksen, samt [T1](../../tests/e2e/test_t1.py) for skjema, begge feltfeil og gitt tilbakemelding. [Klienttesten](../../tests/e2e/test_klientatferd.py) sjekker piltaster, stjernetekst, trykkflate og innsending med og uten JavaScript.

**Manual checks (if no CLI):**
- [ ] Tastatursjekk av stjernene (piltaster, fokusring), kommentaren og «Send». **Utsatt til story 6.1** (retro T-5).
