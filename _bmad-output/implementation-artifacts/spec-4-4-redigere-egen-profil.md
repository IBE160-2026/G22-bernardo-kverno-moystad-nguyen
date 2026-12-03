---
title: 'Story 4.4 – Redigere egen profil'
type: 'feature'
created: '2026-12-02'
status: 'done'
route: 'dispatch'
baseline_commit: '447a7f8762737549e27fa4f7ad3337bbd22e45b9'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Brukeren kan ikke rette postnummer eller telefonnummer etter flytting eller nytt nummer, og kan ikke skrive «om meg», som profilen fra 4.3 allerede viser. «Rediger profil» er en deaktivert knapp.

**Approach:** En egen side `/profil/rediger` (GET viser, POST lagrer) som endrer bare innlogget brukers «om meg», postnummer og telefon, validert som ved registrering (FR-22, NFR-5, NFR-10, NFR-12, AR-24, UX-DR12, UX-DR13).

## Boundaries & Constraints

**Always:** Malen får `EgneOpplysninger`, og dette er den eneste siden som viser egen e-post, telefon og fødselsdato. Navn, e-post og fødselsdato står som tekst. Feltene er Om meg (`textarea`, teller, `autocomplete="off"`), Postnummer (poststed, `postal-code`) og Telefonnummer (`tel`). Feiltekstene er de samme som ved registrering, og «om meg» over 500 tegn gir «Teksten kan ha høyst 500 tegn. Nå har den N.». «Om meg» normaliseres med `domene.normaliser_tekst`, og tom tekst lagres som NULL. Ruta eier transaksjonen. Lagring gir 303 til `/profil` med «Profilen er oppdatert.». Feil gir 422 med alle feilene ved feltene og verdiene beholdt, og ingenting lagres. `<title>` er «Rediger profil – Nabolagshelten», og aktivt menyvalg er «Profil». «Rediger profil» på egen profil blir en sekundær knapp-lenke.

**Never:** Ingen migrering, fordi `bruker.om_meg` finnes fra 0008. Andre skjemafelt enn de tre ignoreres, og bruker-ID tas aldri fra skjemaet. Ingen gjentatte feltnavn og ingen feltnavn som begynner med `_`. Oppdrag som alt er lagt ut, endres ikke. Kontosletting hører til 4.5.

**Beslutning (anbefalt, delegert av Heidi):** Telefonnummeret trenger ikke være unikt, som ved registrering. Samtidige lagringer gir siste skriving vinner uten `Konflikt`, fordi hver lagring er en hel, gyldig profil for samme bruker.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Vise | Innlogget åpner `/profil/rediger` | Navn, e-post og fødselsdato som tekst. Feltene er forhåndsutfylt, telefonen som lagret | Ikke innlogget gir innloggingssiden, som andre beskyttede ruter |
| Lagre gyldig | «om meg», `5003`, `+47 912 34 567` | 303 til `/profil` med kvittering. Profilen viser teksten og «5003 Bergen». Oversikten og «Nytt oppdrag» bruker 5003 straks. Motparten ved Hjelper valgt og Utført ser `91234567` | N/A |
| Tøm «om meg» | Bare mellomrom | Lagres som NULL, og overskriften «Om meg» vises ikke | N/A |
| Ugyldig | Tomt eller ukjent postnummer, feil telefon, 501 tegn | 422 med feil ved hvert felt og verdiene beholdt | Databasen er uendret |
| Ekstra felt | POST med `navn`, `epost`, `fodselsdato`, `bruker_id` | Bare egne tre felt endres | Ingen feil |
| Fritekst | `<script>alert(1)</script>` | Vises som tekst på profilen og i feltet | Jinja-autoescaping |
| Dobbel innsending | Samme POST to ganger | Samme sluttilstand, ingen 500 | N/A |

</frozen-after-approval>

## Code Map

