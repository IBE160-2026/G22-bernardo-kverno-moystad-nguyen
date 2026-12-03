---
title: 'Sprint Change Proposal – Meldinger mellom oppdragsgiver og hjelper'
date: '2026-12-03'
status: 'til godkjenning'
trigger: 'Nytt krav fra Heidi (produkteier) etter egen test av appen'
scope: 'Moderat'
---

# Sprint Change Proposal – Meldinger mellom oppdragsgiver og hjelper

## 1. Hva som utløste endringen

**Utløser:** Heidi testet appen 3.12.2026 og savnet en måte å snakke sammen på: «Jeg vil det skal være en egen fane med «meldinger» ved siden av oppdrag, der meldingene fra oppdragene samler seg, slik at oppdragsgiver og oppdragstaker kan holde en dialog direkte i meldinger i appen. […] Det er førsteprioritet nå. Det kan komme opp et miniatyrbilde av bildet i oppdraget ved siden av meldingen.»

**Type:** Nytt krav fra produkteieren. Det er en endring av omfanget, ikke en feil.

**Problem:** I dag kan partene bare kommunisere på to måter: med én melding på høyst 500 tegn når hjelperen melder interesse (FR-12), og med telefon etter at hjelperen er valgt (FR-16). Oppdragsgiveren kan ikke stille spørsmål til de interesserte før hen velger. Hjelperen kan ikke spørre om oppdraget uten å vite telefonnummeret, og det får hen først når hen er valgt. Kari må derfor velge hjelper på for lite grunnlag, eller la være å velge.

**Bevis og begrensninger:**
- PRD §6.2 og product brief: «Meldinger/chat i appen» er **utsatt til senere trinn**. Endringen flytter funksjonen inn i v1. Avviket føres i PRD §9.2.
- PRD §7, **SM-C2:** «Flere funksjoner enn i §6.1 skal ikke prioriteres før SM-1–SM-3 er nådd.» SM-3 (README-testen på en ren maskin, story 6.3) er ikke nådd. Endringen går mot motmålet. Det er et bevisst valg fra produkteieren og føres åpent i §9.2 (se §3).
- Varsler er fortsatt utsatt (§6.2). Uten e-post eller push må brukeren selv se at det har kommet en melding. Det løses med tallet i menyen (story 7.2), slik «Mine oppdrag» allerede gjør.
- Arkitekturen er server-rendret uten websockets (AD-15: KI-forslaget er den eneste forespørselen uten sidelasting). Nye meldinger vises når siden lastes.
- Fristen er 15.12.2026, og målet er å være ferdig 12.12. Ni arbeidsdager gjenstår. Story 5.2 (Bør) og 6.3 (Må) er ikke startet.

## 2. Konsekvensanalyse

### Epics

| Epic | Påvirkning |
|---|---|
| Epic 1–4 (ferdige) | Koden endres, men ingen story åpnes igjen. Endringene ligger i den nye epicen: menyen får et fjerde valg (NFR-11), «Meld interesse» lager første melding (FR-12), detaljene får lenker til samtalen (FR-9, FR-14), og sletting av konto sletter samtalene (FR-4). |
| Epic 5 (pågår) | Story 5.2 (OpenRouter, Bør) flyttes bak Epic 7. Den kuttes først hvis tiden blir knapp (§3). |
| Epic 6 (pågår) | 6.1 er ferdig: korte tilleggsrunder med T2 og T3 for de nye sidene legges i Epic 7, så 6.1 åpnes ikke igjen. 6.2 er ikke påvirket, fordi brukertesten gjelder UJ-1 steg 1–3. 6.3: README nevner meldinger og testbrukerne med samtaler. |
| **Epic 7 (ny)** | **Meldinger (Bør)**, med story 7.1 og 7.2. |

Ingen epic blir overflødig. Rekkefølgen blir **7.1 → 7.2 → 6.3 → 5.2 (hvis tid)**.

### Dokumenter

| Dokument | Endring |
|---|---|
| PRD | Ny **FR-28 Samtale om et oppdrag** og **FR-29 Meldinger-fanen og uleste meldinger** (begge Bør), og ny §4.9. Ordlisten får «Samtale», «Melding» og «Meldinger». Linjer i FR-4, FR-9, FR-12, FR-13, FR-14, FR-17, NFR-9, NFR-11 og NFR-12. §6.1 (Bør, og følgene av et kutt), §6.2 (raden «Meldinger/chat» fjernes), SM-1 og SM-5, §9.1, §9.2 og versjon 1.4 i endringsloggen. |
| Arkitekturspine | Ny **AD-19 Samtaler eies av `oppdrag`, og lest-status er den eneste lagrede «sett»-tilstanden**. Endringer i AD-1 (tabeller og menykroken), AD-2 (unntak for meldinger), AD-3 (uleste), AD-8 (sletting), URL-ene, konvensjonene Rendring og Logging, datamodellen, kildetreet og Capability-kartet. |
| EXPERIENCE.md | Menyen får fire valg, nye flater («Meldinger» og «Samtale»), lenker i detaljene, nye tekster, fokusregler, sidetitler, T1-lista, sporingen og en rad i «Endringer fra skissene». Komponentavsnittet «Meldinger» får nytt navn, «Kvitteringer og feil», så ordet ikke betyr to ting. |
| DESIGN.md | Bunnmenyen får 4 kolonner. `nav-badge` kan stå på to menyvalg. Ny `samtale-rad` (miniatyr og tekst) og ny `melding` (egen og motpartens). |
| Epics | FR-28 og FR-29 i inventaret og i FR Coverage Map, ny AR-32, nye UX-DR34 og UX-DR35, ny Epic 7 med story 7.1 og 7.2, ett akseptansekriterium i 6.3, og nye sjekkpunkter i tidsplanen. |
| sprint-status.yaml | `epic-7: backlog`, `7-1-samtale-om-et-oppdrag-og-fanen-meldinger: backlog`, `7-2-uleste-meldinger-og-tall-i-menyen: backlog` og `epic-7-retrospective: optional`. Kommentar om rekkefølgen foran Epic 5 og story 6.3. |
| Product brief | Endres ikke. Briefen er fasit, og avviket føres i PRD §9.2, slik PRD §0 sier. |
| Mockupene | Oppdateres ikke. Teksten i EXPERIENCE.md og DESIGN.md gjelder (samme valg som for FR-27). |

