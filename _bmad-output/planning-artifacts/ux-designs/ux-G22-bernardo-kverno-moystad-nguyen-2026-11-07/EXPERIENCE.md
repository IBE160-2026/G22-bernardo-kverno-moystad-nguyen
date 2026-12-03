---
title: EXPERIENCE – Nabolagshelten
status: final
created: 2026-11-07
updated: 2026-12-03
sources:
  - ../../prds/prd-G22-bernardo-kverno-moystad-nguyen-2026-11-05/prd.md
  - ../../product-brief-nabolagshelten.md
  - ../../skisser-skjermbilder.md
  - ../../../../docs/tilbakemelding-product-brief.md
  - ../../../../docs/sensorveiledning-del1.md
---

# EXPERIENCE – Nabolagshelten

Hvordan appen virker: struktur, tekster, tilstander, samhandling, tilgjengelighet og brukerreiser. Utseendet står i [DESIGN.md](DESIGN.md); tokens refereres som `{colors.primary}` og `{components.card}`. Kravene (UJ, FR, NFR, SM) står i PRD v1.3 og gjentas ikke her. Denne fila viser til ID-ene og sier bare hvordan kravene oppleves. Beslutningene er logget i `.memlog.md`.

**Kildeprioritet:** PRD > spinene (denne fila og DESIGN.md) > mockups og fargeprøver i `mockups/` > skisser. Ved konflikt mellom spinene og en mockup, skisse eller fargeprøve gjelder spinene.

## Foundation

- **Form:** én responsiv webapp for smarttelefon, nettbrett og PC (NFR-6). Ingen egen mobilapp. Kari bruker nettbrett (UJ-1), Amir mobil (UJ-2).
- **UI-system:** ikke valgt. [NOTE FOR ARCHITECTURE] Frontend-rammeverk og eventuelt komponentbibliotek velges i arkitekturen. Valget må støtte native `<dialog>` eller tilsvarende fokushåndtering, `aria-live`, og skjema som virker med tastatur. Spinene forutsetter ikke et bibliotek; komponentene i DESIGN.md kan bygges med vanlig HTML og CSS.
- **Visuell referanse:** DESIGN.md (ett lyst tema «Salvie og sand», ingen mørk modus).
- **Mockups** (illustrasjoner):
  - [key-oversikt.html](mockups/key-oversikt.html) – oppdragsoversikten på mobil og PC, med treff og tom (UJ-2 steg 3)
  - [key-nytt-oppdrag.html](mockups/key-nytt-oppdrag.html) og [key-nytt-oppdrag-steg2.html](mockups/key-nytt-oppdrag-steg2.html) – nytt oppdrag steg 1 med KI-forslag, steg 2 utfylt og med feil (UJ-1 steg 2–4)
  - [key-detaljer.html](mockups/key-detaljer.html) – detaljer for oppdragsgiver med interesserte og dialogen «Velge Amir?» (UJ-1 steg 7–8)
  - [key-mine-oppdrag.html](mockups/key-mine-oppdrag.html) – Mine oppdrag med grupper, merker og antall (UJ-1 steg 6, UJ-2 steg 6)
  - [key-profil.html](mockups/key-profil.html) – Amirs profil (UJ-2 steg 8–10)
  - [key-tilbakemelding.html](mockups/key-tilbakemelding.html) – tilbakemelding med stjerner og kvittering (UJ-1 steg 11)
  - [key-registrering.html](mockups/key-registrering.html) – registrering, tom og med feil (UJ-2 steg 2)
  - [key-slett-konto.html](mockups/key-slett-konto.html) – slett konto, og feil passord (Støtteflyter)
  - Bare fra spinene, uten mockup: innlogging, rediger oppdrag, rediger profil, slettet bruker, feilside og dialogene for å avbryte, fjerne hjelper, trekke seg og markere utført. Heller ikke vist i mockupene: deaktivert «Få forslag» under 10 tegn, valgt kategori i skjemaet, oppdragsgiverblokken («Lagt ut av Kari») i andres oppdrag og PC-bredde for andre skjermer enn oversikten.
  - De to fargeprøvene som valgte tema og struktur, ligger også i `mockups/`. De tidlige fargeprøvene og kildeutdraget ligger i `.working/`.
- **Språk:** norsk bokmål, `lang="nb"` (NFR-7, NFR-8).
- **Innlogging kreves** for alt unntatt registrering og innlogging (FR-3). Uten innlogging vises topplinjen med bare logo, uten meny.
- **Ingen varsler** i v1 (PRD §6.2). «Mine oppdrag» og antallet i menyen er stedet brukeren ser at noe har skjedd.

## Information Architecture

**Meny (NFR-11):** fire valg i fast rekkefølge – **Oppdrag · Mine oppdrag · Meldinger · Profil** (fjerde valg lagt til 2026-12-03, FR-29). Under 768 px: `{components.bottom-nav}` fast nederst. Fra 768 px: i `{components.topbar}`. Menyen vises på alle sider etter innlogging, også i skjema og detaljer. Aktivt valg har `aria-current="page"`; på Mine oppdrag har fanen `"page"` og menyvalget `"true"` (se `{components.tabs}`).

**Aktivt menyvalg på undersider.** En underside markerer menyvalget den hører til, med samme utseende som på menysiden (fet + strek), og `aria-current="true"` i stedet for `"page"`. [ASSUMPTION] ARIA-verdien.

| Underside | Aktivt menyvalg |
|---|---|
| Nytt oppdrag, rediger oppdrag | «Mine oppdrag» |
| Oppdragsdetaljer for **eget** oppdrag (brukeren er oppdragsgiver) | «Mine oppdrag» |
| Oppdragsdetaljer for **andres** oppdrag (også når brukeren har meldt interesse eller er hjelper) | «Oppdrag» |
| Andres profil | Ingen |
| Rediger profil, slett konto [ASSUMPTION] | «Profil» |
| Samtale (også fra lenkene «Skriv til …» i detaljer) | «Meldinger» |
| Feilside, slettet bruker [ASSUMPTION] | Ingen |

**Antall ved «Mine oppdrag»** (`{components.nav-badge}`): antall oppdrag som står under «Trenger handling» i de to fanene til sammen, altså oppdrag med et av merkene i FR-18. Ikke «nytt siden sist», og ingen lagring av hva brukeren har sett. Regnes ut på nytt ved hver sidelasting. Vises ikke når tallet er 0. Skjermleser: «Mine oppdrag, 2 trenger handling». [ASSUMPTION] Ordlyden for skjermleser. Svar på skisse-spørsmål 3; regelen står nå i FR-18 og NFR-11 (PRD v1.2). Et oppdrag med flere merker telles én gang.

**Antall ved «Meldinger»** (`{components.nav-badge}`): antall uleste meldinger fra motparter i alle samtalene til brukeren (FR-29). Her lagres det hva brukeren har sett: en melding er lest når samtalen er åpnet (AD-19). Regnes ut ved hver sidelasting og vises ikke når tallet er 0. Skjermleser: «Meldinger, 2 uleste».

| Flate | Nås fra | Innhold og handlinger | Krav |
|---|---|---|---|
| Innlogging | Alle sider uten innlogging; «Logg ut» | E-post, Passord, «Logg inn». Lenke til registrering. | FR-2, FR-3 |
| Registrering | Lenke fra innlogging | Navn, E-post, Passord, Telefonnummer, Postnummer (poststed vises når nummeret er gyldig), Fødselsdato. Personverntekst over knappen «Opprett konto» [ASSUMPTION]. Etterpå innlogget og sendt til oversikten. | FR-1, NFR-9 |
| Oppdragsoversikt («Oppdrag») | Startside etter innlogging; meny | «+ Legg ut oppdrag» (primær), overskrift «Ledige oppdrag i 0571 Oslo», synlig antall rett under («4 ledige oppdrag i 0571 Oslo»), kategoriknapper (filter), postnummerfelt med poststed og knappen «Vis» (sekundær), oppdragskort. | FR-10, FR-11, FR-5 |
| Nytt oppdrag | «Legg ut oppdrag» (oversikten, tom fane i Mine oppdrag) | Steg 1: Beskrivelse, «Få forslag», Bilde (valgfritt) med «Hva viser bildet?», Tittel, Kategori. Steg 2: Postnummer, «Når?» (Dato + Klokkeslett som tekstfelt), «Hva tilbyr du?», forhåndsvisning, «Publiser». To steg under 768 px, én skjerm fra 768 px. Mockup: [steg 1](mockups/key-nytt-oppdrag.html), [steg 2](mockups/key-nytt-oppdrag-steg2.html). | FR-5, FR-23–FR-26, FR-27, NFR-9 |
| Rediger oppdrag | «Rediger» / «Endre tidspunkt» i detaljer eller Mine oppdrag | Samme skjema uten KI, knapp «Lagre endringer». Bare mens Åpen. Gjeldende bilde vises med «Bytt bilde» (filfelt) og «Fjern bildet». | FR-6, FR-8, FR-27 |
| Oppdragsdetaljer | Kort i oversikten; rad i Mine oppdrag | Alle felt, status, oppdragsgiverblokken («Lagt ut av Kari», erfaring, «Se profil») – ikke for oppdragsgiveren selv. Nederst varierer innholdet etter rolle og status (tabell under). | FR-7, FR-9, FR-12–FR-17, FR-19 |
| Tilbakemelding | Del av detaljer ved Utført | «Hvordan gikk det med Amir?», stjerner, kommentar, «Send». | FR-20 |
| Bekreftelsesdialoger | Handlingene i NFR-8 | Fem dialoger (Interaction Primitives § Bekreftelser). | NFR-8, FR-7, FR-15, FR-17, FR-19 |
| Mine oppdrag | Meny | Linja «2 oppdrag trenger at du gjør noe.» under overskriften når antallet i menyen er over 0 (forklarer tallet). Fanene «Oppdrag jeg har lagt ut» og «Oppdrag jeg hjelper med», gruppert «Trenger handling» · «Pågår» · «Ferdige». | FR-18, FR-8 |
| Profil (egen) | Meny «Profil» | Som andres profil, med «Rediger profil» og «Logg ut» (sekundærknapper) **øverst**, rett under navn og postnummer, og «Slett konto» (lenke) **nederst**. | FR-21, FR-2 |
| Profil (andres) | «Se profil» i detaljer og interessertliste | Navn, postnummer og poststed, om meg, snitt med stjerner (`star-rating`, visning), fullførte per kategori, alle tilbakemeldinger nyeste først (`list-row`), tekst om at erfaringen ikke er verifisert. | FR-21 |
| Rediger profil | «Rediger profil» | Navn, e-post og fødselsdato som tekst (kan ikke endres); Om meg, Postnummer, Telefonnummer; «Lagre endringer». | FR-22 |
| Slett konto | «Slett konto» på egen profil | Forklaring av hva som skjer, Passord, «Slett kontoen min». Egen side; siden er bekreftelsen. | FR-4 |
| Slettet bruker | Direkte lenke til en slettet profil | Forståelig melding, lenke til oversikten. | FR-4 |
| Meldinger | Meny | Overskrift «Meldinger». Når noe er ulest, linja «Du har 2 uleste meldinger.» / «Du har 1 ulest melding.» under overskriften. Én `samtale-rad` per samtale, sortert som i FR-29. Tomtilstand: «Du har ingen samtaler ennå. En samtale starter når noen melder interesse for et oppdrag ditt, eller når du melder interesse for et oppdrag.» med lenken «Se ledige oppdrag». | FR-29, FR-27 |
| Samtale | Rad i Meldinger; «Skriv til Kari» / «Skriv til Amir» i detaljer | `h1` = oppdragets tittel. Under: «Samtale med Amir», lenkene «Se oppdraget» (bare når brukeren ser detaljene) og «Se profil», og lenken «Skriv en melding» (hopper til feltet) når det kan skrives. Meldingene eldste først (`melding`), så skrivefeltet eller grunnen til at det ikke kan skrives (Component Patterns § Samtaler). | FR-28 |
| Feilside | Ingen tilgang, finnes ikke, uventet feil | Forståelig melding og vei videre, aldri teknisk feil. | FR-9, NFR-10 |

Ingen andre sider («Meldinger» og «Samtale» kom til 2026-12-03). Ingen «glemt passord» (PRD §6.2). Ingen skjulte funksjoner (se Interaction Primitives § Ikke tillatt).

### Oppdragsdetaljer etter rolle og status

