---
title: 'Story 4.5 – Slette egen konto'
type: 'feature'
created: '2026-12-03'
status: 'done'
route: 'dispatch'
baseline_commit: 'd0ceb3c6663ef6548e1a0583dc49db133d149cda'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Brukeren kan ikke slette kontoen sin. Personopplysningene blir liggende for alltid, og en direkte lenke til profilen til en slettet bruker gir bare 404.

**Approach:** En egen side `/profil/slett` (GET viser, POST sletter) som krever passord og sletter innlogget brukers konto. `profil/service.slett_konto` gjør dette i én transaksjon: identity lager gravsteinen og sletter sesjonene, og oppdrag behandler dataene etter tabellen i FR-4. `app.admin slett-konto <e-post>` bruker den samme funksjonen (FR-4, FR-17, FR-18, FR-20, FR-21, FR-27, NFR-5, NFR-9, AR-9, AR-18, AR-25, AR-31, UX-DR21, UX-DR29).

## Boundaries & Constraints

**Always:** Siden følger mockupen `key-slett-konto.html` ordrett: `h1` «Slett konto», «Når kontoen er slettet, kan du ikke angre.», listene «Dette slettes» og «Dette blir stående», feltet Passord (`current-password`, «Vis passord», hjelpeteksten «Skriv passordet ditt for å bekrefte.»), primærknappen «Slett kontoen min» og tekstlenka «Tilbake til profilen». `<title>` er «Slett konto – Nabolagshelten», med «Feil: » foran ved feil, og aktivt menyvalg er «Profil». Feil passord gir 422 med «Passordet er feil. Kontoen er ikke slettet.» i feiloppsummeringen og ved feltet. Feltet tømmes, og ingenting slettes. Et tomt felt gir «Skriv passordet ditt.». Riktig passord gir 303 til `/logg-inn` med «Kontoen din er slettet.», og sesjonscookien slettes. Gravsteinen beholder id-en, setter navn, e-post, passord-hash, telefon, postnummer, fødselsdato og «om meg» til NULL og setter `slettet_tidspunkt`. Alle sesjoner for brukeren og alle rader i `innloggingsforsok` for e-posten slettes. Oppdragsdataene behandles etter tabellen i FR-4, og der valgt hjelper går, skjer det gjennom `hjelperen_gar(..., arsak="slettet")`. Egen profil får lenka «Slett konto» nederst. `/profil/{id}` for en slettet bruker gir 410 med `h1` «Slettet bruker», teksten «Denne brukeren har slettet kontoen sin.», lenke til oversikten og `<title>` «Slettet bruker – Nabolagshelten». Ruta eier transaksjonen.

**Never:** Ingen migrering, fordi alle personfeltene alt kan være NULL. Bruker-id tas aldri fra skjemaet. Ingen `ON DELETE CASCADE`. Barneradene slettes eksplisitt før oppdraget. Tilbakemeldinger brukeren har gitt, endres ikke. Admin-kommandoen skriver aldri ut e-post eller navn.

**Beslutning (anbefalt, delegert av Heidi):** Et feil passord på slettesiden telles som et mislykket innloggingsforsøk for e-posten. Ved 5 forsøk på 15 minutter gir siden «For mange mislykkede forsøk. Prøv igjen om 15 minutter.» uten passordsjekk, som FR-2. En `Konflikt` under slettingen (en part endret et av oppdragene samtidig) ruller alt tilbake og gir 303 til `/profil/slett` med feilmeldingen «Noe ble endret mens kontoen ble slettet. Kontoen er ikke slettet. Prøv igjen.». Kommer en ny innsending etter at kontoen alt er slettet (dobbeltklikk), gir den det samme svaret som en vellykket sletting.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Vise | Amir åpner `/profil/slett` | Siden etter Always | Ikke innlogget gir innloggingssiden |
| Feil passord | `passord=feil` | 422, feilen vises, raden i `innloggingsforsok` er lagret | Ingenting annet endres |
| Sperret | 5 feil på 15 min | 422 med teksten for for mange forsøk | Ingen bcrypt, ingenting slettes |
| Riktig passord | Amir har alle situasjonene i FR-4 | 303 med kvittering. Databasen inneholder ikke lenger den gamle e-posten eller telefonnummeret. Tabellen i FR-4 er utført (se AC) | N/A |
| Annen bruker | Kari poster `passord=<Amirs>` og `bruker_id=<Amir>` | 422, begge kontoene er uendret | Bruker-id fra sesjonen |
| Dobbel innsending | Samme POST to ganger | Samme sluttilstand og svar, ingen 500 | Andre gang er sesjonen borte: 401-mønsteret, eller samme redirect |
| Feil til slutt | Siste steg kaster med vilje | Ingenting er endret | Hele transaksjonen rulles tilbake |
| Ny registrering | Amirs gamle e-post | Ny konto med ny id og uten data. Det gamle passordet logger ikke inn | N/A |
| Admin | `slett-konto amir@…` + `ja` | Samme sluttilstand som via siden | Ukjent eller slettet bruker: «Fant ingen aktiv bruker …», kode 1 |

