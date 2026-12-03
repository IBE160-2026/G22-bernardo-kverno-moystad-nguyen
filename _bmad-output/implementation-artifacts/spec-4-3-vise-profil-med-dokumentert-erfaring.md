---
title: 'Story 4.3 – Vise profil med dokumentert erfaring'
type: 'feature'
created: '2026-12-02'
status: 'done'
route: 'dispatch'
baseline_commit: '91742f7139689aa748c74f863e2cba033686477b'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent">

## Intent

Hjelpere skal kunne vise dokumentert erfaring på profilen. Bygg videre på eksisterende profilsider og tilbakemeldingene fra 4.2 (FR-21, FR-9, FR-14, NFR-2, AR-13, AR-24, UX-DR9/17/21/29).

## Boundaries & Constraints

Malene får én personvernbegrenset profilmodell. Behold eksisterende innloggingskrav, tilgang og profiladresser. Vis fritekst med Jinja-autoescaping. Redigering kommer i 4.4. Vis den sekundære «Rediger profil»-knappen deaktivert til redigeringsruten finnes. Kontosletting kommer i 4.5.

## I/O & Edge-Case Matrix

| Gitt | Når | Så |
|---|---|---|
| Egen eller andres profil | Innlogget bruker åpner siden | Navn, postnummer og poststed, eventuelt «om meg», riktig sidetittel. Egen profil har «Rediger profil» og «Logg ut» under stedet |
| Erfaring fra ulike roller og statuser | Profil og eksisterende kort vises | Bare Utført som valgt hjelper teller per kategori. Alle mottatte vurderinger teller i snittet. FR-9 og FR-14 viser samme tekst, med én desimal og komma |
| Flere mottatte vurderinger | Listen vises | Nyeste først, med vurdering, kommentar, lenket giver, norsk dato og profileierens rolle. Slettet giver vises som tekst. Stjernene er skjult for hjelpemidler og teksten bærer verdien |
| Tom profil | Profilen vises | «Ingen vurderinger ennå» og «Ingen fullførte oppdrag ennå». Tom «om meg» utelates |
| Personfelt og fritekst | Profilen rendres | Telefon, e-post og fødselsdato holdes utenfor modellen og HTML. Fritekst er tekst. Alle profiler har forbeholdet fra FR-21 |
| Lastede eksempeldata | NFR-2-testen kjøres | Minst 6 brukere i 2–3 postnumre og 10–15 oppdrag. Åpne i alle kategorier, flere interesserte, Hjelper valgt før og etter tidspunktet, Utført med og uten tilbakemelding, Avbrutt, utgått og brukere med og uten vurderinger |

</frozen-after-approval>

## Code Map

- `app/identity/service.py` har `OffentligBruker` og batchet giveroppslag. `app/profil/routes.py` har autentisering, egen-ID-redirect og 404.
- `app/oppdrag/service.py` har `erfaring`, allerede brukt i oppdragsgiverblokken og interessertlisten. Story 4.2 leverte `Tilbakemelding`.
- `app/core/domene.py` og `app/core/tid.py` har vurderings- og datotekster. `tests/profil/test_profil.py`, `tests/e2e/test_t1.py` og `tests/test_seed_og_admin.py` har grunnleggende dekning.

## Tasks & Acceptance

T8 presiserte avrundingen. Antall fylte stjerner rundes fra snittet som vises med én desimal (4,45 → 4,5 → 5). Se [T8](spec-t8-herding.md).

**Execution**

- [x] `app/identity/models.py` og `migrations/versions/0008_om_meg.py` får nullable `om_meg` på opptil 500 tegn. Test oppgradering med eksisterende brukere.
- [x] `app/oppdrag/service.py` summerer kategorier og vurderinger i én batchet spørring uten kryssprodukt. Legg til trygg projeksjon av mottatte tilbakemeldinger med stabil sortering.
- [x] `app/identity/service.py`, `app/profil/service.py`, `app/profil/routes.py` og profilmalene bygger og viser profilmodellen. Gjenbruk utlogging, datoformat og vurderingstekst. Rund stjerner til nærmeste hele med 0,5 opp.
- [x] `tests/profil/test_profil.py`, `tests/oppdrag/`, `tests/test_seed_og_admin.py` og `tests/e2e/test_t1.py` dekker matrisen. Kjør T1 for eksisterende profilsider.
- [x] `README.md` beskriver hvordan seed viser erfaring og tomtilstander.

**Acceptance Criteria**

- Gitt en tilbakemelding som sendes gjennom 4.2, når mottakerens profil åpnes, så vises den nye kommentaren og det oppdaterte snittet.
- Gitt snitt på 4,4 eller 4,9, når profilen vises, så vises henholdsvis fire og fem fylte stjerner med samme snitt i teksten.

## Implementation Notes

- Profilen bygger snitt og antall fra de samme radene som vises. Oppdragsflatene bruker den felles batchede beregningen i `erfaring` og samme tekstformatering.
- Migrering 0008 beholder eksisterende brukerrader. «Rediger profil» vises deaktivert fram til 4.4.

## Spec Change Log

## Review Triage Log

| Gjennomgang | Funn | Vurdering og resultat |
|---|---|---|
| Blind | Snitt og liste kan leses før og etter samme innsending | medium. Bruk samme listegrunnlag for profilens snitt og antall |
| Blind | Giveroppslaget henter brukerraden med private felter | low. Gjenbrukt offentlig projeksjon avgjør hva som passerer tjenestegrensen. Private felt når ikke malen |
| Blind | Stjerneavstand, omriss og skriftvekt avviker fra designet | low. Bruk verdiene fra DESIGN.md |
| Blind | Sprintstatus er fortsatt in-progress under BMAD-review | false. Present-steget synkroniserer til review |
| Blind | AR-24-testen mangler giver i profilene den sjekker | medium. Legg til en tilbakemelding og sjekk personfeltene med givergrenen i bruk |
| Blind | Testen på tvers av flater bruker heltallssnitt | low. Felles formatter og kilde er dekket av FR-9/14-testene og egne tester for desimaler og flertall |
| Blind | Smalbredde testes med korte seed-tekster | low. Tekstfeltene har eksplisitt tekstbryting for lange ord. Ingen konkret overflyt påvist |
| Kanttilfeller | PostgreSQL kan gi en ny kommentar med gammelt snitt | medium. Samme årsak som første funn. Dekk med simulert samtidighet |
| Kanttilfeller | SQLite håndhever ikke VARCHAR-lengden | low. 4.3 har ingen skriveflyt for feltet. Validering av 500 tegn hører til FR-22 i 4.4 |
| Verifisering | T1 oppdager ikke om synlig stjernefyll forsvinner | medium. Verifiser beregnet SVG-fyll i nettleseren |

## Verification

- SQLite besto 1 833 tester. PostgreSQL 17 besto 1 831 tester med to SQLite-spesifikke tester hoppet over. Lokale tempmapper ble brukt for pytest.
- Chromium besto 326 tester, inkludert axe, 320 px, beregnet stjernefyll og profiloppdatering etter innsending.