| Hvem | Status | Nederst på siden | Handlinger |
|---|---|---|---|
| Annen innlogget | Åpen, ikke passert | Felt «Melding til Kari (valgfritt)» | «Meld interesse» (primær) |
| Har meldt interesse | Åpen, ikke passert | «Du har meldt interesse. Under Mine oppdrag ser du om Kari har valgt deg.» Ved endring: `{components.action-tag}` «Oppdraget er endret etter at du meldte interesse» | «Trekk interessen» (`{components.button-text}`: ser ut som en lenke, men er `<button>` i et eget POST-skjema, uten dialog) |
| Har meldt interesse | Åpen, passert | «Tidspunktet er passert.» | Ingen (FR-13) |
| Annen innlogget | Åpen, passert | «Tidspunktet er passert.» (oppdraget kan nås med en lenke, story 3.1) | Ingen (FR-8) |
| Fjernet som valgt hjelper | Åpen | «Du er ikke lenger valgt til dette oppdraget» | Ingen (FR-12) |
| Oppdragsgiver | Åpen, ikke passert | Overskriften «2 har meldt interesse», merket «Velg hjelper» (plassering: Component Patterns § Rader i lister), så interessertlista (FR-14) som `list-row` uten lenke: navn (`h3`), «Meldt før endring» når interessen er eldre enn siste vesentlige endring (FR-6) som en nøytral merkelapp (fet `ink` med ikon, uten flate, som `situation-label`, ikke et `action-tag`, fordi oppdragsgiveren ikke må gjøre noe), erfaring, meldingen i «…» og «Se profil». Ingen interesserte: «Ingen har meldt interesse ennå. Oppdraget vises for alle som ser på 0571 Oslo.» (uten overskrift). Lista vises bare ved status Åpen (story 3.2) | «Rediger», «Avbryt oppdrag», «Velg Amir» per interessert (alle sekundære) |
| Oppdragsgiver | Åpen, passert | Merke «Tidspunktet er passert». Lista vises uten «Velg …», og «Velg et nytt tidspunkt for å kunne velge hjelper.» står én gang rett under overskriften «N har meldt interesse», ikke på hver rad (låst i story 3.3) | «Endre tidspunkt» (primær), «Avbryt oppdrag» |
| Oppdragsgiver | Hjelper valgt | `{components.phone-box}` med hjelperen. Etter tidspunktet: merke «Er jobben gjort?» sammen med de andre merkene, foran handlingene | «Marker som utført» (primær, bare når passert, først i handlingene), «Fjern hjelper», «Avbryt oppdrag» |
| Valgt hjelper | Hjelper valgt | Telefonboks med oppdragsgiveren. Etter tidspunktet: merke «Er jobben gjort?» over knappen. Før datoen: «Du kan markere oppdraget som utført fra fredag 6. nov.» i stedet for knappen (låst i story 4.1: ukedag med liten forbokstav, år bare når det ikke er i år, aldri «i morgen») | «Marker som utført» (primær, fra kl. 00:00 på datoen, etter telefonboksen), «Trekk meg fra oppdraget» (lenke) |
| Oppdragsgiver / valgt hjelper | Utført | Telefonboks (FR-16). Deretter tilbakemeldingsskjema, eller egen gitt tilbakemelding under «Din tilbakemelding til {navn}» (låst i story 4.2) | «Send» (primær) |
| Oppdragsgiver / valgt hjelper | Avbrutt | Status Avbrutt, ingen telefonnumre | Ingen |

**Bildet** (FR-27) står under tittelen for alle som ser detaljene, med bildeteksten som `alt`, med `width` og `height` og uten lenke. Oppdrag uten bilde har ingen plassholder.

**Lenker til samtalen** (FR-28): den interesserte og valgt hjelper har lenken «Skriv til Kari» under teksten om interessen eller under telefonboksen. Hos oppdragsgiveren står «Skriv til Amir» ved hver interessert, ved siden av «Se profil», og ved telefonboksen når hjelperen er valgt. Når det ikke lenger kan skrives (FR-28), heter lenken «Se samtalen med …». Lenkene er sekundære og står aldri inne i en annen lenke.

Andre brukere får ikke åpne oppdrag som ikke er Åpne (FR-9); de ser feilsiden. Fra «Mine oppdrag» er rader med «bare tittel og status» ikke lenker.

**Oppdragsgiverblokken** («Lagt ut av Kari» [ASSUMPTION], fullførte oppdrag og snitt, «Se profil») vises for alle andre enn oppdragsgiveren. På sitt eget oppdrag ser oppdragsgiveren den ikke – det er ikke noe nytt å lære om seg selv, og siden blir kortere for Kari. [ASSUMPTION] Besluttet i UX 2026-11-07.

## Voice and Tone

Merkevarens uttrykk står i DESIGN.md § Brand & Style. Her: mikrotekst.

| Gjør | Ikke gjør |
|---|---|
| Ordene i PRD §3 og skissene: oppdrag, oppdragsgiver, hjelper, «Meld interesse» | «Oppdragstaker», «Send forespørsel», engelske ord |
| Korte setninger, du-form, verb først på knapper («Legg ut oppdrag») | Passiv form, fagord, «Vennligst …» |
| Si hva som skjer og hva brukeren kan gjøre nå («Du kan fylle inn selv.») | Teknisk feil, feilkoder, «Error 500» (NFR-10) |
| Navnet på motparten der det hjelper («Velge Amir?») | «Brukeren», «den valgte personen» |
| Ærlig om tillit: erfaringen er registrert av brukere, ikke verifisert (FR-21) | «Verifisert», «godkjent hjelper» |
| Rolig og vennlig, uten utropstegn bortsett fra i takk | Mas om KI («Prøv vår smarte KI!»), utropstegn i feilmeldinger |

**Formater:** tidspunkt i dag og i morgen som «I morgen kl. 07:00», andre dager som «Lørdag 14. nov. kl. 12:00» (år tas med når det ikke er inneværende år), alltid i norsk tid (FR-5). Godtgjørelse «200 kr», «1 000 kr» eller «Uten betaling». Postnummer alltid med poststed: «0571 Oslo» – overalt, også i overskrifter, tomtilstander, «Ingen treff» og hjelpetekster. Snitt «4,3 av 5, 7 vurderinger» overalt (FR-21, FR-9, FR-14); fullførte som «12 fullførte oppdrag»; uten vurderinger «Ingen vurderinger ennå». [ASSUMPTION] «I dag»/«I morgen» og ukedag skrevet fullt.

### Ordrette tekster fra PRD

| Hvor | Tekst | Krav |
|---|---|---|
| Hjelpetekst, beskrivelse | «Ikke skriv adresse eller telefonnummer – det avtaler dere når hjelperen er valgt.» | FR-5, NFR-9 |
| Passert tidspunkt ved redigering | «Velg et nytt tidspunkt fram i tid» | FR-6 |
| Interessert ser endring | «Oppdraget er endret etter at du meldte interesse» – beholdes ordrett, ikke forkortet; merket kan brytes over to linjer | FR-6, FR-18 |
| Interessertliste | «Meldt før endring» | FR-6, FR-14 |
| Etter meldt interesse | «Du har meldt interesse» (skisse 3a utvider: «… Under Mine oppdrag ser du om Kari har valgt deg.») | FR-12 |
| Fjernet hjelper i detaljer | «Du er ikke lenger valgt til dette oppdraget» | FR-12 |
| Velge-dialog | «Velge Amir? Dere får se hverandres telefonnummer.» | FR-15 |
| Utført-dialog | «Marker som utført? Det kan ikke angres.» | FR-19 |
| Stjerne for skjermleser | «4 av 5 stjerner» | FR-20 |
| Kvittering tilbakemelding | «Takk! Tilbakemeldingen er lagt til i Amirs profil.» | FR-20, NFR-8 |
| KI venter | «Lager forslag …» | FR-23 |
| KI-feil | «Vi fikk ikke laget forslag akkurat nå. Du kan fylle inn selv.» | FR-25 |
| Samtidighet | «Oppdraget er endret. Last siden på nytt.» | §4.0 |
| Ingen vurderinger | «Ingen vurderinger ennå» | FR-14, FR-21 |
| Slettet bruker | «Slettet bruker» (uten lenke) | FR-4 |
| Situasjoner og merker | Ordlyden i FR-18-tabellen og merkelista, uendret | FR-18 |

### Tekster fra skissene som beholdes

«Hva trenger du hjelp til?», «Skriv med egne ord.», «Når?», «Hva tilbyr du?», «Slik vises oppdraget for andre.», «Melding til Kari (valgfritt)», «Kommentar (valgfritt)», «Kommentaren vises i Amirs profil.», «Hvordan gikk det med Amir?», «Dårlig» / «Veldig bra», «Avtal detaljene direkte.», «Ja, velg Amir», «Trenger handling», «Pågår», «Ferdige», «Skriv en tittel» (mønster for feltfeil: «Skriv …» / «Velg …»).

### Tekster som mangler i kildene – forslag

Alle er [ASSUMPTION] og må godkjennes av gruppen før de låses i stories.

| Situasjon | Forslag | Krav |
|---|---|---|
| Feil e-post eller passord | «Feil e-post eller passord.» | FR-2 |
| For mange forsøk (5 på 15 min) | «For mange mislykkede forsøk. Prøv igjen om 15 minutter.» | FR-2 |
| Utløpt innlogging | «Du må logge inn igjen.» | FR-2, FR-3 |
| Utløpt innlogging med nytt bilde (401-siden, over knappen) | «Velg bildet på nytt etter innlogging.» | FR-27, FR-2, FR-3 |
| Etter utlogging | «Du er logget ut.» | FR-2 |
| KI ved knappen (ekte tjeneste) | «Teksten i beskrivelsen sendes til en ekstern KI-tjeneste for å lage forslag.» | FR-23 |
| KI ved knappen (mock-modus) | «Forslagene lages i appen. Teksten sendes ikke ut.» | FR-23, FR-26 |
| KI deaktivert (< 10 tegn) | «Skriv minst 10 tegn for å få forslag.» | FR-23 |
| KI-kvote (20 per time) | «Du har bedt om mange forslag den siste timen. Prøv igjen senere, eller fyll inn selv.» | FR-23 |
| Forslag klare (skjermleser) | «Forslagene er klare.» | FR-23, NFR-7 |
| Publisert | «Oppdraget er lagt ut.» | FR-5, NFR-8 |
| Lagret endring | «Endringene er lagret.» | FR-6 |
| Beholdt bilde (etter feil, og ved redigering) | Avkrysningen «Fjern bildet» | FR-27 |
| Miniatyren av et beholdt eller lagret bilde (alt-tekst) | «Valgt bilde» | FR-27 |
| Bytte bilde ved redigering | Filfeltet «Bytt bilde» | FR-27 |
| Trukket interesse | «Interessen din er trukket.» | FR-13 |
| Handling avvist fordi tidspunktet er passert (feilmelding, uten «Last siden på nytt»; melde og trekke interesse, velge hjelper) | «Tidspunktet er passert.» | FR-8, FR-13, FR-15 |
| Valgt hjelper | «Du har valgt Amir. Avtal detaljene direkte.» | FR-15 |
| Fjernet hjelper | «Amir er fjernet. Oppdraget er åpent igjen.» | FR-17 |
| Trukket seg | «Du har trukket deg fra oppdraget.» | FR-17 |
| Avbrutt | «Oppdraget er avbrutt.» | FR-7 |
| Markert utført | «Oppdraget er markert som utført.» | FR-19 |
| Profil lagret | «Profilen er oppdatert.» | FR-22 |
| Konto slettet (på innloggingssiden) | «Kontoen din er slettet.» | FR-4 |
| Feil passord ved sletting | «Passordet er feil. Kontoen er ikke slettet.» | FR-4 |
| Konflikt ved sletting av konto (feilmelding på Slett konto, uten «Last siden på nytt»; lagt til i story 4.5) | «Noe ble endret mens kontoen ble slettet. Kontoen er ikke slettet. Prøv igjen.» | FR-4 |
| Slettet brukers profil | «Denne brukeren har slettet kontoen sin.» | FR-4 |
| Antall treff i oversikten (synlig, under overskriften) | «4 ledige oppdrag i 0571 Oslo» / med kategori: «2 ledige oppdrag i Hage i 0571 Oslo» / «1 ledig oppdrag …». | FR-10, FR-11 |
| Forklaring øverst i Mine oppdrag | «2 oppdrag trenger at du gjør noe.» / «1 oppdrag trenger at du gjør noe.» | FR-18 |
| Feiloppsummering | Overskrift «Skjemaet har 2 feil» / «Skjemaet har 1 feil», så én lenke per feil med feiltekst | NFR-7, NFR-10 |
| Ingen tilgang | «Du har ikke tilgang til dette oppdraget.» | FR-9 |
| Uventet feil | «Noe gikk galt. Prøv igjen om litt.» | NFR-10 |
| Tom oversikt, kategori valgt | «Ingen ledige oppdrag i 0571 Oslo akkurat nå.» + «Prøv en annen kategori eller et annet postnummer.» + knapp «Vis alle kategorier» | FR-10, FR-11 |
| Tom oversikt, «Alle» valgt | «Ingen ledige oppdrag i 0571 Oslo akkurat nå.» + «Prøv et annet postnummer.» + knapp «Velg et annet postnummer» [ASSUMPTION] | FR-10 |
| Ingen interesserte (detaljer) | «Ingen har meldt interesse ennå. Oppdraget vises for alle som ser på 0571 Oslo.» | FR-14 |
| Ingen interesserte (rad i Mine oppdrag) | «Ingen har meldt interesse ennå» (låst i story 3.2) | FR-18 |
| Oppdragsgiver i detaljer | «Lagt ut av Kari» [ASSUMPTION] | FR-9 |
| Valgt hjelper (rad i Mine oppdrag) | «Hjelper: Amir», med fullt navn («Hjelper: Jonas Dahl»), ved Hjelper valgt og Utført (låst i story 3.3) | FR-18 |
| Metalinje på tilbakemelding | «Fra Kari · 14. feb. · Amir var hjelper» (giver, dato, profileierens rolle); slettet giver: «Fra Slettet bruker · …» [ASSUMPTION] | FR-21, FR-4 |
| Snitt med stjerner (profil) | Stjernene + «4,9 av 5, 11 vurderinger» – teksten står alltid ved stjernene | FR-21 |
| Tom fane, lagt ut | «Du har ikke lagt ut noen oppdrag.» + lenke «Legg ut oppdrag» | FR-18 |
| Tom fane, hjelper med | «Du har ikke meldt interesse for noen oppdrag.» + lenke «Se ledige oppdrag» | FR-18 |
| Ikke verifisert (profil) | «Fullførte oppdrag og tilbakemeldinger er registrert av brukere i Nabolagshelten og er ikke verifisert.» | FR-21 |
| Melding sendt (skjermleser, fokus på meldingen) | Meldingen leses med avsender «Du» og tidspunkt; ingen egen kvittering | FR-28 |
| Tom melding / for lang melding (ved feltet) | «Skriv en melding.» / «Teksten kan ha høyst 1000 tegn. Nå har den 1012.» | FR-28 |
| Kan ikke skrive, til hjelperen | «Du har trukket interessen. Meld interesse igjen for å skrive.» / «Kari valgte en annen hjelper.» / «Du er ikke lenger hjelper på dette oppdraget.» / «Oppdraget er avbrutt.» | FR-28 |
| Kan ikke skrive, til oppdragsgiveren | «Amir har trukket interessen.» / «Du valgte en annen hjelper.» / «Amir er ikke lenger hjelper på oppdraget.» / «Oppdraget er avbrutt.» | FR-28 |
| Rad i Meldinger | «2 nye meldinger» / «1 ny melding» (skjult «Ulest: » foran), «Du: …», «Ingen meldinger ennå.» | FR-29 |
| Ulest melding i samtalen | «Ny» | FR-29 |
| Tekst før sletting av konto (tillegg) | «Samtalene dine slettes, også meldingene fra den andre.» | FR-4, FR-28 |