### Tekniske følger

- Ny migrering: tabellene `samtale` og `melding` (7.1), og kolonnene for lest-status (7.2, eller i 7.1 hvis det er enklere – én migrering per story).
- Ny modul `app/oppdrag/meldinger.py` (regler) og to nye maler. Ingen ny slice, se beslutning 2.
- Menykroken i `core` gir to tall i stedet for ett (`Menytall`).
- Ingen nye avhengigheter, hemmeligheter eller eksterne tjenester, og ingen endring i CI eller deploy.

## 3. Anbefalt vei

**Valgt: direkte justering.** Ny Epic 7 med to stories og to nye Bør-krav. Ingen tilbakerulling.

- **Tilbakerulling** gir ingenting. Alt som er bygget, virker, og meldinger legges oppå.
- **MVP-gjennomgang:** MVP-en endres ikke. Kjerneflyten (R1–R13) virker uten meldinger. Det som endres, er rekkefølgen på det som står igjen: Epic 7 bygges før 6.3 og 5.2.

**Om SM-C2:** Motmålet skal hindre at nye funksjoner skyver det sensor faktisk trenger. Derfor ligger story 6.3 (README og repo for sensor, Må) fast på 11.–12.12, og Epic 7 er **Bør**, slik at den kan kuttes uten at v1 blir ufullstendig. Avviket føres i §9.2 med Heidis begrunnelse.

**Beslutninger.** 1–3 er tatt av Heidi 3.12. Resten er anbefalte alternativ, delegert av Heidi:

| # | Valg | Valgt | Alternativ | Hvorfor |
|---|---|---|---|---|
| 1 | Hvem kan skrive | **Oppdragsgiveren og hver interessert**, i hver sin samtale per oppdrag. Meldingen ved «Meld interesse» blir første melding *(Heidi)* | Bare oppdragsgiver og valgt hjelper | Da kan de avklare spørsmål før Kari velger, og det er der behovet er. |
| 2 | Overskrift og rad | **Oppdragets tittel** som overskrift, navnet på motparten og «2 nye» under, siste melding, og **miniatyren av oppdragsbildet** til venstre *(Heidi)* | Motpartens navn som overskrift | Brukeren tenker i oppdrag, og to samtaler med samme person om ulike oppdrag skilles på tittelen. |
| 3 | Uleste | **Tall ved «Meldinger» i menyen** («Meldinger, 2 uleste»). Samtaler med uleste står øverst og er merket med ord. Lest-status lagres *(Heidi)* | Ingen tall | Uten varsler (§6.2) er tallet den eneste måten å se at noen har svart. |
| 4 | Prioritet | **Bør** (FR-28, FR-29), men bygges **først**. Kuttrekkefølge: 5.2, så 7.2, så 7.1 | Må | Kommer 12 dager før fristen. Som Må ville v1 ikke vært ferdig uten meldinger, og et kutt ville gitt brudd på SM-1. Som Bør er funksjonen prioritert uten at innleveringen avhenger av den. |
| 5 | Hvor koden bor | I **`oppdrag`-slicen** (`oppdrag/meldinger.py`). `oppdrag` eier `samtale` og `melding` | Egen slice `meldinger` | Reglene for hvem som kan skrive er reglene for oppdraget (interesse, valgt hjelper, status). «Meld interesse» lager første melding i samme transaksjon. En egen slice måtte importere `oppdrag`, og `oppdrag` måtte kalle den tilbake, og det gir en sirkel (AD-1). |
| 6 | Når samtalen er åpen for nye meldinger | Begge kan skrive når (a) status er **Åpen** og hjelperen er **interessert** (også etter tidspunktet, så de kan avtale et nytt), eller (b) hjelperen er **valgt hjelper** og status er **Hjelper valgt** eller **Utført**. Ellers kan samtalen leses, men ikke skrives i, og det står hvorfor | Stenge ved Utført | Som telefonnumrene (FR-16). Etter Utført kan de fortsatt takke hverandre og avtale betaling. |
| 7 | Hvem som kan starte | Samtalen **opprettes når hjelperen melder interesse**, også uten melding. Oppdragsgiveren kan skrive først i en samtale som finnes. Ingen kan starte en samtale med en som ikke har meldt interesse | Fri melding til hvem som helst | Hindrer uønskede meldinger og at appen blir et sosialt medium (§6.3). Rapportering og blokkering er fortsatt utsatt. |
| 8 | Lengde og dobbel innsending | **1–1 000 tegn** etter trimming, med teller. Skjult engangsfelt `skjema_id` med unik-constraint, som i «Nytt oppdrag» | 500 tegn | En melding trenger mer plass enn en interesse. Dobbel innsending gir én melding (NFR-5). |
| 9 | Nye meldinger uten sidelasting | **Nei.** Lenken «Se etter nye meldinger» laster siden på nytt. Ingen polling | Henting hvert 10. sekund | AD-15 tillater bare én forespørsel uten sidelasting. Polling med `aria-live` gir støy i skjermleseren og bryter med UX-DR30 (ting som skjer av seg selv). |
| 10 | Miniatyr når brukeren ikke ser detaljene | Miniatyren vises bare for den som kan se detaljene (FR-9, FR-27). Ellers vises ingen miniatyr og ingen plassholder | Utvide tilgangen til bildet | Tilgangsregelen i AD-18 står. En interessert som ikke ble valgt, ser ikke lenger detaljene og ser derfor heller ikke bildet. |
| 11 | Sletting av konto | **Alle samtaler der brukeren er part, slettes**, med meldingene til begge | Beholde meldingene som «Slettet bruker» | NFR-9: lagre minst mulig. Meldingene kan inneholde personopplysninger. Det er enkelt og testbart. Teksten før sletting (FR-4) sier det. |
| 12 | Trukket interesse, fjernet hjelper, avbrudd | Samtalen **beholdes** og kan leses, men ikke skrives i. Melder hjelperen interesse igjen, åpnes **samme** samtale, og en ny melding legges til | Slette samtalen | Begge kan se hva som ble avtalt. Unik `samtale(oppdrag_id, hjelper_id)` gir én samtale per par. |
| 13 | Tallet i menyen | **Antall uleste meldinger** fra motparter, i alle samtaler til sammen. Vises ikke ved 0. Leses som «Meldinger, 2 uleste» | Antall samtaler med uleste | Stemmer med «2 nye» i raden, som også teller meldinger. |
| 14 | Når noe regnes som lest | **Når samtalen åpnes**, er alt i den lest for den som åpner. Egne meldinger er alltid lest. Lest-status lagres som id-en til siste leste melding, ikke som et tidspunkt | Egen «Merk som lest»-knapp | Det er enklest for Kari. Id-er øker alltid, så to meldinger i samme sekund gir ikke feil tall. |
| 15 | Rekkefølgen i menyen | **Oppdrag · Mine oppdrag · Meldinger · Profil** | Meldinger først | «Ved siden av oppdrag» (Heidi). Profil står fortsatt sist. |
| 16 | Mockupene | **Oppdateres ikke.** EXPERIENCE.md og DESIGN.md gjelder | Nye mockups | Samme valg som for FR-27. Tiden går heller til koden og testene. |

