---
title: 'Story 4.1: Markere oppdraget som utført'
type: 'feature'
created: '2026-12-02'
status: 'done'
baseline_commit: 'feaeaac1278edfbb49bef069bea4a7f10813ad92'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-4-context.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G22-bernardo-kverno-moystad-nguyen-2026-11-07/EXPERIENCE.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Et oppdrag med Hjelper valgt kan ikke avsluttes. Det blir stående i Hjelper valgt for alltid, og utført arbeid teller aldri som erfaring. Merket «Er jobben gjort?» finnes ikke (FR-19, FR-18).

**Approach:**
- `marker_utfort` går gjennom `endre_status(hjelper_valgt → utfort)`. Hvem som kan markere og når, står i `WHERE` i den samme betingede `UPDATE`-en:
  - oppdragsgiveren når tidspunktet er passert (`utgatt`)
  - valgt hjelper fra kl. 00:00 norsk tid på datoen for tidspunktet
- Detaljene får «Marker som utført» som primærknapp, med dialog og en bekreftelsesside uten JS. Kvitteringen er «Oppdraget er markert som utført.».
- Før datoen ser valgt hjelper i stedet teksten «Du kan markere oppdraget som utført fra fredag 6. nov.».
- «Er jobben gjort?» blir et merke i `merker_lagt_ut` og `merker_hjelper`. Gruppene og menytallet følger med uten flere endringer.

**Beslutninger (anbefalt alternativ, delegert av Heidi 2026-12-02):**
- **URL:** `GET/POST /oppdrag/{id}/utfort` (`oppdrag.utfort`, `oppdrag.send_utfort`). POST gir 303 til detaljene med kvitteringen. Stien legges i `_SKJEMASTIER`.
- **Dialogen** er `bekreft_dialog("utfort-dialog", "Marker som utført?", "Det kan ikke angres.", …, "Ja, marker som utført", "Ikke ennå", gjelder="Gjelder «…».")`. Bekreftelsessiden har det samme: `h1` og `<title>` «Marker som utført?», og «Ikke ennå» lenker til detaljene. [ASSUMPTION] fjernes fra «Ja, marker som utført» og fra datoteksten i EXPERIENCE.
- **Avvisning:**
  - En bruker som ikke er part, gir 404 når status ikke er Åpen, og ellers `Konflikt`. Det er `_avvis` med `bruker_id`, som i andre handlinger.
  - En part som prøver for tidlig, eller ved feil status, får `Konflikt` («Oppdraget er endret. Last siden på nytt.») til detaljene. Slike forsøk kan bare komme fra en side som er utdatert eller forfalsket.
  - Bekreftelsessiden gir 404 når handlingen ikke er lov akkurat nå (`kan_markere_utfort`), som `kan_trekke_seg`.
- **Datoteksten** kommer fra en ny funksjon `tid.vis_dato`: ukedag med liten forbokstav, dag og måned som i `vis_tidspunkt`, og år bare når det ikke er i år («fredag 6. nov.»). Den sier aldri «i morgen».
- **«Er jobben gjort?» i detaljene** vises for begge parter når status er Hjelper valgt og tidspunktet er passert. For eieren står merket sammen med de andre merkene. For valgt hjelper står det over knappen. Merket er et handlingsmerke for begge parter (FR-18).
- **Plassering:**
  - Eieren: «Marker som utført» står først i `handlinger`, foran «Fjern hjelper» og «Avbryt oppdrag».
  - Valgt hjelper: knappen eller datoteksten står etter telefonboksen og foran «Trekk meg fra oppdraget».
- **Seed:** et nytt oppdrag hos Sofie, «Bære ut gammelt kjøleskap» (bærehjelp, 5006, for 1 dag siden kl. 15, 300 kr, lagt ut for 4 dager siden). Jonas er valgt hjelper, satt med `endre_status` som `utfort_av`, fordi `velg_hjelper` krever at tidspunktet ikke er passert. Det gir 15 oppdrag, som er taket i NFR-2, så 4.2 må gjenbruke et oppdrag og ikke legge til et nytt. Sofie og Jonas får menytallet 1, og Jonas åpner hjelper-fanen. Testene som har låst noe annet, oppdateres.

## Boundaries & Constraints