### Feiltekster ved felt

Hver feil sier hva som er galt og hvordan det rettes, med et eksempel der formatet er poenget. Reglene er fra PRD-en; tekstene er [ASSUMPTION] og godkjennes av gruppen sammen med tabellen over. Hvordan feilene vises, står i Component Patterns § Skjemafelt.

| Felt | Regel | Feiltekst | Krav |
|---|---|---|---|
| Navn | Påkrevd, 1–80 tegn | «Skriv navnet ditt.» / «Navnet kan ha høyst 80 tegn.» | FR-1 |
| E-post | Påkrevd, gyldig format, ikke i bruk | «Skriv e-postadressen din.» / «Skriv e-postadressen som navn@eksempel.no.» / «Det finnes allerede en konto med denne e-posten.» | FR-1, FR-2 |
| Passord (registrering) | 8–64 tegn | «Skriv et passord.» / «Passordet må ha 8–64 tegn.» | FR-1 |
| Passord (innlogging, sletting) | Påkrevd | «Skriv passordet ditt.» | FR-2, FR-4 |
| Telefonnummer | Åtte siffer; mellomrom og +47 godtas | «Skriv telefonnummeret ditt.» / «Skriv et telefonnummer med åtte siffer, for eksempel 912 34 567.» | FR-1, FR-22 |
| Postnummer | Finnes i lista | «Skriv postnummeret.» / «Finner ikke postnummeret. Sjekk at det har fire siffer.» | FR-1, FR-5, FR-10 |
| Fødselsdato | Format, ikke fram i tid, høyst 120 år tilbake, minst 18 år | «Skriv fødselsdatoen din.» / «Skriv fødselsdatoen som dd.mm.åååå, for eksempel 03.05.1954.» / «Sjekk fødselsdatoen.» / «Du må være minst 18 år for å bruke Nabolagshelten.» | FR-1 |
| Beskrivelse | 10–1000 tegn, ikke bare mellomrom | «Skriv hva du trenger hjelp til.» / «Skriv minst 10 tegn.» / «Beskrivelsen kan ha høyst 1000 tegn. Nå har den 1046.» | FR-5 |
| Bilde | JPEG, PNG eller WebP (etter innholdet i fila), høyst 4 MB og 40 megapiksler | «Velg et bilde i JPEG, PNG eller WebP.» / «Bildet er for stort. Velg et bilde på høyst 4 MB.» / «Bildet har for mange piksler. Velg et mindre bilde.» / «Velg bildet på nytt.» (lagt til i story 2.6: et nytt bilde gikk tapt fordi innloggingen var utløpt, og skjemaet vises igjen etter innlogging) | FR-27, FR-2, FR-3 |
| Hva viser bildet? | Påkrevd når et bilde er valgt, 3–120 tegn | «Skriv hva bildet viser.» / «Teksten må ha minst 3 tegn.» / «Teksten kan ha høyst 120 tegn.» | FR-27 |
| Tittel | 3–80 tegn | «Skriv en tittel.» / «Tittelen må ha minst 3 tegn.» / «Tittelen kan ha høyst 80 tegn.» | FR-5 |
| Kategori | Ett valg | «Velg en kategori.» | FR-5 |
| Dato | dd.mm.åååå, finnes | «Skriv datoen.» / «Skriv datoen som dd.mm.åååå, for eksempel 14.11.2026.» / «Den datoen finnes ikke. Sjekk dag og måned.» | FR-5 |
| Klokkeslett | tt:mm; finnes den natten (sommertid) | «Skriv klokkeslettet.» / «Skriv klokkeslettet som tt:mm, for eksempel 07:00.» / «Klokkeslettet finnes ikke den natten, fordi klokka stilles fram. Velg et annet klokkeslett.» (lagt til i story 2.1; et klokkeslett som finnes to ganger om høsten, tolkes som det første) | FR-5, AD-9 |
| Når? (dato + klokkeslett sammen) | Ikke passert, høyst 12 måneder fram | «Velg et nytt tidspunkt fram i tid» (ordrett FR-6, brukes også i nytt oppdrag) / «Velg et tidspunkt høyst 12 måneder fram i tid.» Vises under gruppen og knyttes til begge feltene. | FR-5, FR-6 |
| Hva tilbyr du? | Ett valg | «Velg beløp eller uten betaling.» | FR-5 |
| Beløp i kr | Heltall 1–10 000 | «Skriv et beløp fra 1 til 10 000 kr, i hele kroner.» | FR-5 |
| Melding, kommentar, om meg | Høyst 500 tegn | «Teksten kan ha høyst 500 tegn. Nå har den 512.» | FR-12, FR-20, FR-22 |
| Stjerner | Ett valg | «Velg antall stjerner.» | FR-20 |

## Component Patterns

Atferd. Utseendet står i DESIGN.md § Components; navnene er de samme. Komponenter med lengre regler står i underavsnittene etter tabellen: filtrene i oversikten, skjemafelt, stjerner, rader i lister, kvitteringer og feil, og samtaler. Hvor fokus går og hva som leses opp, står samlet i Interaction Primitives § Fokus og opplesning.

| Komponent | Brukes | Atferdsregler |
|---|---|---|
| `{components.button-primary}` | Hovedhandlingen | Én per skjerm. Sender skjema eller åpner dialog, og er deaktivert mens forespørselen pågår (se Interaction Primitives § Sending). |
| `{components.button-secondary}` | Andre handlinger | Navigerer (som lenke) eller sender (som knapp). «Velg Amir» per interessert: den synlige teksten inneholder navnet, så hver knapp har unikt navn. |
| `{components.button-text}` | Navigering og angre | Lenker («Tilbake», «Se profil») går til en side; «Trekk interessen» og «Ikke bruk» utfører handlingen direkte og er `<button>`, det samme er angre-valget i en dialog (aldri `<a>`). «Tilbake» går til forrige side i appen, eller til oversikten hvis brukeren ikke kom fra en side i appen. |
| Like knappenavn i samme visning | «Bruk» / «Ikke bruk» (KI), «Se profil» (interesserte), snarveiene i rader | Den synlige teksten står først i navnet (WCAG 2.5.3), og knappen får `aria-describedby` til det den gjelder: forslagets overskrift, personens navn eller oppdragstittelen. |
| Lenken «Hopp til innholdet» | Alle sider | Første fokuserbare element, usynlig til den får fokus og da synlig øverst til venstre. Går til `main`, som har `tabindex="-1"`. |
| `{components.button-disabled}` | Alle knapper når de ikke kan brukes | `aria-disabled="true"`, så knappen fortsatt kan få fokus og leses opp; klikk gjør ingenting. Brukes bare kortvarig (under forespørsel) eller når en synlig tekst forklarer hvorfor (KI under 10 tegn); ellers vises en forklarende tekst i stedet for knappen. |
| `{components.card}` | Oppdragskort i oversikten | Hele kortet er én lenke til detaljer: tittelen er lenken, trykkflaten dekker kortet, og kortet har ingen andre knapper. Viser tittel, kategori, tidspunkt, godtgjørelse (FR-10) og postnummer med poststed. Har oppdraget bilde (FR-27), står miniatyren øverst (16:9, `object-fit: cover`, `alt=""`, `loading="lazy"`, `width` og `height`). Bildet er pynt for skjermlesere, fordi lenken allerede har tittelen. Kort uten bilde har ingen plassholder. Radene under «Mine oppdrag» viser ikke bildet. |
| `{components.status-badge}` | Detaljer, Mine oppdrag | Viser oppdragets status med ord og er ikke trykkbar. Skjult tekst foran for skjermleser: «Status: Åpen.» |
| `{components.action-tag}` | Rader i Mine oppdrag, detaljer | Viser FR-18-merkene og er ikke trykkbar selv; raden den står i, er lenken. Et oppdrag med merke står under «Trenger handling» og teller i `{components.nav-badge}` (mer i § Rader i lister). |
| `{components.situation-label}` | «Oppdrag jeg hjelper med» | Viser «Vises som» fra FR-18; når situasjonen er lik statusen («Utført», «Avbrutt»), vises bare statusmerket. Skjult tekst foran: «Din situasjon: Venter på svar.» |
| `{components.category-chip}` | Kort, detaljer, forhåndsvisning | Bare visning. Beige flate med tynn kant (DESIGN.md). |
| `{components.topbar}` | Alle sider | Logo lenker til oversikten. Fra 768 px har den menyen. |
| `{components.bottom-nav}` | Under 768 px | Fast nederst ved vanlig bruk, men nederst i sideflyten når skjermen er lav (liggende telefon, stor zoom, skjermtastatur) eller teksten er stor (regel i DESIGN.md § Layout). Et felt med fokus havner aldri bak menyen, men det er ikke krav om at menyen skal synes over skjermtastaturet. |
| `{components.nav-badge}` | «Mine oppdrag» og «Meldinger» i menyen | Viser antallet «Trenger handling» og antallet uleste meldinger (reglene står i Information Architecture). Er en del av lenkens navn for skjermleser. |
| `{components.tabs}` | Mine oppdrag | To lenker med egen adresse (f.eks. `?fane=hjelper`), ikke ARIA-`tablist`, og tilbake-knappen i nettleseren virker; aktiv fane har `aria-current="page"`, og menyvalget «Mine oppdrag» har da `aria-current="true"`, så siden bare har én `"page"`. [ASSUMPTION] Fanen som åpnes først, er den med «Trenger handling»-oppdrag («Oppdrag jeg har lagt ut» hvis begge har), ellers «Oppdrag jeg har lagt ut». |
| `{components.dialog}` | Bekreftelser (NFR-8) | Native `<dialog>` åpnet med `showModal()`: bakgrunnen blir utilgjengelig, Tab holdes inne, Esc angrer, og bare én dialog er åpen om gangen. Hver dialog nevner oppdragstittelen, og blir dialogen høyere enn skjermen (stor zoom, liggende skjerm), ruller innholdet inne i dialogen, så begge knappene alltid kan nås. |
| `{components.ki-suggestion-box}` | Under feltet forslaget gjelder | Én per felt (beskrivelse, tittel, kategori): «Bruk» fyller feltet og fjerner boksen, «Ikke bruk» fjerner boksen, og feltet kan redigeres etterpå (FR-24). Et nytt trykk på «Få forslag» erstatter alle bokser, og teksten vises som ren tekst (FR-25, NFR-12). |
| `{components.phone-box}` | Detaljer ved Hjelper valgt og Utført | Viser motpartens navn og nummer; nummeret er en `tel:`-lenke med minst 48 px høy trykkflate. Vises bare for de to partene (FR-16), aldri for slettet bruker. |
| `{components.empty-state}` | Tomme lister og faner | Forklaring + én vei videre (NFR-7), med tekstene i Voice and Tone. I tom oversikt lar «Velg et annet postnummer» («Alle» valgt) brukeren skrive et nytt nummer med en gang (FR-10), og «Vis alle kategorier» (kategori valgt) velger «Alle». |

### Filtrene i oversikten