**Innsats:** middels til høy. Story 7.1 tar cirka 1,5 dager og 7.2 cirka en halv dag.
**Risiko:** middels.
- Fire menyvalg i bunnmenyen ved 320 px: «Mine oppdrag» og «Meldinger» med tall bryter over to linjer. Reglene i DESIGN.md tillater det, og T1 sjekker vannrett rulling.
- Fristen: Epic 7 er Bør, kuttrekkefølgen er bestemt, og 6.3 ligger fast.
- Sletting av konto (FR-4) berører en ny tabell. Testen i AD-8, som feiler slettingen til slutt med vilje, utvides.

**Sjekkpunkter (erstatter de gjenstående i Epic List):**

| Dato | Skal være ferdig | Hvis ikke |
|---|---|---|
| søndag 6. des. | Story 7.1 merget | Kutt 5.2. Fortsett med 7.1 |
| tirsdag 8. des. | Story 7.2 merget | Kutt 7.2 (tallet og uleste). 7.1 virker alene |
| torsdag 10. des. | Epic 7 ferdig eller kuttet | Start 6.3 uansett |
| lørdag 12. des. | Story 6.3 | Lever det som er ferdig, med kuttene dokumentert i PRD §9.2 |

## 4. Detaljerte endringer

### 4.1 PRD (`prds/prd-G22-…-2026-11-05/prd.md`)

**Ordlisten (§3), nye begreper etter «Interessert»:**

```markdown
- **Samtale** – Meldingene mellom oppdragsgiveren og én hjelper om ett oppdrag. Et oppdrag kan ha én samtale per hjelper som har meldt interesse. Samtalen opprettes når hjelperen melder interesse første gang (FR-28).
- **Melding** – En tekst i en samtale, skrevet av oppdragsgiveren eller hjelperen (FR-28). Ikke det samme som kvitteringer og feilmeldinger i appen.
- **Meldinger** – Siden med alle samtalene til brukeren. Menyvalget heter «Meldinger» (FR-29, NFR-11).
```

**Ny §4.9, etter §4.8:**

```markdown
### 4.9 Meldinger

Oppdragsgiveren og hver interessert kan skrive til hverandre i appen, både før og etter at hjelperen er valgt. Uten varsler (§6.2) ser brukeren nye meldinger på tallet ved «Meldinger» i menyen.

#### FR-28: Samtale om et oppdrag
Oppdragsgiveren og en hjelper som har meldt interesse for oppdraget, kan sende meldinger til hverandre.
**Sporing:** UJ-1, UJ-2 · — · — (tillegg fra Heidi 2026-12-03, §9.2) · **Prioritet:** Bør

**Konsekvenser (testbare):**
- Samtalen opprettes når hjelperen melder interesse for oppdraget første gang (FR-12). Skrev hjelperen en melding ved interessen, blir den første melding i samtalen. Melder hjelperen interesse igjen etter å ha trukket den, brukes samme samtale.
- Bare oppdragsgiveren og hjelperen ser samtalen. Andre får samme svar som for en samtale som ikke finnes.
- Begge kan sende meldinger når
  - status er Åpen og hjelperen er interessert, også når tidspunktet er passert, eller
  - hjelperen er valgt hjelper og status er Hjelper valgt eller Utført.
  Ellers kan samtalen leses, men nye meldinger avvises, og samtalen sier hvorfor (interessen er trukket, en annen hjelper er valgt, hjelperen er fjernet eller har trukket seg, eller oppdraget er avbrutt).
- En melding er 1–1 000 tegn etter samme normalisering som andre tekstfelt. Tom melding og for lang melding avvises med melding ved feltet, og teksten beholdes.
- Dobbel innsending av samme skjema gir én melding (§4.0).
- Meldingene vises i samtalen med eldste først, med avsender («Du» eller navnet) og tidspunkt. Hjelpeteksten ved feltet er «Ikke del adresse eller telefonnummer før hjelperen er valgt.» (NFR-9).
- Detaljene (FR-9) har en lenke til samtalen for den interesserte, for valgt hjelper og, ved hver interessert i lista, for oppdragsgiveren (FR-14).
- Nye meldinger fra motparten vises når siden lastes på nytt. Samtalen har lenken «Se etter nye meldinger».

#### FR-29: Meldinger-fanen og uleste meldinger
Brukeren ser alle samtalene sine på ett sted, og ser hvor mange meldinger som er uleste.
**Sporing:** UJ-1, UJ-2 · — · — (tillegg fra Heidi 2026-12-03, §9.2) · **Prioritet:** Bør

**Konsekvenser (testbare):**
- «Meldinger» viser alle samtaler der brukeren er oppdragsgiver eller hjelper. For hver samtale vises oppdragets tittel som overskrift og lenke, navnet på motparten, antall uleste meldinger i ord («2 nye meldinger») når det er minst én, starten av siste melding («Du: …» når brukeren skrev den, eller «Ingen meldinger ennå.») og når den ble sendt.
- Har oppdraget bilde (FR-27), og kan brukeren se detaljene (FR-9), vises miniatyren av bildet ved samtalen. Ellers vises ingen miniatyr.
- Samtaler med uleste meldinger står først. Innenfor hver gruppe er samtalen med nyeste melding først, og en samtale uten meldinger sorteres etter når den ble opprettet.
- En melding er ulest til mottakeren åpner samtalen. Egne meldinger er aldri uleste. Når samtalen åpnes, merkes de nye meldingene med «Ny» i den visningen.
- Menyvalget «Meldinger» (NFR-11) viser antall uleste meldinger i alle samtalene til sammen. Tallet regnes ut på nytt ved hver sidelasting, vises ikke når det er 0, og skjermleser leser det sammen med menyvalget (for eksempel «Meldinger, 2 uleste»).
- Ingen samtaler gir en tomtilstand med forklaring og lenke til oversikten.
```