</frozen-after-approval>

## Code Map

- `app/identity/service.py` -- `sjekk_passord`, `_rydd_gamle_forsok`, `antall_mislykkede`, `MAKS_MISLYKKEDE`, `FOR_MANGE_FORSOK`, `SKRIV_PASSORD`, `sett_nytt_passord` (mønsteret for sesjoner og forsøk), `oppdater_profil` (betinget `UPDATE` med `rowcount`). `visningsnavn` og `SLETTET_BRUKER` finnes alt.
- `app/oppdrag/service.py` -- `endre_status` (eneste statusendring), `hjelperen_gar`, `slett_bilde`, `KONFLIKT`. `_nyeste_arsak(bruker_id)` brukes bare av `hjelper_med` og må filtrere bort `arsak='slettet'` (deferred fra 3.4). `skal_gi_tilbakemelding`, `telefon_for_motpart`, `brukerkort` og `mottatte_tilbakemeldinger` skjuler allerede en slettet motpart. Det skal ikke endres.
- `app/profil/service.py` -- legg `slett_konto` her (AD-8). `app/profil/routes.py` -- `send_rediger` er mønsteret for POST, og de nye rutene står før `{bruker_id:int}`. `vis_profil` gir 404 for en slettet bruker i dag.
- `app/identity/routes.py:187` og `app/core/sesjon.py` -- `slett_sesjonscookie` og `sett_kvittering` etter `logg_ut`. `identity/logg_inn.html` er mønsteret for passordfeltet med `data-vis-passord`.
- `app/core/kvittering.py` -- `TEKSTER` og `FEILMELDINGER`.
- `app/admin.py` -- `nytt_passord` er mønsteret (database først, `ja`, `sesjonsfabrikk`), og docstringen lover `slett-konto`.
- `app/seed.py` -- endres ikke. `tests/conftest.py` har `lag_bruker`, `lag_oppdrag`, `lag_interesse`, `lag_bilde`, `lag_tilbakemelding`, `logg_inn_som` og `TidligereHjelper` fra modellen.
- Tester som må endres: `tests/profil/test_profil.py::test_slettet_bruker_gir_404` (blir 410), `tests/oppdrag/test_grunnsider.py:148` (tillat `/profil/slett` på `/profil`), AR-24-testen (ta med `profil.slett`) og `tests/e2e/test_t1.py` (`SIDER` og docstringen).

## Tasks & Acceptance