- **Kategorifilteret** (`{components.category-button}`): «Alle» + seks kategorier. **Lenker med egen adresse** (`?kategori=hage`), samme mønster som fanene, ikke radioknapper. Ett valg om gangen; virker med en gang, uten egen knapp. Valgt lenke har `aria-current="true"`, beholder kategoriikonet og får i tillegg hake og fet tekst, som valgt knapp i skjemaet. Trykk på kategorien som allerede er valgt, endrer ingenting. Tastatur: Tab mellom kategoriene, Enter velger.
- **Antallslinja** under overskriften (tekstene står i Voice and Tone): etter et valg er lista og linja oppdatert («2 ledige oppdrag i Hage i 0571 Oslo»). Den valgte lenken har `aria-describedby` til antallslinja, så skjermleseren leser antallet når fokus lander der. Ved 0 treff vises ikke linja; tomtilstanden tar plassen, og den valgte kategorien får `aria-describedby` til tomtilstandens første setning.
- **Postnummerfilteret** (`{components.input}` + `{components.button-secondary}`): feltet «Postnummer» med poststed ved siden av og knappen «Vis» (sekundær) [ASSUMPTION] rett etter. Nytt postnummer brukes først ved «Vis» eller Enter i feltet – ikke for hvert tastetrykk. Ugyldig postnummer gir feltfeilen «Finner ikke postnummeret. Sjekk at det har fire siffer.», og lista står uendret. Etter «Vis» er antallslinja oppdatert og knyttet til feltet med `aria-describedby`, som for kategorifilteret. [ASSUMPTION] Enter og feilvisning.

### Skjemafelt

- **Etiketter og påkrevde felt** (`{components.input}`): synlig etikett, hjelpetekst og feil knyttet med `aria-describedby`; ugyldig felt får `aria-invalid="true"`. Påkrevde felt har `required`; skjemaet har `novalidate`, så appens egne tekster vises i stedet for nettleserens bobler. Valgfrie felt har «(valgfritt)» i etiketten; påkrevde felt merkes ikke ekstra, fordi nesten alle felt er påkrevde.
- **Teller, poststed, telefon og passord:** tekstområder viser teller «37 av 500 tegn» (1000 for beskrivelse); telleren leses ikke opp for hvert tegn, bare når grensen nås. Postnummer viser poststed ved siden av når det er gyldig. Telefon godtar mellomrom og +47 (§4.0). Passord har knappen «Vis passord» med `aria-pressed`; knappeteksten endres ikke. [ASSUMPTION] Teller og «Vis passord».
- **Feil ved feltet** (`{components.field-error}`): vises etter innsending (og når brukeren forlater et felt som allerede har vist feil), og forsvinner når verdien er gyldig. Alt utfylt beholdes, unntatt passord (§4.0): kommer skjemaet tilbake med feil i andre felt, er passordet tømt, og feltet har hjelpeteksten «Skriv passordet på nytt.» i stedet for en feil. Tekstene står i Voice and Tone § Feiltekster ved felt.
- **«Når?»** (`{components.input}` × 2): `fieldset` med `legend` «Når?». To tekstfelt, **ikke** nettleserens dato- og klokkevelger: «Dato» med hjelpeteksten «dd.mm.åååå, for eksempel 14.11.2026» og «Klokkeslett» med «tt:mm, for eksempel 07:00». Alltid norsk format, uansett nettleserens språk. Appen godtar også andre skrivemåter [ASSUMPTION]. Dato: skråstrek, bindestrek og mellomrom mellom tallene, og tosifret år. Klokkeslett: uten kolon («7», «0700», «7.00»). `autocomplete="off"`. Ikke `inputmode="numeric"`, fordi talltastaturet på enkelte telefoner mangler punktum [ASSUMPTION]. Feil for hvert felt står ved feltet; feil for tidspunktet står samlet under gruppen («Velg et nytt tidspunkt fram i tid»).
- **«Hva tilbyr du?»** (radio + `{components.input}`): `fieldset` med `legend` «Hva tilbyr du?» og to radioknapper: «Beløp» og «Uten betaling». Ingen er valgt på forhånd [ASSUMPTION]. Feltet «Beløp i kr» (`inputmode="numeric"`, `autocomplete="off"`) står rett etter radioknappen «Beløp» i koden, innrykket under den, og vises bare når «Beløp» er valgt. Å vise feltet flytter ikke fokus. Skrevet beløp beholdes om brukeren bytter fram og tilbake.
- **Kategori** (`{components.category-button}`, skjema): radiogruppe (`fieldset`, `legend` «Kategori») med samme utseende som filteret. Piltaster flytter valget, Tab går videre; valg sender ikke skjemaet. Valgt knapp (`:checked`) beholder kategoriikonet og får i tillegg hake og fet tekst.
- **Bilde (valgfritt)** (FR-27): filfelt med `accept="image/jpeg,image/png,image/webp"` og hjelpetekstene «Ikke vis husnummer, bilskilt, navn eller ansikter.» og «JPEG, PNG eller WebP, høyst 4 MB.». Plassering: steg 1, rett etter beskrivelsen. «Få forslag» og KI-teksten hører til beskrivelsen og står fortsatt rett under den (Interaction Primitives § KI-forslag), så bildefeltet kommer etter dem og før Tittel. Rett under bildefeltet står **«Hva viser bildet?»**: tekstfelt med teller (120 tegn), påkrevd når et bilde er valgt. Feltet er skjult til en fil er valgt, og `bilde.js` viser det. Uten JS står det alltid synlig, og med et beholdt eller lagret bilde rendrer serveren det synlig. CSS `:has()` kan ikke se om et valgfritt filfelt har en fil, så her brukes ikke samme mekanisme som for «Beløp i kr» (story 2.7). Teksten blir bildets `alt` i detaljene.
- **Beholdt bilde:** kommer skjemaet tilbake med feil i andre felt, beholder serveren et gyldig bilde, fordi nettleseren ikke kan fylle ut et filfelt på nytt. Bildet vises som miniatyr med avkrysningen «Fjern bildet». Ved redigering vises gjeldende bilde på samme måte, med «Bytt bilde» (filfelt) og «Fjern bildet».
- **Forhåndsvisning** (steg 2, rett over «Publiser»): region (`section`) med navnet «Slik vises oppdraget for andre», som også står som synlig tekst over. Viser kortet slik det blir i oversikten, men uten lenke, og tittelen er ikke en overskrift (så den ikke forveksles med sidens). Oppdateres når feltene endres, uten å leses opp. Tomme felt vises som «–». [ASSUMPTION] Tomme felt.

**Felttyper og formål (WCAG 1.3.5).** Med riktig felttype og `autocomplete` kan nettleseren fylle inn kjente opplysninger, og hjelpemidler vet hva feltet er til:

| Felt | Type og attributter |
|---|---|
| Navn | `type="text" autocomplete="name"` |
| E-post | `type="email" autocomplete="email"` |
| Telefonnummer | `type="tel" autocomplete="tel"` |
| Postnummer (registrering, profil, nytt oppdrag, filter) | `type="text" inputmode="numeric" autocomplete="postal-code"` |
| Fødselsdato | `type="text" autocomplete="bday"`, hjelpetekst «dd.mm.åååå, for eksempel 03.05.1954» |
| Passord ved registrering | `type="password" autocomplete="new-password"` |
| Passord ved innlogging og sletting | `type="password" autocomplete="current-password"` |
| Dato og klokkeslett i oppdrag | `type="text" autocomplete="off"` (se «Når?») |
| Beløp i kr | `type="text" inputmode="numeric" autocomplete="off"` |
| Bilde | `type="file" accept="image/jpeg,image/png,image/webp"` |
| Tittel, beskrivelse, «Hva viser bildet?», melding, kommentar, om meg | `autocomplete="off"` |

### Stjerner

- **Input** (`{components.star-rating}`, tilbakemelding): fem radioknapper med utseende som stjerner, i en `fieldset` der `legend` er det synlige spørsmålet «Hvordan gikk det med Amir?». Navnene er «1 av 5 stjerner, dårlig», «2 av 5 stjerner», «3 av 5 stjerner», «4 av 5 stjerner», «5 av 5 stjerner, veldig bra» – ytterpunktene har med ordet som står synlig. Trykk eller piltast velger; ingenting lagres før «Send» (FR-20). Stjerne 1 til valgt verdi fylles. Valgt verdi står med ord under stjernene.
- **Visning** (`{components.star-rating}`, snittet på profilen): bare visning, ikke trykkbar og ikke i Tab-rekkefølgen. Stjernene er dekorative (`aria-hidden="true"`); teksten «4,9 av 5, 11 vurderinger» står alltid ved siden av eller under og bærer meningen. Snittet rundes først til én desimal for visning. Antall fylte stjerner rundes fra det viste snittet til nærmeste hele stjerne, med halvparten opp i begge steg (4,45 → 4,5 → 5). Ingen vurderinger: ingen stjerner, bare «Ingen vurderinger ennå». Interessertlista og oppdragsgiverblokken viser snittet bare som tekst, så radene holdes korte [ASSUMPTION].

### Rader i lister

`{components.list-row}` brukes i Mine oppdrag, i interessertlista i detaljer og for tilbakemeldinger på profilen.

- **Lenkerad** (rader i Mine oppdrag som kan åpnes): tittelen er lenken, trykkflaten dekker hele raden unntatt knappene under, og pila › står til høyre. Lenkens navn er bare tittelen.
- **Ikke-lenkerad** (rader med «bare tittel og status», interesserte, tilbakemeldinger): ingen pil; raden kan ha egne lenker og knapper.
- **Knapper** i en rad står alltid under lenkedelen, aldri inne i lenken (ingen nestede interaktive elementer).
- **Rekkefølge:** tittel → status-badge → situation-label / action-tag → faktalinjer → knapper. [ASSUMPTION] Lenken får `aria-describedby` til merkelinja, så den som tabber hører «Måke snø i innkjørselen, Status: Hjelper valgt. Må gjøres: Er jobben gjort?».
- **Merker** (`{components.action-tag}`): skjult tekst foran, for eksempel «Må gjøres: Gi tilbakemelding.» Teksten forkortes aldri og brytes over så mange linjer som trengs (normalt høyst to på 360 px ved 100 % zoom); aldri `line-clamp`, ellipse eller skjult overflyt.
- **«Velg hjelper» i detaljer:** for oppdragsgiver står merket rett under overskriften «N har meldt interesse», i samme rekkefølge i koden, så den som hopper mellom overskrifter, hører merket.

### Kvitteringer og feil

- **Feiloppsummering** (`{components.message-error}`): øverst i skjemaet, rett etter `h1`, når innsending gir feil. Overskrift «Skjemaet har 2 feil» og én lenke per feil («Skriv en tittel.»), som fører til feltet. Oppsummeringen har `tabindex="-1"`. `<title>` får «Feil: » foran. I to steg lister oppsummeringen feil fra begge steg, og appen viser steget med første feil; en lenke til et felt i det andre steget bytter steg.
- **Kvittering** (`{components.message-success}`): rett etter `h1` på siden brukeren havner på, med `tabindex="-1"`. Blir stående til neste sidelasting – forsvinner ikke av seg selv.
- **Feilmelding** (`{components.message-error}`): konflikt, KI-feil og uventet feil. Blir stående til brukeren gjør noe nytt. Ved konflikt har meldingen knappen «Last siden på nytt». Avvises en handling fordi tidspunktet er passert (melde eller trekke interesse, velge hjelper), er feilmeldingen «Tidspunktet er passert.» uten knappen, fordi en ny lasting ikke hjelper (story 3.1).

### Samtaler (FR-28, FR-29)

- **`samtale-rad`** (Meldinger): lenkerad som `list-row`, med miniatyren av oppdragsbildet til venstre (72 × 72 px, `object-fit: cover`, `alt=""`, `loading="lazy"`, `width` og `height`) når oppdraget har bilde og brukeren ser detaljene (FR-27, FR-9). Ellers ingen bilde og ingen plassholder. Tittelen er lenken og `h2`. Linjene under er motpartens navn, «2 nye meldinger» som `action-tag` (skjult «Ulest: » foran), starten av siste melding («Du: …» eller «Ingen meldinger ennå.», kuttet på serveren ved 120 tegn med «…», og brutt over linjer, aldri skjult overflyt) og tidspunktet. Lenken får `aria-describedby` til linjene under, så den som tabber, hører «Måke snø i innkjørselen, Amir, 2 nye meldinger».
- **`melding`** (Samtale): ett `li` i en `<ol>`, eldste først. Øverst avsender («Du» eller navnet, `body-strong`) og tidspunkt (`ink-muted`), så «Ny» som `action-tag` på uleste, så teksten med linjeskiftene beholdt. Egne meldinger og motpartens skilles med flate (DESIGN.md), og avsenderen står alltid som tekst, så fargen er aldri eneste forskjell. Begge står i full bredde, også på smal skjerm.
- **Skrivefeltet:** etikett «Ny melding til Amir», teller (1 000), hjelpeteksten «Ikke del adresse eller telefonnummer før hjelperen er valgt.», knappen «Send» (primær) og lenken «Se etter nye meldinger» (`button-text`, laster siden på nytt). Skjult engangsfelt mot dobbel innsending. Når det ikke kan skrives, står grunnen (Voice and Tone) som vanlig tekst i stedet for feltet. Ingen polling (AD-19).
- **Lenkene «Skriv til …»** i detaljene er `button-secondary` som lenke, og står aldri inne i en annen lenke.