**Always:**
- **Ordrette tekster:** «Marker som utført», «Er jobben gjort?», «Oppdraget er markert som utført.», og i dialogen «Ja, marker som utført» og «Ikke ennå».
- **Én kilde:** grensene regnes bare i servicen, med `klokke.na()`, og spørringen og visningen bruker de samme funksjonene (AD-3, AD-9). Grensen kl. 00:00 regnes i Europe/Oslo.
- **Etter Utført:** oppdraget kan ikke redigeres eller avbrytes, og telefonboksen står fortsatt for begge parter (FR-16). Valgt hjelper ser situasjonen «Utført», og eieren ser status Utført i «Ferdige».
- **Teknikk:** alt virker uten JS. Skjemaet har bare `csrf_token` (AD-7). Ruta eier transaksjonen (AD-17), og «database is locked» gir `Konflikt`. Krav-ID-er står i commits og tester.

**Never:**
- Ingen tilbakemelding, og ingen «Gi tilbakemelding» (4.2).
- Ingen ny tabell, migrering eller kolonne.
- Ingen endring av reglene for melde, velge, fjerne, trekke seg eller avbryte.
- Ingen `|safe`, og ingen regler i JS.

## I/O & Edge-Case Matrix

Tidspunktet for oppdraget er fredag kl. 15 norsk tid, med mindre noe annet står.

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Hjelper før datoen | `sett_na` torsdag 23:59 | ingen knapp, men «Du kan markere oppdraget som utført fra fredag …». POST avvises | `Konflikt`, ingen endring |
| Hjelper på datoen | fredag 00:00 | «Marker som utført» (primær). POST gir Utført | – |
| Sommertid | tidspunkt søndag 28.03.2027 kl. 12 og søndag 25.10.2026 kl. 12, `sett_na` 23:59 og 00:00 lokal tid | samme grense som over, i norsk tid | – |
| Eier før passert | fredag 14:59 | ingen knapp og ikke merket. POST avvises | `Konflikt` |
| Eier passert | fredag 15:00 | merket «Er jobben gjort?» og «Marker som utført» først i handlingene | – |
| Bekreftelse | GET `/oppdrag/{id}/utfort` som part når det er lov | «Marker som utført?», «Det kan ikke angres.», «Gjelder «…».», knappene. Ellers 404 | 404 |
| Fullført | POST etter bekreftelse | 303 til detaljene, kvitteringen, status Utført, telefonboksen, ingen knapper | – |
| Ikke part | annen bruker, Hjelper valgt | 404, ingen endring | `FinnesIkke` |
| Feil status | Åpen, Avbrutt eller Utført | ingen endring | `Konflikt`, eller 404 for en som ikke er part |
| Samtidig | to POST fra begge parter | én overgang. Den andre får «Oppdraget er endret. Last siden på nytt.» | `Konflikt` |
| Mine oppdrag | Hjelper valgt, passert | «Er jobben gjort?» under «Trenger handling» i begge faner, og telt i menyen. Etterpå: «Utført» i «Ferdige» | – |
| Hjelper, passert | rad «Du er valgt» med merket | `aria-describedby` til merkelinja («Må gjøres: Er jobben gjort?») | – |
| Seed | `last_eksempeldata` | «Bære ut gammelt kjøleskap» med Hjelper valgt, passert. Sofie og Jonas ser merket | – |
| Invariant 2.4–3.5 (T-6) | grupper, merker, dialoger, telefonboks og «Trekk meg» | uendret utenom det nye merket og tallene | – |
| Invariant T1 (T-6) | alle sider i `SIDER` | ingen «serious» eller «critical», og ingen vannrett rulling ved 320 px | – |

</frozen-after-approval>

## Code Map

- `app/oppdrag/service.py`:
  - `endre_status` (l. 230) får `ekstra_vilkar: ColumnElement[bool] | None`, som legges i `WHERE`. Uten den er alt som før.
  - `_avvis` (l. 182) med `bruker_id` gir allerede 404 for den som ikke er part ved en annen status enn Åpen.
  - `merker_lagt_ut` (l. 1403) og `merker_hjelper` (l. 1698), og kallet i `hjelper_med` (l. 1781), som må få `tidspunkt` og `na`.
  - `VELG_HJELPER` og de andre konstantene (l. 1374), `hjelperen_gar` som mønster for `laas_gir_konflikt` og `kan_trekke_seg` (l. 669).
- `app/core/tid.py` -- `vis_dato` ved siden av `vis_tidspunkt` (`_UKEDAGER`, `_MANEDER`), `til_utc`, `OSLO`.
- `app/core/kvittering.py` -- `TEKSTER` får `markert_utfort`.
- `app/oppdrag/routes.py`:
  - `_SKJEMASTIER` (l. 553)
  - `_vis_detaljer` (l. 615): `kan_markere_utfort`, `utfort_fra` og `hjelper_merker`
  - nye ruter etter `send_trekk_meg` (l. 1062), etter mønsteret i `trekk_meg`