**Execution:**
- [x] `app/identity/service.py` -- `bekreft_passord(db, bruker_id, passord) -> str | None` (feiltekst eller `None`, lagrer feil forsøk), `finn_aktiv_bruker_id(db, epost)` og `slett_personopplysninger(db, bruker_id)` (gravstein med `slettet_tidspunkt IS NULL` i `WHERE`, ellers `FinnesIkke`, og så sesjoner og forsøk) -- identity eier `bruker` og `sesjon`.
- [x] `app/oppdrag/service.py` -- `behandle_slettet_konto(db, bruker_id)` etter tabellen i FR-4, i denne rekkefølgen: samle egne Åpne og Avbrutte og slett dem med barna, avbryt egne med Hjelper valgt med `endre_status`, slett bildet på egne som er igjen, kjør `hjelperen_gar(slettet)` der brukeren er valgt hjelper, og slett så meldte interesser og mottatte tilbakemeldinger. Filteret i `_nyeste_arsak` -- oppdrag eier tabellene.
- [x] `app/profil/service.py` -- `slett_konto(db, bruker_id)`: først `slett_personopplysninger`, så `behandle_slettet_konto`. Committer aldri.
- [x] `app/core/kvittering.py` -- `konto_slettet` og feilmeldingen `konto_ikke_slettet`.
- [x] `app/profil/routes.py` og malene `slett.html`, `slettet.html`, `vis.html` -- rutene etter Always og Beslutning, lenka nederst og 410-siden.
- [x] `app/admin.py` -- `slett-konto <e-post>`, som `nytt-passord`, men uten passord. Kaller `slett_konto`.
- [x] `tests/profil/test_slette_konto.py` -- alle radene i matrisen. Én test bygger alle radene i FR-4-tabellen og sjekker hver av dem, også `oppdragsbilde` og «Hjelperen trakk seg» hos oppdragsgiveren. Tester at «Slettet bruker» står uten lenke og uten telefon i detaljene, i «Mine oppdrag» og i tilbakemeldingene, og at «Gi tilbakemelding» er borte. En rollback-test patcher `behandle_slettet_konto` til å kaste etter at den har kjørt og sammenligner alle tabellene før og etter (SQLite lokalt, Postgres i CI). Sperren og «Oppdrag jeg hjelper med» for hjelperen hos en slettet oppdragsgiver (ingen 500) testes også.
- [x] `tests/test_seed_og_admin.py` -- `slett-konto`: vellykket, ikke `ja`, ukjent eller slettet, og ingen e-post i utskriften.
- [x] `tests/e2e/test_t1.py` -- `slett-konto`, `slett-konto-feil`, `konto-slettet` (innloggingssiden med kvittering) og `slettet-bruker`.
- [x] `README.md` og `_bmad-output/implementation-artifacts/deferred-work.md` -- fjern «før story 4.5», beskriv flyten og `slett-konto`, og løs de to punktene for 4.5.

**Acceptance Criteria:**
- Gitt Amir som oppdragsgiver og hjelper i alle situasjonene i FR-4, når kontoen slettes, så er egne Åpne og Avbrutte oppdrag borte med interesser, bilder og `tidligere_hjelper`, egne med Hjelper valgt er Avbrutt uten bilde og uten telefon, utførte er beholdt uten bilde og teller fortsatt i den andre partens profil, oppdrag der han var valgt hjelper ved Hjelper valgt er Åpne med «Hjelperen trakk seg», interessene hans er borte, tilbakemeldingene han har gitt, står med «Slettet bruker», og de han har fått, er borte (FR-4, FR-17, FR-18, FR-27).
- Gitt at sesjonen er utløpt, når skjemaet sendes, så gjelder 401-mønsteret fra story 2.6, og ingenting slettes.

## Implementation Notes

- Specen er på omtrent 3 000 tokens, over grensen på 1 600. **Beslutning (anbefalt, delegert av Heidi):** behold hele specen. Det er ett brukermål, og en oppdeling ville skilt siden, FR-4-tabellen og admin-kommandoen, som skal bruke den samme servicefunksjonen. Sjekkpunkt 1 er godkjent etter fullmakten for Epic 4.

## Spec Change Log

## Review Triage Log