- `app/identity/service.py` -- `registrer` viser valideringsmønsteret og tekstkonstantene, sammen med `normaliser_telefon`, `_tekst`, `normaliser_postnummer` og `postnummer_finnes`. `Profilopplysninger`/`hent_profilopplysninger` er mønsteret for en smal projeksjon. Legg `EgneOpplysninger`, `hent_egne_opplysninger` og `oppdater_profil` her, fordi `bruker` eies av identity (AD-1).
- `app/profil/routes.py` -- `min_profil` viser auth og `render`. Legg til `profil.rediger` (GET) og `profil.send_rediger` (POST) før ruta med `{bruker_id:int}`. Skjemaet leses fra `request.state.skjema`.
- `app/identity/routes.py` -- `_vis_registrering` viser mønsteret for 422 med `verdier`, `feil`, `feltfeil`, `poststed` og `fokus`.
- `app/identity/templates/identity/registrer.html` -- gjenbruk feltmarkup, `ugyldig`/`beskrevet_av`, postnummerfeltet med `data-poststed` og `m.feltfeil`.
- `app/oppdrag/templates/oppdrag/detaljer.html:235` -- tekstområde med teller (`data-maks`, `data-teller`, `data-varsel`, `skjema.js`).
- `app/oppdrag/service.py:165` -- `melding_for_lang` gir teksten for 500 tegn. `domene.MELDING_MAKS` er 500.
- `app/core/kvittering.py` -- legg `profil_oppdatert` i `TEKSTER`.
- `app/profil/templates/profil/vis.html` -- erstatt den deaktiverte knappen med en lenke.
- Endres ikke: `Innlogget.postnummer` leses fra databasen for hver forespørsel, og `hent_telefon` leser direkte. «Straks» følger derfor av lagringen.
- `tests/profil/test_profil.py` -- `test_ar24_…` går gjennom alle GET-ruter og må unnta `profil.rediger` uttrykkelig, som den eneste siden. `tests/e2e/test_t1.py:171` sjekker at knappen er deaktivert og må oppdateres.

## Tasks & Acceptance

**Execution:**
- [x] `app/identity/service.py` -- `EgneOpplysninger` (navn, e-post, fødselsdato, telefon, postnummer, poststed, om_meg), `hent_egne_opplysninger` (aktiv bruker) og `oppdater_profil(db, bruker_id, *, om_meg, postnummer, telefon)`, som samler alle feltfeilene i én `RegelBrudd` -- én regelkilde (FR-22).
- [x] `app/core/kvittering.py` -- `"profil_oppdatert": "Profilen er oppdatert."`.
- [x] `app/profil/routes.py` -- GET og POST `/profil/rediger` med `db.begin()`, 422-visning og 303 med kvittering.
- [x] `app/profil/templates/profil/rediger.html` og `vis.html` -- skjemaet etter Always, og «Rediger profil» som `a.knapp.knapp--sekundar` til ruta.
- [x] `tests/profil/test_rediger_profil.py` -- hver rad i matrisen, også at postnummeret straks gjelder i oversikten og i «Nytt oppdrag» mens eksisterende oppdrag beholder sitt, og at telefonen straks gjelder for motparten. Service-tester for validering og normalisering.
- [x] `tests/profil/test_profil.py` -- unnta `profil.rediger` i AR-24 og sjekk at siden faktisk viser egen e-post og telefon. Den andre brukerens opplysninger skal ikke finnes der.
- [x] `tests/e2e/test_t1.py` -- axe og 320 px for «rediger profil» og for rediger profil med valideringsfeil. Knappen på min profil er en lenke.
- [x] `README.md` -- nevn «Rediger profil» kort, hvis README lister funksjoner.

**Acceptance Criteria:**
- Gitt Amir, når han redigerer og lagrer, så er alle andre brukerrader og alle oppdrag uendret (FR-22, NFR-5).
- Gitt at sesjonen er utløpt, når skjemaet sendes, så gjelder det vanlige 401-mønsteret fra story 2.6, og ingenting lagres.

