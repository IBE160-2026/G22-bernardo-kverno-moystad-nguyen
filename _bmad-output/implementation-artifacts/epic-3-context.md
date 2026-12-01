# Epic 3 Context: Interesse, valg av hjelper og Mine oppdrag

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Epic 3 gjør markedsplassen fra Epic 2 til en avtale mellom to personer. Hjelperen (Amir) melder interesse med en kort melding og kan trekke den. Oppdragsgiveren (Kari) ser de interesserte med erfaring, velger én av dem, og først da ser de hverandres telefonnummer. Hjelperen kan fjernes eller trekke seg, og oppdraget blir da åpent igjen. Uten varsler er «Mine oppdrag» stedet brukeren ser endringer. Siden får derfor to faner, én situasjon per oppdrag for hjelperen, merker, tre grupper og et tall i menyen som teller det som venter. Epic 3 skal være ferdig tirsdag 8. desember. Hvis ikke, kuttes story 4.4 (redigere profil).

## Stories

- Story 3.1: Melde og trekke interesse
- Story 3.2: Se de interesserte
- Story 3.3: Velge hjelper og dele telefonnummer
- Story 3.4: Fjerne hjelper eller trekke seg
- Story 3.5: «Trenger handling», grupper og tall i menyen

## Requirements & Constraints

- **Melde interesse (FR-12):** bare på et åpent oppdrag som ikke er passert, og ikke på eget oppdrag. Én interesse per bruker og oppdrag. Meldingen er valgfri, høyst 500 tegn, med teller. En hjelper som er fjernet fra oppdraget, kan ikke melde interesse igjen, men en som trakk seg selv, kan det.
- **Trekke interesse (FR-13):** bare mens status er Åpen og tidspunktet ikke er passert. Etterpå kan brukeren melde interesse på nytt.
- **Se interesserte (FR-14):** bare for oppdragsgiveren. Hver rad har navn, erfaring («12 fullførte oppdrag · 4,9 av 5, 11 vurderinger» eller «Ingen vurderinger ennå»), meldingen, «Se profil» og eventuelt merket «Meldt før endring». Eldste interesse først. Ingen interesserte gir en tomtilstand.
- **Velge hjelper (FR-15):** bare oppdragsgiveren, bare fra Åpen, ikke etter tidspunktet, og bare blant dem som har meldt interesse. Krever bekreftelse. Status blir Hjelper valgt, og oppdraget forsvinner fra oversikten. Dobbeltklikk eller to faner gir aldri to valgte hjelpere.
- **Telefonnummer (FR-16):** vises bare for oppdragsgiveren og valgt hjelper, og bare ved Hjelper valgt eller Utført. Skjules når hjelperen går eller oppdraget avbrytes. Testen for personopplysninger i HTML skal også dekke de nye sidene.
- **Fjerne og trekke seg (FR-17):** bare ved Hjelper valgt og bare av de to partene, med bekreftelse. Status blir Åpen, den valgte hjelperens interesse slettes, og de andre beholdes.
- **Avbryte fra Hjelper valgt (FR-7):** telefonnumrene skjules, men koblingen til valgt hjelper beholdes. Hjelperen kan åpne detaljene uten telefonnumre.
- **Mine oppdrag (FR-18, NFR-11):** situasjonstabellen, merkelista, gruppene og sorteringen i FR-18 gjelder ordrett. Har brukeren både trukket seg og blitt fjernet, gjelder det som skjedde sist. Situasjoner er ikke merker. Menytallet er antall oppdrag under «Trenger handling» i begge fanene, og et oppdrag med flere merker telles én gang.
- **Definition of Done for hver story:** som i Epic 2. Hver regel testes direkte mot serveren, også dobbel innsending (NFR-5), og tekst vises alltid som tekst (NFR-12). Nye sider og begge fanene, også tom fane, er med i T1. Seed dekker et oppdrag med flere interesserte, en interesse meldt før en endring og et oppdrag med Hjelper valgt (NFR-2). Krav-ID-er står i commits og tester. Story 3.5 har en test per rad i situasjonstabellen og per merke.

## Technical Decisions