- `app/oppdrag/templates/oppdrag/detaljer.html` -- `handlinger` (eieren), blokken etter telefonboksen (hjelperen) og kommentaren øverst («Marker som utført kommer i Epic 4»). Ny `utfort.html` etter mønsteret i `velg.html`.
- `app/seed.py` -- `Eksempeloppdrag` får `hjelper_valgt: str | None`, i samme løkke som `utfort_av` (l. 400). Docstringen oppdateres.
- `README.md` -- testbrukerne og hva som kan prøves.
- Tester:
  - `tests/oppdrag/test_utfort.py` (ny) og `test_utfort_regler.py` (ny), med `lag_oppdrag` og `sett_na` fra `tests/conftest.py`, og `test_samtidighet.py` som mønster for samtidighet
  - `test_seed_og_admin.py`, og `test_trenger_handling.py` (l. 431, Jonas)
  - `tests/e2e/test_t1.py` (`SIDER`) og `test_klientatferd.py` (dialogen)

## Tasks & Acceptance

**Execution:**
- [x] `app/core/tid.py` -- `vis_dato(tidspunkt, *, na)` og `neste_midnatt(na) -> datetime` (start på neste dato i Oslo, aware UTC) -- AD-9
- [x] `app/oppdrag/service.py`:
  - `ER_JOBBEN_GJORT`
  - `ekstra_vilkar` i `endre_status`
  - `kan_markere_utfort(status, tidspunkt, *, er_eier, er_valgt_hjelper, na)`, `utfort_fra(tidspunkt) -> datetime`, `marker_utfort(db, id, *, bruker_id)` og `kan_markere(db, id, *, bruker_id) -> OppdragVisning` (404-reglene for bekreftelsessiden)
  - merket i begge merkefunksjonene, og docstringen

  -- FR-18, FR-19, AD-2, AD-3
- [x] `app/core/kvittering.py`, `app/oppdrag/routes.py`, `detaljer.html`, `utfort.html` -- knappene, datoteksten, merket, dialogen, bekreftelsessiden og POST -- FR-19, UX-DR18, UX-DR25, AR-28
- [x] `app/seed.py`, `README.md` -- det nye oppdraget og hva Sofie og Jonas ser -- NFR-2
- [x] `EXPERIENCE.md`, `epic-4-context.md` -- fjern de to [ASSUMPTION], og skriv «Fra 4.1 (i koden)» -- planleggingsdokumentene holdes oppdatert
- [x] Tester -- én per rad i matrisen. Grensene testes med `sett_na` på begge sider, også over sommertid. Hver avvisning testes direkte mot serveren, med «ingen endring» sjekket i databasen. Tester for samtidighet, seed (NFR-2), at det ikke går å redigere eller avbryte etter Utført, og at telefonnumrene ikke vises til andre -- FR-19, NFR-5
- [x] `tests/e2e/test_t1.py`, `test_klientatferd.py`:
  - `SIDER`: eierens detaljer med knappen (Sofie), hjelperens detaljer med knappen (Jonas), Jonas på «Sette sammen bokhylle» (datoteksten) og bekreftelsessiden
  - dialogen åpnes og lukkes med «Ikke ennå»

  -- NFR-6, NFR-7, NFR-8, SM-5

**Acceptance Criteria:**
- Gitt Jonas med seed, når han åpner «Bære ut gammelt kjøleskap», trykker «Marker som utført» og bekrefter, så står kvitteringen og status Utført. Oppdraget står som «Utført» under «Ferdige» hos ham og med status Utført hos Sofie, og ingen av dem har menytall for det.
- Gitt Jonas på «Sette sammen bokhylle» (om 2 dager), når han åpner detaljene, så står datoteksten med ukedagen og ingen knapp.

## Spec Change Log

## Review Triage Log

Review-runde 1 (2026-12-02): Blind Hunter (BH), Edge Case Hunter (EC) og Verification Gap (VG). VG fant ingen hull i verifiseringen. Ingen funn er intent_gap eller bad_spec, så det ble ingen tilbakeløkke.