| Gjennomgang | Funn | Vurdering og resultat |
|---|---|---|
| Verifisering | Sjekken av `rowcount` i `_slett_egne_apne_og_avbrutte` har ingen test. Fjernes den, består alt | medium (fra verifiseringslaget). Patch: test med hook som endrer status mellom SELECT og UPDATE |
| Verifisering og blind | `except Konflikt` og `except FinnesIkke` i `slett_konto_kommando` testes ikke | medium. Grenene kan fjernes uten at noe feiler. Patch: parametrisert admin-test |
| Blind | Stien med `lag_motor` i `slett-konto` er ikke testet | low. Den er identisk med `nytt-passord`, og feilen ville møtt utviklere sjelden. Avvist |
| Verifisering og kanttilfeller | Admin: «database is locked» i `slett_personopplysninger` ligger utenfor `laas_gir_konflikt` og gir traceback, og den kan vise e-posten i bind-parameterne | low. Bekreftet: bare `behandle_slettet_konto` og ruta har `laas_gir_konflikt`. Patch: pakk transaksjonen i admin inn i `laas_gir_konflikt`. Andre databasefeil (brutt tilkobling) avvises |
| Kanttilfeller og blind | Samtidige endringer etter SELECT-ene: hjelperen trekker seg mellom steg 1 og 2 (et eget oppdrag blir Åpent og står igjen hos gravsteinen), eller `velg_hjelper` velger brukeren etter steg 4 (Hjelper valgt med slettet hjelper) | medium. Bekreftet ved å følge `hjelperen_gar` og `velg_hjelper`: ingen av dem låser `bruker`-raden. Patch: sluttsjekk i `behandle_slettet_konto` som gir `Konflikt` når brukeren fortsatt eier Åpne oppdrag eller oppdrag med Hjelper valgt, eller er valgt hjelper ved Hjelper valgt. Interesser fra gravsteinen er akseptert i Design Notes |
| Kanttilfeller | Ctrl-C/EOF ved `ja`-spørsmålet gir traceback | low. Vanlig oppførsel for kommandolinjeverktøy, og det samme i `nytt-passord`. Avvist |
| Blind | Forklaringen plasserer Hjelper valgt under «Dette slettes» og nevner ikke at tittel og beskrivelse blir stående | low. Teksten er ordrett fra mockupen, som Always krever. Rettingen ville endret specen. Avvist |
| Blind | README-gjennomgangen kan ikke vise FR-4-utfallene, fordi Amir ikke har data i seed | medium. Bekreftet i `app/seed.py`. Patch: forberedende steg (Amir melder interesse, Kari velger ham) |
| Blind | README sier ikke hvordan gruppen sjekker at en manuell sletting kommer fra eieren | low, direkte retting. Patch: én setning om svar fra den registrerte e-posten |
| Blind | Admin ber om `ja` før oppslaget og viser ikke hvilken konto det gjelder | low. Bruker-id sier ikke operatøren noe, og en visning ville trengt flere greiner. Avvist |
| Blind | `konto_ikke_slettet` står under «Ordrett fra EXPERIENCE.md» uten å finnes der, og kommentaren ved `konto_slettet` peker til feil avsnitt | low. Bekreftet: «Kontoen din er slettet.» står i «Tekster som mangler i kildene – forslag». Kommentaren ved `PASSORD_FEIL_SLETTING` er riktig. Patch: kommentaren, og ny rad i EXPERIENCE.md |
| Blind | Docstringen i ruta sier at dobbel innsending gir samme svar, men et vanlig dobbeltklikk gir 401-siden | low. Bekreftet av `test_dobbel_innsending`. Patch: rett docstringen |
| Blind | axe kjøres ikke på «Slettet bruker» i detaljene og i «Mine oppdrag» | low. Markupen uten lenke finnes fra story 3.2 (`brukerkort`), og T1-kravet i DoD dekkes av 410-siden. Avvist |
| Blind | AR-24-påstanden viser bare at ruta finnes | false. Løkka går gjennom alle GET-rutene i `alle_ruter`, også `/profil/slett`, og sjekker personopplysningene. Påstanden er bare en vakt |

## Design Notes

Rekkefølgen i `behandle_slettet_konto` er viktig: egne Åpne og Avbrutte samles før Hjelper valgt avbrytes, ellers slettes de nylig avbrutte. Gravsteinen settes først, slik at to samtidige slettinger serialiseres på `bruker`-raden og den andre får `FinnesIkke`. En interesse eller tilbakemelding som en annen forespørsel lagrer midt i slettingen, kan bli stående mot gravsteinen. Den vises da som «Slettet bruker», så det er akseptert.

## Verification

**Commands:**
- `uv run pytest` -- expected: alle tester består (SQLite).
- `uv run pytest` med `TEST_DATABASE_URL` mot Postgres 17 -- expected: grønt (ellers i CI).
- `uv run pytest -m e2e` -- expected: T1 grønn, også de fire nye sidene.

**Resultat:** Etter rettingene fra review består 1 894 tester på SQLite og 347 i Chromium, inkludert axe og 320 px for de fire nye T1-sidene. Før rettingene besto 1 888 tester mot Postgres 17 i en lokal container, og 2 som bare gjelder SQLite, ble hoppet over. Etter rettingene kjøres Postgres i CI.