- **Slice og tabeller:** alt ligger i `app/oppdrag`. Epic 3 legger til tabellene `interesse` (unik `(oppdrag_id, bruker_id)`, `opprettet`, melding) og `tidligere_hjelper(oppdrag_id, bruker_id, arsak, tidspunkt)` med `arsak` i `fjernet | trakk_seg | slettet` og uten unik-constraint. Én Alembic-migrering. Ingen `ON DELETE CASCADE`: servicen sletter barneradene selv. `oppdrag.valgt_hjelper_id` finnes allerede.
- **Atomiske skrivinger (AD-2):** statusendringer går gjennom `endre_status`. Å melde og trekke interesse er også statusavhengig og starter med `UPDATE oppdrag SET versjon = versjon + 1 WHERE id, status, (tidspunkt > :na)`. Sjekker mot andre tabeller (interessen finnes, `tidligere_hjelper`) kommer etter `UPDATE`-en. Brudd på unik-constraint fanges med SAVEPOINT og blir `RegelBrudd` eller `Konflikt`. Testen med samtidige forespørsler (FR-15) kjøres mot SQLite og Postgres.
- **Når hjelperen går:** bare overgangen `hjelper_valgt → apen` skriver `tidligere_hjelper` og sletter den valgte hjelperens interesse. FR-17 og senere FR-4 (slette konto) kaller den samme overgangen.
- **Avledet tilstand (AD-3):** situasjoner, merker, menytall og om telefonnummeret vises, beregnes ved lesing, med én funksjon hver i `oppdrag/service.py`. «Fjernet» betyr at det finnes en rad med `arsak='fjernet'`. «Hjelperen trakk seg» betyr status `apen` og at den nyeste raden har `trakk_seg` eller `slettet`. «Meldt før endring» betyr `interesse.opprettet < oppdrag.vesentlig_endret`. Testes med `sett_na` på begge sider av tidspunktet.
- **Personopplysninger (AD-16):** malen får aldri `bruker`-objekter, bare `OffentligBruker`. Telefonnummeret kommer bare fra `telefon_for_motpart(db, oppdrag, seer)`.
- **Erfaring:** interessertlista henter erfaring med `erfaring(db, bruker_ids)` i én spørring. Snittet er `None` til Epic 4.
- **URL-er:** handlingene følger `/oppdrag/{id:int}/<handling>`, der GET viser bekreftelsessiden og POST utfører. Fanene er `/mine-oppdrag?fane=…`. Nye feil- og kvitteringstekster registreres i `core/kvittering.py`, som avviser ukjente tekster.
- **Skjemaer (AD-7):** ingen skjema skal ha gjentatte feltnavn, og ingen felt begynner med `_`. 401-siden fra story 2.6 beholder bare siste verdi per navn. Dialogenes skjulte felt må følge samme regel.

## UX & Interaction Patterns

- **Detaljer etter rolle og status:** tabellen i EXPERIENCE avgjør hva som står nederst på siden. Den interesserte ser «Du har meldt interesse. Under Mine oppdrag ser du om Kari har valgt deg.» og «Trekk interessen». Etter tidspunktet står bare «Tidspunktet er passert.». En fjernet hjelper ser «Du er ikke lenger valgt til dette oppdraget». Oppdragsgiveren ser «N har meldt interesse» med merket «Velg hjelper» rett under overskriften og så lista. Etter tidspunktet står «Velg et nytt tidspunkt for å kunne velge hjelper.» i stedet for «Velg».
- **Dialoger (NFR-8):** velge, fjerne og trekke seg bruker `bekreft_dialog` og `dialog.js`, med tekstene fra EXPERIENCE: «Ja, velg Amir» / «Ikke ennå», «Ja, fjern Amir» / «Nei, behold Amir» og «Ja, trekk meg» / «Nei, jeg blir». Å trekke interessen har ingen dialog.
- **Like knappenavn:** «Velg Amir» har navnet i teksten. «Se profil» får `aria-describedby` til personens navn.
- **Telefonboks:** motpartens navn og nummer som `tel:`-lenke med minst 48 px trykkflate, og «Avtal detaljene direkte.».
- **Rader:** en lenkerad har tittelen som lenke og `aria-describedby` til merkelinja («Tittel, Status: …. Må gjøres: …»). En ikke-lenkerad («bare tittel og status», interesserte) har ingen pil. Hjelperens situasjon har skjult tekst «Din situasjon: …». Rekkefølgen er tittel, statusmerke, situasjon og merke, fakta og så knapper. Merker forkortes aldri.
- **Faner:** to lenker med egen adresse, med fullt navn og antall. Aktiv fane har `aria-current="page"`, og menyvalget har da `"true"`. Uten valgt fane åpnes fanen med «Trenger handling»-oppdrag («Oppdrag jeg har lagt ut» hvis begge har det). Tom hjelper-fane viser «Du har ikke meldt interesse for noen oppdrag.» med lenken «Se ledige oppdrag».
- **Kvitteringer:** «Interessen din er trukket.», «Du har valgt Amir. Avtal detaljene direkte.», «Amir er fjernet. Oppdraget er åpent igjen.» og «Du har trukket deg fra oppdraget.». Konflikt gir «Oppdraget er endret. Last siden på nytt.», og dialogen lukkes.