## State Patterns

### Statusmodell (PRD §4.0)

| Status | Statusmerke | Hvor brukeren ser det |
|---|---|---|
| Åpen | `{components.status-badge}` open – «Åpen» | Detaljer, Mine oppdrag. Ikke på kort i oversikten (alle der er åpne). |
| Hjelper valgt | chosen – «Hjelper valgt» | Detaljer, Mine oppdrag, med navn på hjelperen. |
| Utført | done – «Utført» | Detaljer, Mine oppdrag. |
| Avbrutt | cancelled – «Avbrutt» | Detaljer, Mine oppdrag. |

«Utgått oppdrag» er ikke en status (FR-8): status forblir «Åpen», med merket «Tidspunktet er passert».

### Mine oppdrag (FR-18)

**«Oppdrag jeg hjelper med»** – én rad per oppdrag, ordrett fra FR-18:

| Brukerens situasjon | Vises som | Detaljer |
|---|---|---|
| Har interesse, status Åpen, tidspunktet ikke passert | «Venter på svar» | Kan åpnes (FR-9), og interessen kan trekkes (FR-13) |
| Har interesse, utgått oppdrag (FR-8) | «Tidspunktet er passert» | Kan åpnes; interessen kan ikke trekkes (FR-13) |
| Har interesse, og oppdraget har en annen valgt hjelper (status Hjelper valgt, Utført eller Avbrutt) | «Ikke valgt» | Bare tittel og status |
| Har interesse, status Avbrutt uten valgt hjelper | «Avbrutt» | Bare tittel og status |
| Valgt hjelper, status Hjelper valgt | «Du er valgt» | Kan åpnes, med telefonnumre (FR-16) |
| Valgt hjelper, status Utført | «Utført» | Kan åpnes |
| Valgt hjelper, status Avbrutt | «Avbrutt» | Kan åpnes, uten telefonnumre (FR-7) |
| Fjernet som valgt hjelper (FR-17) | «Du er ikke lenger valgt» | Som for andre innloggede (FR-9); kan ikke melde interesse igjen (FR-12) |
| Trakk seg som valgt hjelper (FR-17), uten ny interesse | «Du trakk deg» | Som for andre innloggede (FR-9); kan melde interesse på nytt (FR-12) |

**«Oppdrag jeg har lagt ut»** – hver rad (`{components.list-row}`): tittel, `{components.status-badge}` og eventuelt merke, tidspunkt, og «3 har meldt interesse» eller «Ingen har meldt interesse ennå» (status Åpen, story 3.2), eller «Hjelper: Amir» ved Hjelper valgt og Utført (story 3.3). Ved Avbrutt står ingen av linjene.

**Merker** (`{components.action-tag}`, ordrett FR-18): «Velg hjelper» (se under) · «Tidspunktet er passert» (egne utgåtte) · «Er jobben gjort?» (begge parter, Hjelper valgt + passert) · «Gi tilbakemelding» (Utført, ikke gitt, motpart ikke slettet) · «Hjelperen trakk seg» (hos oppdragsgiver, status Åpen, når den siste valgte hjelperen trakk seg eller slettet kontoen; står også etter at tidspunktet er passert, sammen med «Tidspunktet er passert», og forsvinner bare når en ny hjelper velges eller oppdraget avbrytes) · «Oppdraget er endret etter at du meldte interesse» (hos den interesserte, bare når situasjonen er «Venter på svar»). Gjelder flere merker samme oppdrag, vises alle, hos oppdragsgiver i rekkefølgen «Hjelperen trakk seg», «Velg hjelper», «Tidspunktet er passert» (story 3.5). Situasjonene i tabellen over er ikke merker; «Tidspunktet er passert» er en situasjon i «Oppdrag jeg hjelper med», men et merke i «Oppdrag jeg har lagt ut».

**Merket «Velg hjelper»** (UX-beslutning 2026-11-07, i FR-18 fra PRD v1.2): vises hos oppdragsgiver på eget oppdrag med status Åpen, tidspunktet ikke passert, og minst én interessert. Forsvinner når en hjelper er valgt eller oppdraget avbrytes. Er tidspunktet passert, vises «Tidspunktet er passert» i stedet.

**Grupper** – som i FR-18 (PRD v1.2):

| Gruppe | «Oppdrag jeg har lagt ut» | «Oppdrag jeg hjelper med» | Rekkefølge |
|---|---|---|---|
| «Trenger handling» | Oppdrag med et merke, inkludert «Velg hjelper» | Oppdrag med et merke | Tidspunkt, tidligste først |
| «Pågår» | Status Åpen eller Hjelper valgt, uten merke | «Venter på svar», «Du er valgt» (uten merke) | Tidspunkt, tidligste først |
| «Ferdige» | Status Utført eller Avbrutt, uten merke | «Tidspunktet er passert», «Utført», «Avbrutt», «Ikke valgt», «Du er ikke lenger valgt», «Du trakk deg» – gruppert etter brukerens egen situasjon, ikke oppdragets status | Nyeste tidspunkt først |

Like tidspunkt sorteres som i FR-10 (eldste utlagte først). En gruppe uten oppdrag vises ikke. Avbrutte oppdrag vises i «Ferdige», ikke skjult bak en lenke. Raden «Tidspunktet er passert» hos oppdragsgiver har snarveiene «Endre tidspunkt» og «Avbryt oppdrag» (UJ-1) som sekundærknapper under en skillelinje, plassert som i § Rader i lister. Raden er fortsatt en lenke til detaljene. Plasseringen er bekreftet i story 2.5 og beholdt inne i gruppene i story 3.5.

### Tomme, laste-, feil- og konflikttilstander

| Tilstand | Flate | Behandling | Krav |
|---|---|---|---|
| Ingen treff | Oversikten | `{components.empty-state}` under filtrene: «Ingen ledige oppdrag i 0571 Oslo akkurat nå.» + forslag. Tekstene står i Voice and Tone, atferden i `{components.empty-state}`. Ingen «Se alle postnumre». | FR-10, FR-11 |
| Ingen interesserte | Detaljer (oppdragsgiver) | Tomtilstand med forklaring: «Ingen har meldt interesse ennå. Oppdraget vises for alle som ser på 0571 Oslo.» | FR-14 |
| Tom fane | Mine oppdrag | Tomtilstand + lenke («Legg ut oppdrag» / oversikten). | FR-18 |
| Ingen vurderinger | Profil, detaljer, interessertliste | «Ingen vurderinger ennå». | FR-21 |
| Tom «om meg» | Profil | Feltet vises ikke. | FR-22 |
| Ingen fullførte | Profil | «Ingen fullførte oppdrag ennå» [ASSUMPTION]. | FR-21 |
| Laster | Alle | Vanlig sidelasting; ingen skjelett-plassholdere. [NOTE FOR ARCHITECTURE] Hvis klienten henter data selv, vises «Laster …» (opplesning: se Interaction Primitives § Fokus og opplesning). | NFR-10 |
| Sender | Alle skjema og handlinger | Knappen er deaktivert til svaret kommer (se Interaction Primitives § Sending). | §4.0 |
| KI henter | Nytt oppdrag | Knappen viser «Lager forslag …» (opplesning: se Interaction Primitives § Fokus og opplesning). Resten av skjemaet kan fortsatt brukes. | FR-23 |
| KI-feil / tidsavbrudd 10 s / kvote | Nytt oppdrag | `{components.message-error}` der forslagene ellers ville kommet: rett under «Få forslag» og KI-teksten. Den erstatter forslagsområdet – ingen forslagsbokser vises, heller ikke gamle. Skjemaet beholder alt. Et nytt trykk på «Få forslag» fjerner meldingen. | FR-23, FR-25 |
| Valideringsfeil | Alle skjema | Feil ved hvert felt, og feiloppsummeringen «Skjemaet har 2 feil» rett etter `h1`. Atferden, også i to steg, står i Component Patterns § Kvitteringer og feil. | §4.0, NFR-7, NFR-10 |
| Samtidighetskonflikt | Detaljer, dialoger | «Oppdraget er endret. Last siden på nytt.» + knappen «Last siden på nytt». Dialogen lukkes. | §4.0, FR-15 |
| Ingen tilgang / finnes ikke | Detaljer, profil | Feilside med tekst og lenke til oversikten. | FR-9, FR-4 |
| Innlogging utløpt | Alle | Lenke eller side (GET): til innlogging, og etter innlogging tilbake til siden brukeren ville til. Skjema (POST, f.eks. «Publiser»): 401-siden «Du må logge inn igjen.» på samme adresse beholder alt utfylt som skjulte felt, og brukeren logger inn på siden; da behandles innsendingen. Et nytt bilde kan ikke beholdes: siden sier «Velg bildet på nytt etter innlogging.» (story 2.6, AD-7). | FR-2, FR-3, FR-27 |
| Uventet feil / nettverk | Alle | «Noe gikk galt. Prøv igjen om litt.» Utfylt innhold beholdes. | NFR-10 |

## Interaction Primitives

### Bekreftelser (NFR-8)

Disse handlingene åpner `{components.dialog}`. Ingen andre gjør det.

Eksemplene bruker oppdraget «Måke snø i innkjørselen». Der PRD-en gir spørsmålet ordrett, står tittelen i en egen linje under: «Gjelder «Måke snø i innkjørselen».»

| Handling | Spørsmål | Bekreft (primær) | Angre (`button-text`) | Krav |
|---|---|---|---|---|
| Velge hjelper | «Velge Amir? Dere får se hverandres telefonnummer.» + «Gjelder «…».» | «Ja, velg Amir» | «Ikke ennå» | FR-15 |
| Avbryte oppdrag | «Avbryte «Måke snø i innkjørselen»? Det kan ikke angres.» [ASSUMPTION] | «Ja, avbryt oppdraget» [ASSUMPTION] | «Behold oppdraget» | FR-7 |
| Fjerne hjelper | «Fjerne Amir som hjelper på «Måke snø i innkjørselen»?» + «Oppdraget blir åpent igjen, og telefonnumrene skjules.» | «Ja, fjern Amir» | «Nei, behold Amir» | FR-17 |
| Trekke seg | «Trekke deg fra «Måke snø i innkjørselen»?» + «Oppdraget blir åpent igjen, og telefonnumrene skjules.» | «Ja, trekk meg» | «Nei, jeg blir» | FR-17 |
| Markere som utført | «Marker som utført? Det kan ikke angres.» + «Gjelder «…».» | «Ja, marker som utført» | «Ikke ennå» | FR-19 |
| Slette konto | Egen side, ikke dialog: forklaringen fra FR-4 + passordfelt | «Slett kontoen min» [ASSUMPTION] | «Tilbake til profilen» [ASSUMPTION] | FR-4 |
| Tilbakemelding | Ingen dialog: «Send» etter stjernevalg er bekreftelsen | «Send» | – | FR-20, NFR-8 |

Angre-valget heter aldri «Avbryt», fordi «Avbryt oppdrag» er en handling som ikke kan angres. Teksten sier hva som skjer når brukeren angrer (besluttet 2026-11-07).

**Fjerne hjelper og trekke seg** (låst i story 3.4): teksten er delt som i «Avbryt oppdrag». Spørsmålet er overskriften (`h2` i dialogen, `h1` og `<title>` med « – Nabolagshelten» på bekreftelsessiden uten JS), og «Oppdraget blir åpent igjen, og telefonnumrene skjules.» er forklaringen under. Dialogene har ingen «Gjelder «…».», fordi tittelen står i spørsmålet. Navnet er det fulle navnet, som under. «Fjern hjelper» er en sekundærknapp i handlingene for oppdragsgiveren, før «Avbryt oppdrag» og telefonboksen. «Trekk meg fra oppdraget» ser ut som en lenke (`button-text`) og står etter telefonboksen for valgt hjelper. Begge er lenker til bekreftelsessiden, som `dialog.js` åpner som dialog. Kvitteringene er «Amir er fjernet. Oppdraget er åpent igjen.» og «Du har trukket deg fra oppdraget.», på detaljene.

**Markere som utført** (låst i story 4.1): spørsmålet «Marker som utført?» er overskriften (`h2` i dialogen, `h1` og `<title>` med « – Nabolagshelten» på bekreftelsessiden uten JS), «Det kan ikke angres.» er forklaringen, og «Gjelder «…».» står under. «Marker som utført» er en lenke til bekreftelsessiden (`/oppdrag/{id}/utfort`), som `dialog.js` åpner som dialog. Bekreftelsessiden gir 404 når handlingen ikke er lov akkurat nå. Kvitteringen er «Oppdraget er markert som utført.», på detaljene. Etterpå står telefonboksen, men ingen knapper.

**Navnet** i «Velg Amir», «Velge Amir?», «Ja, velg Amir», kvitteringen «Du har valgt Amir. …», telefonboksen og «Hjelper: Amir» er brukerens fulle navn (for eksempel «Velg Jonas Dahl»), som i «Lagt ut av Nora Berg» og «Melding til Nora Berg (valgfritt)». «Amir» i eksemplene står for det fulle navnet (låst i story 3.3).

### Fokus og opplesning