**Endringer i eksisterende tekst:**
- **FR-4, teksten før sletting:** «… og at samtalene dine (FR-28) slettes, også meldingene fra den andre.» **Tabellen, ny rad:** «Samtaler der brukeren er oppdragsgiver eller hjelper | Slettes med alle meldingene (FR-28)».
- **FR-9, første punkt:** legg til «og en lenke til samtalen for partene (FR-28)».
- **FR-12, nytt punkt:** «Interessen oppretter samtalen med oppdragsgiveren, og meldingen blir første melding i den (FR-28).»
- **FR-13, nytt punkt:** «Samtalen beholdes, men det kan ikke sendes nye meldinger i den før hjelperen melder interesse igjen (FR-28).»
- **FR-14, første punkt:** «… med lenke til profilen **og til samtalen (FR-28)**.»
- **FR-17, nytt punkt:** «Samtalen med den tidligere valgte hjelperen beholdes, men det kan ikke sendes nye meldinger i den (FR-28).»
- **FR-18, punktet om tallet i menyen:** legg til «Meldinger er det eneste stedet appen lagrer hva brukeren har sett (FR-29). Merkene i Mine oppdrag påvirkes ikke.»
- **NFR-9:** legg til «meldinger mellom partene (FR-28)» blant innhold brukeren selv legger inn, og «hvilke meldinger som er lest» blant data appen trenger for å virke. Nytt punkt: «Hjelpeteksten ved meldingsfeltet ber brukeren ikke dele adresse eller telefonnummer før hjelperen er valgt (FR-28).»
- **NFR-11:** «… en fast meny med **fire** valg: Oppdrag, Mine oppdrag, **Meldinger** og Profil. Ved «Mine oppdrag» står antall oppdrag som trenger handling (FR-18), **og ved «Meldinger» antall uleste meldinger (FR-29)**.» I «Testes ved»: «… og de automatiske testene for tallene i FR-18 og FR-29.»
- **NFR-12, «Testes ved»:** «… melding ved interesse, **melding i en samtale**, kommentar …»
- **§6.1, tabellen:** Bør = «FR-22, FR-23–FR-26, FR-27, **FR-28, FR-29**». Nye punkter:
  - «**Kuttes FR-29:** Ingen uleste og intet tall ved «Meldinger». Samtalene sorteres med nyeste melding først. NFR-9 og NFR-11 mister linjene om lest-status og tallet.»
  - «**Kuttes FR-28 (og dermed FR-29):** Menyen har tre valg. FR-4, FR-9, FR-12, FR-13, FR-14, FR-17, NFR-9, NFR-11 og NFR-12 mister linjene om samtaler, og sidene tas ut av SM-5.»
- **§6.2:** raden «Meldinger/chat i appen» fjernes. Raden om varsler får tillegget «… for å se endringer **og nye meldinger**».
- **SM-1:** «FR-1–FR-**29**».
- **SM-5:** legg til «Meldinger (med samtaler og tom), samtale (der det kan skrives, og der det ikke kan skrives) og samtale med feil».
- **§9.1:** ny rad «— | Meldinger: tillegg fra produkteier, utsatt i briefen (§9.2) | FR-28, FR-29».
- **§9.2, ny rad:** «Meldinger i appen | Utsatt til senere trinn | **Avvik (2026-12-03):** samtaler mellom oppdragsgiveren og hver interessert, fanen «Meldinger» med miniatyr av oppdragsbildet, og tall for uleste i menyen (FR-28, FR-29). Bør. Bygges før story 5.2 og 6.3, mot motmålet SM-C2 | Heidi testet appen og fant at partene ikke kan avklare noe før valget, uten å dele telefonnummer. Story 6.3 ligger fast, og kravene er Bør, så innleveringen avhenger ikke av dem.»
- **Frontmatter og topptabell:** `updated: 2026-12-03`, versjon 1.4.
- **Endringslogg:** «2026-12-03 | 1.4 | Nye FR-28 Samtale om et oppdrag og FR-29 Meldinger-fanen og uleste meldinger (Bør), fra Heidi etter test av appen. Ny §4.9 og tre begreper i §3. Linjer i FR-4, FR-9, FR-12, FR-13, FR-14, FR-17, FR-18, NFR-9, NFR-11, NFR-12, §6.1, §6.2, SM-1, SM-5, §9.1 og §9.2. Avvik fra SM-C2 begrunnet i §9.2. Se sprint-change-proposal-2026-12-03.md.»

### 4.2 Arkitekturspine (`ARCHITECTURE-SPINE.md`)

**Ny AD-19, etter AD-18:**