| # | Lag | Funn | Verdikt | Begrunnelse | Rute |
|---|---|---|---|---|---|
| 1 | VG | Valgt hjelper som markerer uten JS, får «Tilbake» til `/mine-oppdrag` uten fane. `standardfane` åpner da «lagt ut», som er tom for Jonas | medium | Bekreftet i `_tilbake_fra_detaljer`. Grenen for den som ikke er eier, gir `oppdrag.mine` uten fane, og etter markeringen har Jonas ingen merker. «Trekk meg» hadde det samme | patch: den som ikke er eier, får `?fane=hjelper` etter skjemastiene |
| 2 | EC | `situasjon_hjelper` i detaljene gir `ValueError` og 500 når valgt hjelper ser et oppdrag med status Åpen | false | `valgt_hjelper_id` er aldri satt ved Åpen. Den eneste overgangen `hjelper_valgt → apen` er `hjelperen_gar`, som nullstiller den, og `apen → avbrutt` setter den ikke | avvist |
| 3 | BH | Specen er `in-review`, mens sprint-status er `in-progress` | false | Sprint-status settes til `review` i steg 5, før commit | avvist |
| 4 | BH | Filteret heter `dato`, mens spinen og AR-19 kaller det `dato_kort` | low | Koden og arkitekturen ville spriket, og en direkte retting holder | patch: omdøpt til `dato_kort` |
| 5 | BH | «Er valgt hjelper» regnes ulikt i `_vis_detaljer` og `kan_markere` | low | Kan ikke nås, fordi eieren ikke kan melde interesse (FR-12). Det er likevel to uttrykk for én regel, og en direkte retting holder | patch: samme uttrykk |
| 6 | BH | Ekvivalensen `utfort_fra`/`hjelper_kan_markere` testes bare utenom sommertid | low | Er riktig, og parametriseringen er en direkte retting | patch: `SOMMERTID` |
| 7 | BH | Punktumet etter datoen avgjøres i malen | low | Virker («nov.» og «mars 2027.» er testet). Å flytte det til Python er mer enn en direkte retting | avvist |
| 8 | BH | «For tidlig» gir en misvisende konflikttekst | low | Beslutning i specen: slike forsøk kommer bare fra en side som er utdatert eller forfalsket, og knappen vises ikke | avvist |
| 9 | BH | Hvilket oppdrag 4.2 skal gjenbruke i seed, er ikke bestemt | false | Det er planlegging for 4.2, ikke en feil her. Specen og seed sier at taket er nådd | avvist |
| 10 | BH | `test_tallet_0_uten_merker` har en løkke med ett element og mindre dekning | low | Bare kosmetisk. Jonas og Sofie dekkes av de nye testene for menytallet | avvist |
| 11 | BH | Død gren i `test_feil_status` | low | Linja over gir allerede `Konflikt` | patch: slettet |
| 12 | BH | Hele storyen er én ukommittert endring | false | Commitene lages i steg 5, delt etter lag | avvist |
| 13 | BH | Seed-feltet `hjelper_valgt` kan forveksles med statusverdien | low | Direkte omdøping | patch: `valgt_etter_tidspunktet` |
| 14 | BH | Eierens vei uten JS har ingen E2E | low | Er dekket over HTTP (`test_sofie_markerer_som_utfort`, `test_bekreftelsessiden`). E2E-en er mer enn en direkte retting | avvist |
| 15 | VG | Ingen hull i verifiseringen (sporet: `ekstra_vilkar`, enighet mellom `WHERE` og regelen, merkene, seed, `_SKJEMASTIER`, `tid`) | – | Ingen handling | – |

## Design Notes

- **Vilkåret i `WHERE`:** valgt hjelper kan markere når datoen for tidspunktet i Oslo er i dag eller tidligere, altså `tidspunkt < neste_midnatt(na)`. Det er én sammenligning med en konstant, så SQLite og Postgres oppfører seg likt, og et skifte til eller fra sommertid går ikke ut over midnatt.

  ```python
  or_(and_(Oppdrag.oppdragsgiver_id == bruker_id, utgatt(Oppdrag.tidspunkt, na=na)),
      and_(Oppdrag.valgt_hjelper_id == bruker_id, Oppdrag.tidspunkt < tid.neste_midnatt(na)))
  ```

- **`utfort_fra(tidspunkt)`** er midnatt på datoen i Oslo og gir datoteksten. `kan_markere_utfort` er den samme regelen i Python, og en test sjekker at den og `WHERE` er enige.

## Verification

**Commands:**
- `uv run pytest` -- forventet: alle grønne
- `uv run pytest -m e2e` -- forventet: T1 og klienttestene er grønne

**Manual checks (if no CLI):**
- [ ] Tastatursjekk av knappen, dialogen og bekreftelsessiden. **Utsatt til story 6.1** (retro T-5).