Hvor fokus går og hva skjermleseren leser (NFR-7); de andre avsnittene viser hit. Fokusringen er alltid synlig (DESIGN.md), og fokus flyttes bare i tilfellene under. Etter sidelasting gir fokus opplesningen; `aria-live`, `role="status"` og `role="alert"` brukes bare for endringer uten sidelasting. Feiloppsummeringen har aldri `role="alert"`: fokus gir opplesningen, og to kunngjøringer ville avbryte hverandre. «–» betyr at fokus ikke flyttes eller at det ikke er noen egen kunngjøring.

| Utløser | Fokus går til | Opplesning |
|---|---|---|
| Dialog åpnes | Dialogens spørsmål (overskrift med `tabindex="-1"`). Tab sirkulerer i dialogen, Esc angrer | Spørsmålet, fordi det får fokus |
| Dialog lukkes | Knappen som åpnet den (NFR-7). Forsvinner knappen fordi statusen endret seg: kvitteringen | – |
| Innsending med sidelasting som gir kvittering | Kvitteringen (`{components.message-success}`) rett etter `h1`, med `tabindex="-1"` | Kvitteringen leses først, fordi den får fokus |
| Handling uten sidelasting som gir kvittering | – | Kvitteringen har `role="status"` |
| Innsending som gir valideringsfeil, etter sidelasting eller når appen sjekker uten sidelasting | Feiloppsummeringen rett etter `h1`, med `tabindex="-1"` | Oppsummeringen, fordi den får fokus. Aldri `role="alert"` |
| Lenke i feiloppsummeringen | Feltet med feilen. Ligger feltet i det andre steget, byttes steg først | – |
| «Neste» i steg 1 (under 768 px) | `h1` «Nytt oppdrag 2 av 2». Mangler noe, gjelder raden for valideringsfeil (se § To steg i nytt oppdrag) | – |
| «Tilbake til steg 1» | `h1` «Nytt oppdrag 1 av 2» | – |
| Kategori velges i filteret, med sidelasting | Den valgte kategorien. [NOTE FOR ARCHITECTURE] Med server-rendring settes fokus på valgt lenke ved sidelasting (f.eks. med `autofocus` eller et lite skript) | Antallslinja («2 ledige oppdrag i Hage i 0571 Oslo»), via `aria-describedby` fra valgt lenke; ved 0 treff tomtilstandens første setning |
| Kategori velges i filteret, uten sidelasting | Den valgte kategorien | Som over, og antallslinja er i tillegg `aria-live="polite"` |
| «Vis» eller Enter i postnummerfilteret | Postnummerfeltet | Antallslinja, via `aria-describedby` fra feltet, som for kategorifilteret |
| «Vis alle kategorier» (tomtilstanden) | «Alle» i kategorifilteret | Som for kategorifilteret |
| «Velg et annet postnummer» (tomtilstanden) | Postnummerfeltet, med innholdet markert, så brukeren kan skrive et nytt nummer med en gang (FR-10) [ASSUMPTION] markeringen | – |
| «Få forslag» | Blir på knappen | «Lager forslag …» med `aria-live="polite"`; så «Forslagene er klare.», eller KI-feilen (`{components.message-error}` med `role="alert"`) |
| «Bruk» / «Ikke bruk» | Feltet forslaget gjaldt | – |
| «Endre tidspunkt» | Feltet «Dato» i gruppen «Når?» | – |
| «Meld interesse» (sidelasting, ingen kvittering) | Teksten «Du har meldt interesse. Under Mine oppdrag ser du om … har valgt deg.», som erstatter knappen og har `tabindex="-1"` (`?fokus=interesse`, story 3.1) | Teksten, fordi den får fokus |
| «Hopp til innholdet» | `main`, som har `tabindex="-1"` | – |
| «Send» i en samtale (sidelasting, `?fokus=ny`) | Den nye meldingen (`li` med `tabindex="-1"`), rett over skrivefeltet | Meldingen, fordi den får fokus |
| «Skriv en melding» (øverst i samtalen) | Feltet «Ny melding til …» | – |
| «Skriv til …» eller rad i Meldinger | `h1` er ikke fokusmål; siden lastes som vanlig | – |
| Konflikt, KI-feil eller uventet feil uten sidelasting | – | `{components.message-error}` med `role="alert"` |
| Samme feil med sidelasting | Meldingen, som kvitteringen | Meldingen, fordi den får fokus |
| Klienten henter data selv (State Patterns, «Laster») | – | «Laster …» med `role="status"` |

### To steg i nytt oppdrag (under 768 px)

Steg 1 har `h1` «Nytt oppdrag 1 av 2» og knappen «Neste» (primær). «Neste» sjekker feltene i steg 1 og viser feiloppsummeringen der hvis noe mangler [ASSUMPTION]; ellers vises steg 2. Steg 2 har «Publiser» (primær) og «Tilbake til steg 1» (`button-text`), som beholder alt utfylt. Fokus ved stegbytte står i § Fokus og opplesning. `<title>` byttes per steg (se Accessibility Floor). Fra 768 px er begge delene på én side med `h1` «Nytt oppdrag» og hver sin `h2` («Hva trenger du hjelp til?», «Når og hvor?» [ASSUMPTION]). Bildet og «Hva viser bildet?» står i steg 1, og forhåndsvisningen viser bildet når det er valgt (FR-27).

### Sending

Alle knapper som sender noe, er deaktivert (`{components.button-disabled}`) mens forespørselen pågår, og skjemaet stopper ny innsending, også med Enter i et felt. Da gir ikke dobbeltklikk to handlinger (§4.0). Serveren avviser likevel den andre.

### KI-forslag (FR-23–FR-26)

1. «Få forslag» er en sekundær knapp under beskrivelsesfeltet (og telleren). Teksten om ekstern KI-tjeneste (eller mock-modus) står **under knappen**, synlig før brukeren trykker. Rekkefølgen er alltid: beskrivelsesfelt → «Få forslag» → KI-teksten → forslag til beskrivelse, feilmelding eller ingenting.
2. Under 10 tegn: knappen er deaktivert, med teksten «Skriv minst 10 tegn for å få forslag.»
3. Trykk: knappen viser «Lager forslag …», og skjermleseren leser det opp.
4. Svar: én `{components.ki-suggestion-box}` under hvert av feltene Beskrivelse (under KI-teksten), Tittel og Kategori. Et eventuelt tips står inne i beskrivelsesboksen, under forslagsteksten og over «Bruk»/«Ikke bruk»; «Bruk» fyller bare inn beskrivelsen, ikke tipset. Skjermleseren leser «Forslagene er klare.» Ved feil: se State Patterns, raden «KI-feil» – feilmeldingen står der beskrivelsesforslaget ellers ville stått, og ingen bokser vises.
5. «Bruk» fyller feltet og fjerner boksen. «Ikke bruk» fjerner boksen.
6. Ingenting lagres før «Publiser». KI er aldri forhåndsvalgt eller automatisk; manuell utfylling er like rask (SM-C1).

### Tilbakemelding (FR-20)

Stjernene velges med trykk eller piltaster; «Send» lagrer. Uten stjerner gir «Send» feltfeilen «Velg antall stjerner.» Etter «Send» erstattes skjemaet av kvitteringen og den gitte tilbakemeldingen.

### Ikke tillatt

- skjulte funksjoner: hamburgermeny, menyer med tre prikker, ikon-knapper uten tekst – alle handlinger brukeren har lov til, står synlig på flaten der de gjelder
- sveip, lange trykk, dra-og-slipp
- hover som eneste måte å se noe på
- uendelig rulling, karuseller
- meldinger som forsvinner av seg selv
- automatisk innsending ved valg i skjema (kategorifilteret er lenker, ikke et skjema; postnummerfilteret brukes med «Vis»)
- interaktive elementer inne i en lenke
- myk rulling ved fokusflytting når brukeren har valgt redusert bevegelse (`prefers-reduced-motion`)
- låst skjermretning

## Accessibility Floor

Krav: NFR-7, WCAG 2.1 nivå AA. Visuell kontrast står i DESIGN.md § Colors. Hvert punkt i NFR-7 og hvordan det løses:

| NFR-7 | Slik | Testes ved |
|---|---|---|
| Kontrast minst 4,5:1 for tekst | Alle tekstpar i DESIGN.md er 4,61:1 eller bedre; kanter og fokus ≥ 3:1. | T5 |
| Alt kan brukes med tastatur, med synlig fokus, også dato og klokkeslett | Logisk Tab-rekkefølge lik leserekkefølgen. Lenken «Hopp til innholdet» er første fokuserbare element på hver side (Component Patterns). Dato og klokkeslett er to tekstfelt med fast format i gruppen «Når?» (besluttet 2026-11-07); ingen kalender å navigere. Fødselsdato er også tekstfelt med format. | T2 |
| Synlige etiketter; feil ved feltet og knyttet til det | Etikett over hvert felt, `aria-describedby` til hjelpetekst og feil, `aria-invalid`, felttype og `autocomplete` etter tabellen i Component Patterns. «Når?», «Hva tilbyr du?», kategori og stjerner har `fieldset`/`legend`. Feiloppsummering med lenker til feltene. | T1, T3 |
| Knapper har tekst; meningsbærende bilder og ikoner har alt-tekst | Alle ikoner står sammen med tekst og er `aria-hidden`, også pila › i lenkerader og stjernene i snittvisningen (teksten «4,9 av 5, 11 vurderinger» bærer verdien). Logoen er en lenke med navnet «Nabolagshelten, til oversikten». Like knappenavn får `aria-describedby`. Bildet av oppdraget har bildeteksten som `alt` i detaljene og `alt=""` i kortet (FR-27). | T1 |
| Brødtekst ≥ 18 px, trykkflater ≥ 48 px | Tokens i DESIGN.md. Frittstående lenker, stjerner og telefonlenken har minst 48 px høy trykkflate; lenker inne i løpende tekst (f.eks. navnet i «Fra Kari») er unntatt. | T2 (måles i DevTools) |
| Forstørre til 200 % uten tap | `rem`-størrelser; layouten skifter til mobilvisning når vinduet blir smalt. Flyter om ved 320 px (400 % zoom på 1280 px) uten vannrett rulling. Bunnmenyen og merkene bryter tekst i stedet for å klippe. | T4 |
| Status med ord, ikke bare farge | Status, situasjon, merker og valgt kategori har alltid tekst og ikon, og skjult forklaring for skjermleser («Status: Åpen.»). | T3, T5 (gråtoner / tvungne farger) |
| Statusmeldinger leses opp | Se Interaction Primitives § Fokus og opplesning. | T3 |
| Bekreftelsesdialoger flytter fokus inn og tilbake | Se Interaction Primitives § Fokus og opplesning. | T2 («fokus tilbake» er eget kontrollpunkt) |
| `lang="nb"` | På `<html>`. Hver side har egen `<title>` (tabell under). | T1 |
| Tomtilstander med forklaring | Se State Patterns. | T1, T3 |

Også: én `h1` per side, overskrifter i riktig rekkefølge; landemerker `header`, `nav` («Hovedmeny»), `main`; ingen bevegelse eller animasjon som bærer mening; tidsbegrensning bare på innlogging (7 dager, FR-2). Appen sjekkes i Windows høykontrast (`forced-colors: active`): fokus, merker og valgt tilstand må synes med kant eller tekst, ikke bare skygge eller flate. Låst skjermretning og myk rulling ved redusert bevegelse er ikke tillatt (Interaction Primitives § Ikke tillatt).

**Sidetitler** (`<title>`, WCAG 2.4.2). Mønster: «Side – Nabolagshelten». Ved valideringsfeil kommer «Feil: » foran.

| Side / tilstand | `<title>` |
|---|---|
| Oversikt | «Ledige oppdrag i 0571 Oslo – Nabolagshelten» (med kategori: «Hage – Ledige oppdrag i 0571 Oslo – Nabolagshelten») |
| Nytt oppdrag, mobil | «Nytt oppdrag, steg 1 av 2 – Nabolagshelten» / «Nytt oppdrag, steg 2 av 2 – Nabolagshelten» |
| Nytt oppdrag, fra 768 px | «Nytt oppdrag – Nabolagshelten» |
| Rediger oppdrag | «Rediger «Måke snø i innkjørselen» – Nabolagshelten» |
| Avbryte oppdrag uten JS (bekreftelsessiden, story 2.5) | «Avbryte «Måke snø i innkjørselen»? – Nabolagshelten» |
| Oppdragsdetaljer | «Måke snø i innkjørselen – Nabolagshelten» |
| Mine oppdrag | «Mine oppdrag: Oppdrag jeg har lagt ut – Nabolagshelten» / «Mine oppdrag: Oppdrag jeg hjelper med – Nabolagshelten» |
| Profil | «Min profil – Nabolagshelten» / «Amir – profil – Nabolagshelten» |
| Rediger profil, slett konto | «Rediger profil – Nabolagshelten» / «Slett konto – Nabolagshelten» |
| Registrering, innlogging | «Registrering – Nabolagshelten» / «Logg inn – Nabolagshelten» |
| Feil i skjema | «Feil: Registrering – Nabolagshelten» osv. |
| Meldinger | «Meldinger – Nabolagshelten» |
| Samtale | «Måke snø i innkjørselen – samtale med Amir – Nabolagshelten» |
| Feilside, slettet bruker | «Fant ikke siden – Nabolagshelten» / «Slettet bruker – Nabolagshelten» [ASSUMPTION] |