```markdown
### AD-19 — Samtaler eies av `oppdrag`, og lest-status er den eneste lagrede «sett»-tilstanden [ADOPTED]

- **Binds:** FR-28, FR-29, FR-4, FR-9, FR-12, FR-13, FR-14, FR-17, NFR-9, NFR-11
- **Prevents:** at en annen enn partene leser en samtale, at det kan skrives etter at hjelperen er ute av oppdraget, sirkulære importer mellom en meldingsslice og `oppdrag`, feil tall for uleste når to meldinger kommer samme sekund, og at meldinger blir liggende etter sletting av konto.
- **Rule:**
  - **Eier:** `oppdrag` eier `samtale` og `melding` (AD-1). Reglene ligger i `oppdrag/meldinger.py`, som rutene kaller som de kaller `service.py`.
  - **Tabeller:** `samtale(id, oppdrag_id, hjelper_id, opprettet, giver_lest_til, hjelper_lest_til)` med unik-constraint `(oppdrag_id, hjelper_id)`. `*_lest_til` er id-en til siste leste melding (NULL = ingenting lest). `melding(id, samtale_id, avsender_id, tekst, opprettet, skjema_id)` med unik-constraint på `skjema_id`.
  - **Opprettes:** `meld_interesse` (FR-12) finner eller lager samtalen i samme transaksjon og legger inn meldingen ved interessen som første melding fra hjelperen, hvis den ikke er tom.
  - **Tilgang:** én funksjon, `samtale_for(db, samtale_id, seer)`, gir samtalen bare til oppdragsgiveren og hjelperen. Ellers `FinnesIkke` (samme 404).
  - **Kan skrive:** én funksjon, `kan_skrive(db, samtale) -> (bool, grunn)`, beregnes ved lesing (AD-3): status `apen` og en `interesse` finnes, eller `valgt_hjelper_id = hjelper_id` og status `hjelper_valgt` eller `utfort`. `send_melding` sjekker det i samme transaksjon som den skriver.
  - **Unntak fra AD-2:** å sende en melding øker ikke `oppdrag.versjon`. En melding er ikke en statusovergang, og økt versjon ville gitt bildet ny URL (AD-18). I SQLite gjør `BEGIN IMMEDIATE` at sjekk og skriving ikke kan blandes med en statusendring. I Postgres kan en melding som sendes i samme øyeblikk som hjelperen fjernes, bli lagret. Det godtas, fordi meldingen bare når de to partene.
  - **Dobbel innsending:** `skjema_id` blir `Duplikat`, og brukeren sendes tilbake til samtalen (AD-2).
  - **Lest:** GET av samtalen setter seerens `*_lest_til` til nyeste melding-id i samme forespørsel (egen `with db.begin():` i GET-ruta). Meldinger med id større enn den gamle verdien får «Ny» i visningen. `send_melding` setter avsenderens `*_lest_til` til den nye meldingen. Uleste = meldinger fra motparten med id over seerens `*_lest_til`. Det er den eneste lagrede «sett»-tilstanden. Merkene i FR-18 beregnes fortsatt uten (AD-3).
  - **Menyen:** menykroken (AD-1) gir `Menytall(mine_oppdrag: int, meldinger: int)` fra `core/domene.py`, og kroken bruker én spørring for hvert tall.
  - **Sletting:** `profil/service.py` (AD-8) sletter alle samtaler der brukeren er oppdragsgiver eller hjelper, med meldinger, **før** oppdragene i FR-4-tabellen behandles. Ingen `ON DELETE CASCADE`. Trukket interesse, fjernet hjelper og avbrudd sletter ikke samtalen.
  - **Miniatyr:** lista bruker `/oppdrag/{id}/bilde/liten` bare når seeren kan se detaljene (samme regel som AD-18). Ellers ingen `<img>`.
  - **Ingen sanntid:** ingen polling og ingen websockets (AD-15 står).
```

**Endringer i eksisterende tekst:**
- **Frontmatter:** `updated: '2026-12-03'`, og `FR-28` og `FR-29` legges til i `binds`.
- **AD-1, eiertabellen:** `oppdrag` eier også `samtale` og `melding`. Kroken heter `(db, bruker_id) -> Menytall`.
- **AD-2:** under «Andre skrivinger»: «Unntak: å sende en melding (AD-19).» Under «Engangsregler»: legg til `samtale(oppdrag_id, hjelper_id)` og `melding.skjema_id`.
- **AD-3:** nytt punkt: «**Uleste meldinger** (FR-29) beregnes ved lesing fra `*_lest_til` i `samtale` (AD-19). Lest-status er lagret. Det er unntaket fra «ingen lagring av hva brukeren har sett».»
- **AD-8:** nytt punkt: «`oppdrag` sletter brukerens samtaler med meldinger først (AD-19).»
- **AD-11:** meldingstekst er bruker-tekst. Den vises med `white-space: pre-line`, aldri med `|safe`.
- **URL-er og rutenavn:** legg til `/meldinger` (`oppdrag.meldinger`) og `/meldinger/{samtale_id:int}` (GET `oppdrag.samtale`, som viser og merker lest. POST `oppdrag.send_melding`).
- **Rendring:** `core.render` legger til `menytall` (begge tallene), og `base.html` viser `nav-badge` ved «Mine oppdrag» og «Meldinger».
- **Logging:** «… KI-tekst **og meldingstekst** logges aldri.»
- **Tester:** fabrikken `lag_melding` (og `lag_samtale`) i `tests/conftest.py`.
- **Datamodell:** `OPPDRAG ||--o{ SAMTALE : har`, `BRUKER ||--o{ SAMTALE : "hjelper i"`, `SAMTALE ||--o{ MELDING : har` og `BRUKER ||--o{ MELDING : skriver`.
- **Kildetre:** `oppdrag/` får «FR-28, FR-29: meldinger.py», og `templates/oppdrag/` får `meldinger.html` og `samtale.html`.
- **Capability → Architecture Map:** ny rad «FR-28, FR-29 meldinger | oppdrag (`meldinger.py`), core (menykroken) | AD-19, AD-1, AD-3, AD-8, AD-11, AD-16».

### 4.3 EXPERIENCE.md