## Cross-Story Dependencies

- **Fra Epic 2, finnes i koden:** `endre_status` (med `ikke_passert`), `utgatt`, `ikke_utgatt`, `erfaring()`, `vesentlig_endret` (settes allerede ved redigering), `merker_lagt_ut` og `lagt_ut_av` i `app/oppdrag/service.py`. `OVERGANGER` har allerede `apen → hjelper_valgt`, `hjelper_valgt → apen` og `hjelper_valgt → avbrutt`. Menykroken `antall_trenger_handling` er koblet inn i `lag_app()` og teller bare egne merker, og linja «N oppdrag trenger at du gjør noe.» finnes. `bekreft_dialog` i `core/makroer.html` og `dialog.js` er i bruk for «Avbryt oppdrag». `Konflikt`-handleren i `core/feil.py` gir 303 med feilmeldingen i cookien. `/profil/{bruker_id}` finnes i en enkel versjon, så «Se profil» har et mål.
- **Utsatt til Epic 3:**
  - Løst i 3.1: `_avvis` skiller «Tidspunktet er passert.» fra `Konflikt`, og `endre_status(..., ikke_passert=True)` bruker den, så 3.3 får riktig tekst uten ny kode.
  - Løst i 3.1: `bytt_ut_eksempeloppdrag` sletter `interesse` før oppdragene. 3.4 må gjøre det samme for `tidligere_hjelper`.
  - Gjentatte feltnavn mister verdier på 401-siden (se Skjemaer over).
- **Fra 3.1 (i koden):** `interesse` er i migrering 0005, og `tidligere_hjelper` kommer i en egen migrering (0006) i 3.4. Servicen har `meld_interesse`, `trekk_interesse`, `har_interesse`, `interessevalg`, `situasjon_hjelper` (gir `ValueError` når brukeren er valgt hjelper, til 3.3 legger til de radene), `HjelperRad` og `hjelper_med`. «Mine oppdrag» har fanene (`?fane=lagt-ut|hjelper`). Feilmeldingen `passert` vises uten «Last siden på nytt».
- **Fra 3.2 (i koden):** `interesserte(db, oppdrag_id, *, eier_id)` gir `Interessert` til lista i detaljene. `meldt_for_endring` er regelen for «Meldt før endring». `OppdragRad.antall_interesserte` og `HjelperRad.merker` finnes. Seed har interesser fra Nora og Jonas på «Måke snø i innkjørselen», og fra Ola (før endring) og Jonas på «Raking av løv i hagen».
- **Fra 3.3 (i koden):** `velg_hjelper` (endre_status med `valgt_hjelper_id`, sjekk av interesse etter `UPDATE`-en, alt i SAVEPOINT), `kan_velges`, `telefon_for_motpart`/`Telefonkort`/`telefon_visning`, `hent_telefon` i identity, kvittering med verdier (`sett_kvittering(..., navn=...)`), `bekreft_dialog(..., gjelder=...)`, situasjonene for valgt hjelper og `kan_apnes`, `hjelper_med` med valgt hjelper uten interesse, og `OppdragRad.hjelper`. `endre_status` kan ikke nullstille `valgt_hjelper_id` ennå; det må 3.4 legge til. Seed: «Sette sammen bokhylle» (Nora) med Jonas valgt og Sofie interessert.
- **Innad i epicen:** 3.1 legger grunnlaget (`interesse`, migrering, hjelper-fanen, seed). 3.2 trenger interessene. 3.3 trenger lista fra 3.2. 3.4 trenger Hjelper valgt fra 3.3 og innfører `tidligere_hjelper`. 3.5 samler merkene i én funksjon, slik at lista og menytallet alltid bruker samme definisjon, og utvider tellingen til begge fanene.
- **Fram mot Epic 4:** merkene «Er jobben gjort?» og «Gi tilbakemelding», snittet i erfaringen og `arsak='slettet'` (FR-4) kommer der. Strukturen for merker og situasjoner bør tåle det uten omskriving.