**Testes ved** (NFR-7, SM-5). T1 kjøres automatisk med axe, T2–T6 manuelt; alle seks dokumenteres som tester (sensorveiledningen, kriterium 3). Kolonnen «Testes ved» over viser hvilket NFR-7-punkt hver test dekker.

1. **T1 Automatisk, axe:** ingen «serious» eller «critical» på oppdragsoversikt (med treff, tom og med bilde), nytt oppdrag steg 1 og steg 2 (mobil) og som én skjerm (nettbrett), nytt oppdrag med bildefeil, KI-forslag vist og KI-feil, oppdragsdetaljer for oppdragsgiver (med og uten interesserte), for interessert og for valgt hjelper, oppdragsdetaljer med bilde, tilbakemelding med stjerner, Mine oppdrag (begge faner og tom fane), profil, registrering, innlogging, rediger profil, et skjema med valideringsfeil, Meldinger (med samtaler, med uleste og tom), samtale (der det kan skrives, der det ikke kan skrives, og med feil), feilside, slettet bruker og hver bekreftelsesdialog (fem dialoger + slett konto-siden). Den samme testen sjekker at det ikke er vannrett rulling ved 320 px (SM-5). axe finner ikke manglende `autocomplete`, så felttypene sjekkes mot tabellen i T2.
2. **T2 Tastatur:** UJ-1 og UJ-2 uten mus, og støtteflytene (registrering, innlogging, rediger profil, slett konto). Kontrollpunkter: «Hopp til innholdet», synlig fokus på alt, dato og klokkeslett, kategorifilter og kategoriknapper, stjerner, alle dialoger, fokus tilbake etter dialog, felttyper og `autocomplete`. Tekststørrelse og trykkflater måles i DevTools. Tilleggsrunde (Epic 7): sende en melding, «Skriv en melding», «Se etter nye meldinger» og åpne en samtale fra Meldinger.
3. **T3 Skjermleser** (NVDA på Windows eller VoiceOver på iPad/Mac): UJ-1, UJ-2 steg 3–6 (antallet etter filtervalg), ett skjema med feil (feiloppsummeringen leses, lenkene fører til feltene) og en kvittering etter sidelasting. Tilleggsrunde (Epic 7): tallet ved «Meldinger», en `samtale-rad`, en sendt melding (fokus) og «Ny» på uleste.
4. **T4 Bredder og zoom:** UJ-1 og UJ-2 ved 360, 768 og 1280 px med skjermbilder (NFR-6); 320 px (400 % zoom på 1280 px) uten vannrett rulling; 200 % zoom; tekstavstand etter WCAG 1.4.12 (bokmerke); 200 % tekststørrelse i operativsystemet; liggende telefon med bunnmenyen og et felt med fokus.
5. **T5 Kontrast og farge:** kontrasttabellen i DESIGN.md er regnet ut fra tokens; stikkprøver i appen med fargevelger, også kanter, fokusring og tilstander (WCAG 1.4.11), som axe ikke sjekker. Én gjennomgang i gråtoner eller med tvungne farger.
6. **T6 Brukertest SM-4:** to personer utenfor gruppen, minst én over 60 eller lite app-vant, legger ut et oppdrag på under to minutter på mobil eller nettbrett. Notér ord de ikke forstår.

## Responsive & Platform

| Bredde | Meny | Oversikt | Nytt oppdrag | Andre flater |
|---|---|---|---|---|
| 360–767 px | Bunnmeny | 1 kolonne; kategoriknapper over flere linjer | **To steg** (se Interaction Primitives § To steg i nytt oppdrag; feltene i hvert steg står i Information Architecture) | 1 kolonne; dialogknapper under hverandre |
| 768–1279 px | Topplinje | 2 kolonner | **Én skjerm** med de samme to delene under hverandre, hver med egen overskrift [ASSUMPTION] | 1 kolonne, maks 760 px |
| ≥ 1280 px | Topplinje | 3 kolonner | Én skjerm, maks 640 px bred | 1 kolonne, maks 760 px |

- KI-forslag står under feltet de gjelder på alle bredder (FR-24 krever det på smal skjerm; samme mønster overalt er enklere å lære).
- Forhåndsvisningen («Slik vises oppdraget for andre.») står rett over «Publiser» på alle bredder.
- Ingen vannrett rulling på noen bredde (NFR-6). Lange ord (f.eks. «Bærehjelp/flytting») brytes.
- Berøring og mus behandles likt: trykk for å handle. Ingen funksjoner bare ved hover (se Interaction Primitives § Ikke tillatt).
- Nettlesere: siste versjon av Chrome, Edge, Firefox og Safari (iOS/iPadOS) [ASSUMPTION].

## Key Flows

### UJ-1. Kari får måkt innkjørselen uten å ringe rundt

Kari, 72, på nettbrett (768 px eller mer), innlogget, mandag morgen i januar. Krav: FR-5–FR-8, FR-14–FR-16, FR-18–FR-21, FR-23–FR-25.

1. Oversikten «Ledige oppdrag i 0571 Oslo». Hun trykker «+ Legg ut oppdrag» (primær, øverst).
2. Nytt oppdrag, én skjerm. Fokus på «Hva trenger du hjelp til?». Hun skriver «Trenger noen som kan måke snø i innkjørselen min i morgen.» og ser hjelpeteksten om adresse og telefon.
3. Hun trykker «Få forslag». Knappen viser «Lager forslag …». Forslag kommer under beskrivelse («Trenger noen som kan måke snø i innkjørselen min i morgen.», med tipset «Skriv gjerne hvor stor innkjørselen er.» i samme boks), tittel («Måke snø i innkjørselen») og kategori (Snømåking); hun trykker «Bruk» på hvert. (FR-23, FR-24)
4. Postnummer «0571 Oslo» er forhåndsutfylt. Under «Når?» skriver hun morgendagens dato i «Dato» etter eksemplet i hjelpeteksten og «07:00» i «Klokkeslett». Hun velger «Beløp», feltet «Beløp i kr» kommer rett under, og hun skriver 200. Hun ser forhåndsvisningen og trykker «Publiser».
5. Hun havner i detaljene for oppdraget med kvitteringen «Oppdraget er lagt ut.» og status «Åpen».
6. Senere: menyen viser «Mine oppdrag 1». Øverst i Mine oppdrag står «1 oppdrag trenger at du gjør noe.», og oppdraget står under «Trenger handling» med merket «Velg hjelper» og «2 har meldt interesse». Hun åpner det; menyvalget «Mine oppdrag» er fortsatt markert, og hun ser merket «Velg hjelper» i detaljene.
7. Interessertlista viser per person navn, «12 fullførte oppdrag · 4,9 av 5, 11 vurderinger», meldingen og «Se profil». (FR-14)
8. **Vendepunkt:** hun sammenligner erfaring og vurderinger, åpner én profil, går tilbake og trykker «Velg Amir». Dialogen: «Velge Amir? Dere får se hverandres telefonnummer.» – «Ja, velg Amir».
9. Status «Hjelper valgt»; telefonboksen viser Amirs nummer og «Avtal detaljene direkte.» (FR-15, FR-16)
10. Neste dag har Amir markert oppdraget som utført. I «Mine oppdrag» står oppdraget under «Trenger handling» med merket «Gi tilbakemelding», og menyen viser antallet.
11. Hun velger fem stjerner («5 av 5 stjerner»), skriver en kort kommentar og trykker «Send». Kvittering: «Takk! Tilbakemeldingen er lagt til i Amirs profil.» (FR-20, FR-21)

Når noe går galt:
- *KI feiler eller tar mer enn 10 s:* «Vi fikk ikke laget forslag akkurat nå. Du kan fylle inn selv.» Tittel og kategori fylles manuelt; ingenting er tapt. (FR-25)
- *Felt mangler eller datoen er skrevet feil ved «Publiser»:* feiloppsummeringen «Skjemaet har 1 feil» får fokus, lenken fører til feltet, og feilen står også ved feltet («Skriv datoen som dd.mm.åååå, for eksempel 14.11.2026.»). Alt annet er beholdt.
- *Ingen melder interesse:* «Pågår», status Åpen; tomtilstand i detaljene; hun kan endre tidspunkt eller godtgjørelse med «Rediger». Interessene som kommer før en endring merkes «Meldt før endring». (FR-6)
- *Tidspunktet passerer uten hjelper:* under «Trenger handling» med «Tidspunktet er passert»; «Endre tidspunkt» åpner skjemaet med fokus på tidspunktet («Velg et nytt tidspunkt fram i tid»), eller «Avbryt oppdrag» med dialog. (FR-8)
- *Hjelperen glemmer å markere utført:* etter tidspunktet merket «Er jobben gjort?»; hun trykker «Marker som utført», bekrefter, og gir tilbakemelding. (FR-19)
- *Hjelperen trekker seg:* merket «Hjelperen trakk seg»; oppdraget er Åpent igjen, og hun velger blant de andre. (FR-17)
- *Hun trykker «Ja, velg Amir» to ganger, eller har to faner:* bare første teller; den andre får «Oppdraget er endret. Last siden på nytt.» (§4.0)

### UJ-2. Amir gjør småjobber og bygger en profil han kan vise til

Amir, 21, på mobil (360 px), ingen konto, en ettermiddag. Krav: FR-1, FR-9, FR-10, FR-12, FR-16–FR-21.

1. Innloggingssiden; han trykker lenken til registrering.
2. Registrering: navn, e-post, telefon, postnummer (poststed vises), fødselsdato, passord. Han leser personvernteksten og trykker «Opprett konto». Kontoen opprettes; han er innlogget og står på oversikten. (FR-1)
3. Oversikten viser åpne oppdrag i hans postnummer, tidligste først. Han trykker kategoriknappen «Bærehjelp/flytting»; fokus blir på kategorien, og linja under overskriften viser «2 ledige oppdrag i Bærehjelp/flytting i …», som også leses opp. Han ser et oppdrag lørdag, 400 kr. (FR-10, FR-11)
4. Han trykker kortet. Detaljene viser beskrivelsen og oppdragsgiveren med erfaring. Han skriver i «Melding til …» og trykker «Meld interesse». (FR-9, FR-12)
5. Knappen byttes ut med «Du har meldt interesse. Under Mine oppdrag ser du om … har valgt deg.» og lenken «Trekk interessen».
6. Senere: «Mine oppdrag» → fanen «Oppdrag jeg hjelper med». Oppdraget står under «Pågår» med «Du er valgt». Han åpner det og ser oppdragsgiverens nummer i telefonboksen. (FR-16, FR-18)
7. Lørdag bærer han møblene, trykker «Marker som utført» og bekrefter. Kvittering «Oppdraget er markert som utført.» (FR-19)
8. **Vendepunkt:** oppdragsgiveren gir ham fem stjerner. På «Profil» ser han det fullførte oppdraget under Bærehjelp/flytting, snittet og kommentaren. (FR-21)
9. Raden i Mine oppdrag har merket «Gi tilbakemelding»; han gir oppdragsgiveren stjerner og trykker «Send». (FR-20)
10. Når han søker sommerjobb, viser han profilen på mobilen. Teksten om at erfaringen er registrert av brukere og ikke verifisert står der. (§4.7)

Når noe går galt:
- *Under 18 eller e-post i bruk:* feil ved feltet; alt annet beholdt, unntatt passord. (FR-1)
- *Oppdragsgiveren velger en annen:* «Ikke valgt» under «Ferdige», bare tittel og status, raden kan ikke åpnes. (FR-18)
- *Han kan ikke likevel:* «Trekk meg fra oppdraget» → dialog → «Ja, trekk meg». Oppdraget blir Åpent, numrene skjules, raden viser «Du trakk deg», og han kan melde interesse på nytt. (FR-17)
- *Han prøver å markere utført for tidlig:* knappen finnes ikke før datoen; i stedet står når han kan gjøre det. (FR-19)
- *Han er fjernet av oppdragsgiveren:* «Du er ikke lenger valgt», og detaljene viser «Du er ikke lenger valgt til dette oppdraget» i stedet for «Meld interesse». (FR-12, FR-17)

### Støtteflyter

Ikke egne brukerreiser i PRD-en, men flater som testes i SM-5. [ASSUMPTION] Personene er lånt fra UJ-1 og UJ-2.

**Innlogging og utlogging (Kari, FR-2):** 1. Innloggingssiden, fokus på «E-post». 2. Feil passord → «Feil e-post eller passord.», e-post beholdt. 3. Riktig → oversikten. 4. Profil → «Logg ut» (øverst, under navnet) → innloggingssiden med «Du er logget ut.» Etter fem feil på 15 minutter: «For mange mislykkede forsøk. Prøv igjen om 15 minutter.»

**Rediger profil (Amir, FR-22):** 1. Profil → «Rediger profil» (øverst, under navnet). 2. Ser navn, e-post og fødselsdato som tekst, og feltene Om meg, Postnummer, Telefonnummer. 3. Skriver «om meg», trykker «Lagre endringer». 4. Tilbake på profilen med «Profilen er oppdatert.» Ugyldig postnummer → feil ved feltet.