- **Information Architecture, menyen:** «**fire** valg i fast rekkefølge – **Oppdrag · Mine oppdrag · Meldinger · Profil**.»
- **Aktivt menyvalg på undersider:** ny rad «Samtale | «Meldinger»». Lenker til samtalen fra detaljene går dit også.
- **Nytt avsnitt «Antall ved «Meldinger»»** (`{components.nav-badge}`): antall uleste meldinger fra motparter (FR-29). Vises ikke ved 0. Skjermleser: «Meldinger, 2 uleste».
- **Flatetabellen, to nye rader:**
  - «Meldinger | Meny | Overskrift «Meldinger». Når noe er ulest, linja «Du har 2 uleste meldinger.» under overskriften. Én `samtale-rad` per samtale, sortert som i FR-29. Tomtilstand: «Du har ingen samtaler ennå. En samtale starter når noen melder interesse for et oppdrag ditt, eller når du melder interesse for et oppdrag.», og lenken «Se ledige oppdrag». | FR-29».
  - «Samtale | Rad i Meldinger; «Skriv til Kari» / «Skriv til Amir» i detaljer | `h1` = oppdragets tittel. Under: «Samtale med Amir», lenkene «Se oppdraget» (bare når seeren ser detaljene) og «Se profil», og lenken «Skriv en melding» (hopper til feltet) når det kan skrives. Meldingene i en `<ol>`, eldste først. Hver har avsender («Du» eller navnet), tidspunkt, «Ny» på uleste og teksten. Nederst feltet «Ny melding til Amir» med teller (1 000) og hjelpeteksten «Ikke del adresse eller telefonnummer før hjelperen er valgt.», knappen «Send» (primær) og lenken «Se etter nye meldinger». Når det ikke kan skrives, står grunnen i stedet for feltet (se Voice and Tone). | FR-28».
- **Oppdragsdetaljer etter rolle og status:** lenken «Skriv til Kari» står for den interesserte og for valgt hjelper, under teksten eller telefonboksen. Hos oppdragsgiveren står «Skriv til Amir» ved hver interessert i lista, ved siden av «Se profil», og ved telefonboksen når hjelperen er valgt. Lenkene er sekundære og står aldri inne i en annen lenke.
- **Voice and Tone, nye tekster:**
  - Kvittering: «Meldingen er sendt.»
  - Feil ved feltet: «Skriv en melding.» og «Teksten kan ha høyst 1000 tegn. Nå har den 1012.»
  - Grunner når det ikke kan skrives:
    - til hjelperen: «Du har trukket interessen. Meld interesse igjen for å skrive.» / «Kari valgte en annen hjelper.» / «Du er ikke lenger hjelper på dette oppdraget.» / «Oppdraget er avbrutt.»
    - til oppdragsgiveren: «Amir har trukket interessen.» / «Du valgte en annen hjelper.» / «Amir er ikke lenger hjelper på oppdraget.» / «Oppdraget er avbrutt.»
  - Rad: «2 nye meldinger» (skjult tekst foran: «Ulest: »), «Du: …», «Ingen meldinger ennå.»
- **Component Patterns:** avsnittet «Meldinger» får nytt navn, **«Kvitteringer og feil»**. Nytt avsnitt **«Samtaler»**:
  - **`samtale-rad`:** lenkerad (som `list-row`) med miniatyren til venstre (72 × 72 px, `object-fit: cover`, `alt=""`, `loading="lazy"`). Tittelen er lenken og `h2`, og linjene under er motparten, «2 nye meldinger» som `action-tag`, siste melding (høyst to linjer, brytes, aldri ellipse midt i et ord – kuttes på serveren ved 120 tegn med «…») og tidspunktet. Lenken har `aria-describedby` til linjene under.
  - **`melding`:** egne meldinger har flaten `chip-bg`, og motpartens har `surface-card`, begge med kant. Avsender står alltid som tekst, så fargen ikke er eneste forskjell. Egne meldinger står ikke til høyre på smal skjerm.
- **Fokus og opplesning, nye rader:**
  - «Send» i samtalen (sidelasting) | Den nye meldingen (`li` med `tabindex="-1"`, `?fokus=ny`) | Meldingen, fordi den får fokus
  - «Send» med feil | Feiloppsummeringen, som ellers
  - «Skriv en melding» | Feltet «Ny melding til …» | –
- **Accessibility Floor, sidetitler:** «Meldinger – Nabolagshelten» og «Måke snø i innkjørselen – samtale med Amir – Nabolagshelten».
- **T1:** legg til «Meldinger (med samtaler, med uleste og tom), samtale der det kan skrives, der det ikke kan skrives, og med feil».
- **T2 og T3:** Meldinger og en samtale er med (tilleggsrunde i story 7.1 og 7.2).
- **Sporing:** ny rad «FR-28, FR-29 | Information Architecture (Meldinger, Samtale), § Oppdragsdetaljer etter rolle og status, Component Patterns § Samtaler, Voice and Tone, nav-badge».
- **Endringer fra skissene, ny rad:** «Meldinger: fjerde menyvalg, samtaler per oppdrag og hjelper, tall for uleste. Tillegg fra Heidi 2026-12-03. Mockupene er ikke oppdatert. | FR-28, FR-29, NFR-11».
- **Ingen andre sider:** setningen får «Meldinger» og «Samtale» med.

### 4.4 DESIGN.md

- **bottom-nav:** «**fire** like brede valg (`repeat(4, minmax(0, 1fr))`)». Teksten brytes som før. Ikon for Meldinger: snakkeboble, alltid med tekst.
- **nav-badge:** «Antall ved «Mine oppdrag» **og «Meldinger»**».
- **Kort og rader:** `samtale-rad` og `melding` som beskrevet i EXPERIENCE.md, med tokens som allerede finnes. Ingen nye farger.

### 4.5 Epics (`epics.md`)

**Inventar:** FR-28 og FR-29 under en ny overskrift «Meldinger (§4.9, Bør)». **Prioritet:** «Bør = FR-22–FR-29». NFR-11 får fire valg.