## Implementation Notes

- Specen er på omtrent 2 000 tokens, over grensen på 1 600. **Beslutning (anbefalt, delegert av Heidi):** behold hele specen. Det er ett brukermål, og en oppdeling ville skilt validering, side og AR-24-unntaket, som må komme sammen.
- Utover oppgavelista: Telefon- og postnummerreglene er flyttet til `_sjekk_telefon`/`_sjekk_postnummer` og brukes av både `registrer` og `oppdater_profil`. Teksten for 500 tegn er flyttet til `domene.fritekst_for_lang`, fordi `identity` ikke kan importere `oppdrag`. FR-16-testen og `test_ingen_lenker_til_funksjoner_som_ikke_finnes` er tilpasset den nye siden. CSS-en `.egne-opplysninger` bryter lange e-poster ved 320 px.

## Spec Change Log

## Review Triage Log

| Gjennomgang | Funn | Vurdering og resultat |
|---|---|---|
| Blind | README bruker Amir og 5003. Seed rører ikke eksisterende brukere, så UJ-2-gjennomgangene ødelegges. 5003 har ingen oppdrag, og Amir har ingen part å vise telefonen for | medium. Bekreftet i `app/seed.py:6` og seed-dataene. Patch: gjennomgang med Jonas og opprinnelige verdier |
| Blind | Ingen test for telefonen ved Utført eller når hjelperen endrer | low. Patch: parametrisert test over begge statuser |
| Blind og verifisering | `aria-describedby` på feltene testes ikke | medium. Fjernet `-feil`-id-er lar alle tester bestå. Patch: påstander i `test_vise` og 422-testen |
| Verifisering | `data-teller`, `data-varsel` og `data-postnumre` testes ikke | medium. Telleren og poststedet kan slutte å virke uten at CI feiler. Patch: påstander i `test_vise` |
| Blind | Ingen test for NUL i «om meg» | low. Patch: service-test |
| Blind | `tekst_for_lang` er et for generelt navn, og `melding_for_lang` er en tynn innpakning | low. Patch: bytt navn til `fritekst_for_lang`. `melding_for_lang` beholdes som eksisterende API i `oppdrag` |
| Blind | `EgneOpplysninger.poststed` brukes ikke av malen | low. To kilder for samme verdi. Patch: fjern feltet |
| Blind | `_sjekk_postnummer` og `_sjekk_telefon` returnerer ulikt | false. Begge gir `None` ved feil, fordi `normaliser_postnummer("")` gir `None` |
| Blind | Specen og sprintstatus mangler i diffen | false. Diffen til review utelot `_bmad-output` med vilje. Begge finnes i treet |
| Blind | «Rediger profil» ligger i utloggingsskjemaet og ikke under navnet | false. EXPERIENCE.md rad 68 plasserer begge sekundærknappene øverst, under navn og sted. En lenke i et skjema er gyldig HTML |
| Blind | Linjebrudd midt i «Rediger profil» i T1-docstringen | low. Patch: bryt linjene på nytt |
| Kanttilfeller | Tom `<dd>` når fødselsdatoen er NULL | false. Registreringen krever fødselsdato, og seed setter den. NULL finnes bare på slettede brukere, og de får `None` fra `hent_egne_opplysninger` |

## Verification

**Commands:**
- `uv run pytest` -- expected: alle tester består (SQLite).
- `uv run pytest` mot Postgres 17 som i `.github/workflows/ci.yml` -- expected: grønt.
- `uv run pytest -m e2e` -- expected: T1 grønn, også de nye sidene.

**Resultat:** Etter rettingene fra review besto 1 863 tester på SQLite og 335 i Chromium, inkludert axe og 320 px for de tre nye T1-sidene. Før rettingene besto 1 858 tester på Postgres 17, og 2 SQLite-spesifikke ble hoppet over. Etter rettingene kjøres Postgres i CI.