**Slett konto (Amir, FR-4):** 1. Profil → «Slett konto» (lenke nederst). 2. Siden Slett konto forklarer hva som slettes, at gitte tilbakemeldinger beholdes som «Slettet bruker», og at kommentarer kan avsløre hvem som skrev dem. 3. Han skriver passordet og trykker «Slett kontoen min». 4. Feil passord → «Passordet er feil. Kontoen er ikke slettet.» 5. Riktig → innloggingssiden med «Kontoen din er slettet.»

## Inspiration & Anti-patterns

Ingen referanseprodukter er valgt. Avvist i Discovery (`.memlog.md`):

- **Avvist – klinisk eller offentlig uttrykk** (legeside, etatsskjema): kaldt og skremmende for Kari; uttrykket skal være hyggelig og nabolagsaktig.
- **Avvist – barnslig eller overdrevent lekent:** undergraver tilliten mellom fremmede; derfor ingen illustrasjoner, maskoter eller emoji.
- **Avvist – skjulte funksjoner:** se Interaction Primitives § Ikke tillatt.
- **Avvist – nedtrekksliste for kategori:** erstattet av store kategoriknapper (svar på skisse-spørsmål 2).
- **Avvist – å presse KI:** «Få forslag» er sekundær og valgfri (SM-C1).

## Sporing: krav → flate

| Krav | Flate / avsnitt |
|---|---|
| FR-1, FR-2, FR-3 | Information Architecture (Registrering, Innlogging), Key Flows § Støtteflyter, UJ-2 steg 1–2 |
| FR-4 | Information Architecture (Slett konto, Slettet bruker), «Slettet bruker» i Voice and Tone, Key Flows § Støtteflyter |
| FR-5, FR-6, FR-8 | Information Architecture (Nytt / Rediger oppdrag), Component Patterns § Skjemafelt, Interaction Primitives § To steg i nytt oppdrag, UJ-1 steg 1–5, Responsive & Platform |
| FR-7, FR-15, FR-17, FR-19 | Information Architecture § Oppdragsdetaljer etter rolle og status, Interaction Primitives § Bekreftelser |
| FR-9, FR-12, FR-13, FR-14, FR-16 | Information Architecture § Oppdragsdetaljer etter rolle og status, UJ-2 steg 4–6, UJ-1 steg 7–9 |
| FR-10, FR-11 | Information Architecture (Oppdragsoversikt), Component Patterns § Filtrene i oversikten (`category-button`, postnummerfilter med «Vis»), tomtilstand med «Velg et annet postnummer» (`empty-state`) |
| FR-18 | State Patterns § Mine oppdrag (FR-18), Component Patterns § Rader i lister (`list-row`), nav-badge i Information Architecture |
| FR-20, FR-21, FR-22 | Interaction Primitives § Tilbakemelding, Information Architecture (Profil, Rediger profil), Component Patterns § Stjerner (`star-rating` visning) og § Rader i lister |
| FR-23–FR-26 | Interaction Primitives § KI-forslag, `ki-suggestion-box` |
| FR-27 | Component Patterns § Skjemafelt (Bilde, «Hva viser bildet?», beholdt bilde) og `card`, Information Architecture § Oppdragsdetaljer etter rolle og status og Rediger oppdrag, Interaction Primitives § To steg i nytt oppdrag, Voice and Tone § Feiltekster ved felt |
| FR-28, FR-29 | Information Architecture (Meldinger, Samtale, antall ved «Meldinger»), § Oppdragsdetaljer etter rolle og status (lenker til samtalen), Component Patterns § Samtaler, Voice and Tone, Interaction Primitives § Fokus og opplesning |
| NFR-6, NFR-7, NFR-8, NFR-9, NFR-10, NFR-11, NFR-12 | Responsive & Platform, Accessibility Floor og Interaction Primitives § Fokus og opplesning, Voice and Tone og § Bekreftelser, hjelpetekst, State Patterns, Information Architecture, ren tekst i `ki-suggestion-box` |

## Endringer fra skissene

Lista dekker punktene i PRD §8 og avstemmingen mot PRD v1.1 og v1.2, også ordlyd der skisse og PRD sier ulikt (PRD gjelder). Skissene i `skisser-skjermbilder.md` er ikke oppdatert; kildeprioriteten øverst i fila gjelder.

| # | Endring | Krav |
|---|---|---|
| 1 | Tilbakemelding: 1–5 stjerner som store knapper og egen «Send»-knapp, ikke tallknapper. «Dårlig»/«Veldig bra» beholdes som ytterpunkter. | FR-20, NFR-7, PRD §8 |
| 2 | Oversikten: tidspunkt alltid som dato og klokkeslett; «Fleksibelt denne uken» («Sette opp ny iPad») får et ekte tidspunkt. | FR-5, PRD §8 |
| 3 | Tom oversikt: lenken «Se alle postnumre» fjernes. Med en kategori valgt: forslag om annen kategori + «Vis alle kategorier». Med «Alle» valgt: «Prøv et annet postnummer.» + knappen «Velg et annet postnummer». Poststed står med i teksten («0571 Oslo»). | FR-10, FR-11, PRD §8 |
| 4 | KI-eksemplet rettes. Skissen la til opplysninger («Innkjørselen er ca. 10 meter. Spade finnes.», i 3a «Spade finnes i garasjen.») og et klokkeslett i tittelen («… før kl. 07:30»). Eksemplet bruker nå Karis tekst fra PRD UJ-1, uten nye opplysninger; det rettede forslaget står i Key Flows, UJ-1 steg 3 (tittel som eksemplet i FR-26, tips som eksemplet i FR-24, inne i beskrivelsesboksen). | FR-24, FR-26, PRD §8 |
| 5 | KI-forslag står under feltet de gjelder, ikke i én samleboks. Knappen heter «Få forslag», ikke «Få forslag til tekst». | FR-23, FR-24 |
| 6 | Mine oppdrag: situasjonene og merkene fra FR-18; gruppene «Trenger handling» / «Pågår» / «Ferdige» følger FR-18-sorteringen; fullt fanenavn («Oppdrag jeg har lagt ut (3)», «Oppdrag jeg hjelper med (2)», ikke «Lagt ut (3)», «Hjelper med(2)»); avbrutte vises i «Ferdige» (ingen «Vis avbrutte oppdrag»); antall ved «Mine oppdrag» i menyen. | FR-18, PRD §8 |
| 7 | Nytt oppdrag: to steg under 768 px, én skjerm fra 768 px; kategori som store knapper; knappen heter «Publiser», ikke «Publiser oppdrag». | FR-5, PRD §8 |
| 8 | Oversikten: kategorifilter som knapper, ikke nedtrekksliste; overskriften har poststed. | FR-11, PRD §3 |
| 9 | Nye flater: registrering, innlogging, rediger profil, slett konto (egen side med passord), slettet bruker, feilside. | FR-1, FR-2, FR-4, FR-22, PRD §8 |
| 10 | «Logg ut» er en sekundær knapp, ikke lenke (skissen: `<Logg ut>`). «Rediger profil» er sekundær knapp-lenke. Begge står øverst på egen profil, under navnet; skissen hadde dem nederst. «Slett konto» blir stående som lenke nederst. | FR-21 |
| 11 | Menyen ligger nederst bare på mobil; i topplinjen fra 768 px. | NFR-11 |
| 12 | «Velg» på interesserte er sekundære knapper med navn («Velg Amir»), ikke fylte – én primærknapp per skjerm. | Skisser «Felles prinsipper», FR-15 |
| 13 | Snitt og antall som «4,9 av 5, 11 vurderinger», og i interessertlista «12 fullførte oppdrag · 4,9 av 5, 11 vurderinger». Skissen hadde «4,9 av 5 i snitt (11 vurderinger)» og «12 fullførte · 4,9 av 5». | FR-21 |
| 14 | Profilen viser alle tilbakemeldinger; ingen «Vis alle tilbakemeldinger». | FR-21 |
| 15 | «Avbryt» ved utgått oppdrag heter «Avbryt oppdrag». | FR-7, FR-8 |
| 16 | Oversikten: postnummerfilteret får knappen «Vis»; skissen hadde bare feltet. | FR-10 |
| 17 | Profil: snittet vises med stjerner (bare visning) i tillegg til teksten «4,9 av 5, 11 vurderinger». | FR-21 |
| 18 | Mine oppdrag, interesserte og tilbakemeldinger vises som rader (`list-row`); rader som kan åpnes har pil ›, de andre ikke. | FR-14, FR-18, FR-21 |
| 19 | KI-forslag: «Ikke bruk» i stedet for «Forkast». | FR-24, NFR-8 |
| 20 | Oversikten viser antall treff synlig under overskriften; Mine oppdrag forklarer tallet i menyen med en linje øverst. | FR-10, FR-18 |
| 21 | Bekreftelsesdialoger: angre-valget sier hva som skjer («Ikke ennå», «Nei, behold Amir», «Nei, jeg blir», «Behold oppdraget»), og dialogen nevner oppdragstittelen. | NFR-8 |
| 22 | Dato og klokkeslett er tekstfelt med fast format («dd.mm.åååå», «tt:mm»), ikke kalender. | FR-5, NFR-7 |
| 23 | «Send tilbakemelding» heter «Send». | FR-20 |
| 24 | «Ingen fullførte ennå» heter «Ingen fullførte oppdrag ennå» [ASSUMPTION]. | FR-14 |
| 25 | KI-teksten «Teksten sendes til en ekstern tjeneste …» må si «ekstern KI-tjeneste» (ordlyden står i Voice and Tone § Tekster som mangler i kildene – forslag). | FR-23 |
| 26 | «Trekk meg» (UJ-2) / «Trekk meg fra oppdraget» (skisse 3c): knappen heter «Trekk meg fra oppdraget», dialogknappen «Ja, trekk meg». | FR-17 |
| 27 | Bilde av oppdraget (2026-11-27): ikke i skissene eller mockupene, og mockupene oppdateres ikke. Teksten her og i DESIGN.md gjelder. | FR-27 |
| 28 | Meldinger (2026-12-03): fjerde menyvalg, samtaler per oppdrag og hjelper, og tall for uleste. Utsatt i briefen og skissene, og mockupene oppdateres ikke. Teksten her og i DESIGN.md gjelder. | FR-28, FR-29, NFR-11 |

## Åpne punkter

**Til PRD (`bmad-prd`, oppdatering):** Alle løst i PRD v1.2 (2026-11-23).
- **Løst (FR-18, NFR-11):** antallet ved «Mine oppdrag» i menyen.
- **Løst (FR-18):** nytt merke «Velg hjelper» på eget oppdrag med status Åpen, tidspunktet ikke passert og minst én interessert, så det står under «Trenger handling» og teller i menyen (UJ-1 steg 6).
- **Løst (FR-18):** «Oppdrag jeg hjelper med» sorteres etter brukerens egen situasjon: «Ikke valgt», «Du er ikke lenger valgt» og «Du trakk deg» står under «Ferdige» selv om oppdraget fortsatt er Åpent eller har Hjelper valgt.
- **Løst (NFR-7, SM-5):** NFR-7 har «flyter om ved 320 CSS px (WCAG 1.4.10)», «Testes ved» viser til T1–T5, og SM-5 viser til T1.

**Til arkitektur (`bmad-architecture`):**
- Frontend-rammeverk og komponentbibliotek (Foundation). Native `<dialog>` med `showModal()`, `aria-live` og `aria-disabled` må virke.
- Fra PRD §8: kilde til postnummerlista (må gi poststed), mekanisme mot forespørsler fra andre nettsteder (NFR-12), sommertid og tegnsett.
- Tolkning av dato og klokkeslett fra tekstfelt (formatene i «Når?»), i norsk tid.
- Server-rendret eller klientrendret – avgjør om «Laster …»-tilstander trengs, og hvordan fokus settes på kvittering, feiloppsummering og valgt kategori etter sidelasting.
- Utfylt skjema beholdes når innloggingen utløper.
- To steg på mobil som ett skjema med to deler, så feil fra serveren kan vises i riktig steg.
- Faner med egen adresse; antall «Trenger handling» regnes ut per sidelasting (se Information Architecture).

**Til gruppen:**
- Alle [ASSUMPTION]-tekster i Voice and Tone og Interaction Primitives, særlig melding ved for mange innloggingsforsøk og ved KI-kvoten.
- Nettbrett (768–1279 px) får nytt oppdrag på én skjerm. Kari bruker nettbrett; sjekk i SM-4-testen om hun heller vil ha to steg.
- Ingen «glemt passord» i v1 (PRD §6.2). Skal innloggingssiden si hva man gjør da?

**I dette UX-steget:**
- Gjennomgangen av universell utforming ([review-accessibility.md](review-accessibility.md)) er gjort. H1–H4, M1–M10 og de lave funnene er rettet i spinene 2026-11-07, unntatt L10 om måneder skrevet fullt (brukeren valgte kort form).
- Visuelle [ASSUMPTION]-er i DESIGN.md (bunnmeny, valgt kategoriknapp, deaktivert knapp, KI-boks, `list-row`, stjernevisning, `action-tag` over to linjer) er vist i mockupene, men ikke godkjent av gruppen.