**Ny AR-32 Meldinger (AD-19):** sammendrag av AD-19 (eier, tabeller, `samtale_for`, `kan_skrive`, unntaket fra AD-2, lest-status som id, `Menytall`, sletting først i FR-4, miniatyr bare med innsyn, ingen polling).

**Nye UX-DR:**
- **UX-DR34 Meldinger og samtale:** flatene, tekstene, fokusreglene og sidetitlene fra EXPERIENCE.md, `samtale-rad`, `melding`, lenkene «Skriv til …» i detaljene, ingen polling og «Se etter nye meldinger».
- **UX-DR35 Fire menyvalg:** bunnmeny med 4 kolonner, `nav-badge` på to valg, og tekst som brytes ved 320 px.

**FR Coverage Map:** «FR-28 | Epic 7 | Samtale om et oppdrag (Bør), story 7.1» og «FR-29 | Epic 7 | Meldinger-fanen og uleste (Bør). Lista og miniatyren kommer i 7.1, uleste og tallet i 7.2». NFR-11: «Epic 1 (meny), Epic 3 (antallet ved «Mine oppdrag»), Epic 7 (fjerde valg og antallet ved «Meldinger»)».

**Epic List:** ny tekst for sjekkpunktene (§3). Ny Epic 7:

```markdown
### Epic 7: Meldinger (Bør)
Kari og de som har meldt interesse, kan skrive til hverandre i appen, både før og etter at hjelperen er valgt. Alle samtalene samles under «Meldinger» i menyen, med oppdragets tittel og bilde, og tallet i menyen viser uleste meldinger. Tillegg fra Heidi 2026-12-03. Bygges før story 6.3 og 5.2.
**FRs covered:** FR-28, FR-29 (og linjene om samtaler i FR-4, FR-9, FR-12, FR-13, FR-14, FR-17)
**Også:** NFR-5, NFR-7, NFR-9, NFR-10, NFR-11, NFR-12; AR-32; UX-DR34, UX-DR35.
```

**Ny story 7.1:**

```markdown
### Story 7.1: Samtale om et oppdrag og fanen «Meldinger»

Som oppdragsgiver eller interessert
vil jeg kunne skrive til den andre om oppdraget i appen, og finne alle samtalene mine på ett sted,
slik at vi kan avklare spørsmål før og etter valget uten å dele telefonnummer.

**Krav:** FR-28, FR-29 (lista, miniatyren og tomtilstanden), FR-4, FR-9, FR-12, FR-13, FR-14, FR-17, NFR-5, NFR-9, NFR-10, NFR-11, NFR-12, AD-19, AR-32; UX-DR34, UX-DR35. **Kan kuttes** (Bør).

**Acceptance Criteria:**

**Gitt** et åpent oppdrag fra Kari
**Når** Amir melder interesse med meldingen «Har egen spade»
**Så** finnes én samtale mellom Kari og Amir om oppdraget, med «Har egen spade» som første melding fra Amir (FR-12, FR-28)
**Og** melder Amir interesse uten melding, opprettes samtalen uten meldinger.

**Gitt** en samtale der det kan skrives
**Når** Kari skriver en melding og trykker «Send»
**Så** lagres meldingen, siden lastes med den nye meldingen i fokus, og Amir ser den med Karis navn og tidspunktet neste gang han åpner samtalen (FR-28).

**Gitt** en tom melding, bare mellomrom, eller 1 001 tegn
**Når** den sendes
**Så** vises «Skriv en melding.» eller «Teksten kan ha høyst 1000 tegn. Nå har den 1001.» ved feltet, ingenting lagres, og teksten beholdes (NFR-10).

**Gitt** samme skjema sendt to ganger (samme `skjema_id`)
**Når** begge forespørslene kommer
**Så** finnes bare én melding, og den andre sendes tilbake til samtalen (AD-19, NFR-5).

**Gitt** en tredje bruker, også en annen interessert på samme oppdrag
**Når** hen åpner samtalen eller sender en melding direkte til serveren
**Så** er svaret samme 404 som for en samtale som ikke finnes (FR-28, NFR-5).

**Gitt** hver situasjon i tabellen (interesse trukket, annen hjelper valgt, hjelper fjernet, hjelper trakk seg, oppdraget avbrutt)
**Når** en av partene åpner samtalen
**Så** vises meldingene, feltet er borte, grunnen står med teksten fra EXPERIENCE.md, og en melding sendt direkte til serveren avvises (FR-13, FR-17, FR-28)
**Og** på Åpen der tidspunktet er passert, og på Hjelper valgt og Utført med valgt hjelper, kan begge skrive.

**Gitt** en hjelper som trakk interessen
**Når** hen melder interesse igjen med en ny melding
**Så** brukes samme samtale, og den nye meldingen legges til etter de gamle (FR-28).

**Gitt** detaljene
**Når** den interesserte, valgt hjelper eller oppdragsgiveren åpner dem
**Så** finnes lenken «Skriv til Kari» eller, hos oppdragsgiveren, «Skriv til Amir» ved hver interessert og ved telefonboksen, og ingen lenke står inne i en annen lenke (FR-9, FR-14, UX-DR34).

**Gitt** en innlogget bruker
**Når** hen ser menyen
**Så** er valgene Oppdrag · Mine oppdrag · Meldinger · Profil, under 768 px i en bunnmeny med fire kolonner, og ved 320 px brytes teksten uten vannrett rulling (NFR-11, UX-DR35)
**Og** på en samtale er «Meldinger» markert med `aria-current="true"`.

**Gitt** «Meldinger»
**Når** brukeren har samtaler
**Så** står hver samtale som en `samtale-rad` med oppdragets tittel som lenke (`h2`), motpartens navn, starten av siste melding («Du: …» eller «Ingen meldinger ennå.») og tidspunktet, med nyeste melding først (FR-29)
**Og** når oppdraget har bilde og brukeren kan se detaljene, vises miniatyren med `alt=""`. Ellers vises ingen `<img>`
**Og** uten samtaler vises tomtilstanden med lenken «Se ledige oppdrag».

**Gitt** en bruker som er part i samtaler, både som oppdragsgiver og som hjelper
**Når** hen sletter kontoen (FR-4)
**Så** finnes ingen av samtalene og meldingene hens i databasen, teksten før sletting sier det, og testen i AD-8, som feiler slettingen til slutt med vilje, viser at ingenting er slettet når slettingen feiler.

**Gitt** `<script>alert(1)</script>` i en melding
**Når** samtalen og lista vises
**Så** står teksten som tekst (NFR-12), og linjeskift i meldingen vises som linjeskift.

**Gitt** seed
**Når** eksempeldataene lastes
**Så** finnes samtaler mellom testbrukerne: en før valget (med melding ved interessen), en med valgt hjelper, og en der det ikke kan skrives (annen hjelper valgt), minst én på et oppdrag med bilde (NFR-2)
**Og** README beskriver hvilke testbrukere som har samtaler.

**Gitt** T1
**Når** testen kjøres
**Så** er Meldinger (med samtaler og tom), samtale der det kan skrives, der det ikke kan skrives, og med feil, uten brudd på nivåene «serious» eller «critical», og uten vannrett rulling ved 320 px
**Og** en kort T2-runde (tastatur) og T3-runde (skjermleser) gjennom å sende en melding og åpne Meldinger er lagt til protokollene i `docs/tester/`.
```

**Ny story 7.2:**

```markdown
### Story 7.2: Uleste meldinger og tall i menyen

Som bruker uten varsler
vil jeg se i menyen at noen har skrevet til meg, og hvilke samtaler som har nye meldinger,
slik at jeg svarer uten å lete gjennom alle samtalene.

**Krav:** FR-29, NFR-11, AD-19 (lest-status), AR-32; UX-DR34, UX-DR35. **Kan kuttes** (Bør), etter 5.2.

**Acceptance Criteria:**

**Gitt** at Amir har sendt to meldinger Kari ikke har sett
**Når** Kari laster en hvilken som helst side
**Så** viser menyen «Meldinger» med tallet 2, som skjermleser leser som «Meldinger, 2 uleste», og tallet vises ikke ved 0 (FR-29, NFR-11).

**Gitt** samme situasjon
**Når** Kari åpner «Meldinger»
**Så** står linja «Du har 2 uleste meldinger.» under overskriften, samtalen står først med «2 nye meldinger» (med skjult «Ulest: »), og samtaler med uleste står foran de andre (FR-29).

**Gitt** samme situasjon
**Når** Kari åpner samtalen
**Så** har de to meldingene «Ny» i denne visningen, og etterpå er tallet i menyen 0 og «Ny» borte ved neste lasting (FR-29).

**Gitt** at Kari sender en melding
**Når** hun ser menyen
**Så** teller ikke hennes egen melding som ulest, verken for henne eller som mer enn én ulest for Amir.

**Gitt** to meldinger med samme tidspunkt
**Når** den ene er lest
**Så** er tallet riktig, fordi lest-status lagres som melding-id (AD-19).

**Gitt** samtaler med uleste meldinger fra flere oppdrag
**Når** menyen vises
**Så** er tallet summen av uleste meldinger fra motparter i alle samtalene til brukeren, og bare de (en test med to brukere og tre samtaler).

**Gitt** seed
**Når** eksempeldataene lastes
**Så** har minst én testbruker uleste meldinger, slik at tallet synes ved første innlogging (NFR-2).

**Gitt** T1
**Når** testen kjøres
**Så** er Meldinger med uleste og bunnmenyen med to tall ved 320 px uten brudd og uten vannrett rulling
**Og** T3-runden fra 7.1 er utvidet med tallet i menyen og «Ny» i samtalen.
```

**Story 6.3, nytt akseptansekriterium:**

```markdown
**Gitt** at Epic 7 er bygget (eller kuttet)
**Når** README leses
**Så** nevner den meldinger og hvilke testbrukere som har samtaler og uleste meldinger, eller kuttet med begrunnelse i statustabellen.
```

**Story 6.3, kriteriet om NFR-9:** «… innhold brukeren selv legger inn (også meldinger), lest-status for meldinger …»

### 4.6 sprint-status.yaml

```yaml
  # Epic 7 (Meldinger, Bør) bygges før 6.3 og 5.2 (sprint-change-proposal-2026-12-03)
  epic-7: backlog
  7-1-samtale-om-et-oppdrag-og-fanen-meldinger: backlog
  7-2-uleste-meldinger-og-tall-i-menyen: backlog
  epic-7-retrospective: optional
```

Og en kommentar ved `5-2-…`: «# Bygges etter Epic 7, kuttes først (sprint-change-proposal-2026-12-03)».

## 5. Overlevering

**Omfang: Moderat.** Backloggen endres, og PRD, arkitektur og UX får nye krav. Det trengs ingen ny plan for hele produktet.

| Rolle | Ansvar |
|---|---|
| Heidi (produkteier) | Godkjenner forslaget. Bestemmer om rekkefølgen og Bør-statusen skal stå. |
| Claude (PM/arkitekt i denne økten) | Fører endringene i §4.1–§4.6 inn i PRD, arkitekturspinen, EXPERIENCE.md, DESIGN.md, epics.md og sprint-status.yaml i én commit med ID-ene (FR-28, FR-29, AD-19). |
| Utvikler (`bmad-build`) | Story 7.1 og 7.2, etter regelen for autonom kjøring som gjelder for Epic 2 og 3 (kjører ferdig, merger ved grønn CI). |

**Suksesskriterier:**
- Kari og Amir kan skrive til hverandre før og etter valget, og ingen andre kan lese samtalen (automatiske tester mot serveren).
- «Meldinger» i menyen viser samtalene med tittel, miniatyr, motpart og uleste, og tallet stemmer.
- Sletting av konto etterlater ingen meldinger.
- T1 er grønn med de nye sidene, og T2 og T3 har tilleggsrunder.
- Story 6.3 er ferdig 12.12, uansett hvor langt Epic 7 er kommet.
