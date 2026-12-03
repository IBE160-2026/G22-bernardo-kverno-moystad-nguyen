# Epic 7 Context: Meldinger (Bør)

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Epic 7 lar oppdragsgiveren (Kari) og hver som har meldt interesse (Amir), skrive til hverandre i appen, både før og etter at hjelperen er valgt. Da kan de avklare spørsmål uten å dele telefonnummer før valget. Alle samtalene samles under et fjerde menyvalg, «Meldinger», med oppdragets tittel og miniatyr av bildet. Tallet ved menyvalget viser uleste meldinger, siden appen ikke har varsler. Heidi la til epicen 2026-12-03 etter å ha testet appen. Den er Bør og kan kuttes uten at innleveringen blir ufullstendig. Rekkefølgen er 7.1 → 7.2 → 6.3 → 5.2 (hvis tid). Kuttrekkefølgen er 5.2, så 7.2, så 7.1. Sjekkpunkter: 7.1 merget søndag 6.12, 7.2 merget tirsdag 8.12 (ellers kuttes 7.2), og 6.3 starter senest torsdag 10.12 uansett.

## Stories

- Story 7.1: Samtale om et oppdrag og fanen «Meldinger»
- Story 7.2: Uleste meldinger og tall i menyen

## Requirements & Constraints

- **Samtalen opprettes** når hjelperen melder interesse første gang, også uten melding. Meldingen ved interessen blir første melding. Melder hjelperen interesse på nytt etter å ha trukket den, brukes samme samtale. Ingen kan starte en samtale med en som ikke har meldt interesse. Oppdragsgiveren kan skrive først i en samtale som finnes.
- **Tilgang:** bare oppdragsgiveren og den hjelperen samtalen gjelder. Alle andre, også andre interesserte på samme oppdrag, får samme 404 som for en samtale som ikke finnes.
- **Når det kan skrives:** status Åpen og hjelperen er interessert (også etter tidspunktet, så de kan avtale et nytt), eller hjelperen er valgt hjelper og status er Hjelper valgt eller Utført. Ellers kan samtalen leses, men nye meldinger avvises på serveren, og grunnen vises (interesse trukket, annen hjelper valgt, fjernet, trakk seg, avbrutt). Trukket interesse, fjernet hjelper og avbrudd sletter ikke samtalen.
- **Melding:** 1–1 000 tegn etter samme normalisering som andre tekstfelt. Tom eller for lang melding gir feil ved feltet, ingenting lagres, og teksten beholdes. Dobbel innsending av samme skjema gir én melding.
- **Visning:** eldste først, avsender («Du» eller navnet) og tidspunkt. Tekst vises alltid som tekst (`<script>` som tekst), og linjeskift beholdes. Nye meldinger kommer bare ved ny sidelasting.
- **Meldinger-lista:** alle samtaler der brukeren er oppdragsgiver eller hjelper. Tittel som overskrift og lenke, motpartens navn, starten av siste melding («Du: …» eller «Ingen meldinger ennå.») og tidspunktet. Miniatyr bare når oppdraget har bilde og brukeren kan se detaljene, ellers ingen `<img>`. Tomtilstand med lenke til oversikten.
- **Sortering:** samtaler med uleste først (7.2). Innenfor hver gruppe nyeste melding først, og en samtale uten meldinger sorteres etter når den ble opprettet. Uten 7.2 sorteres bare etter nyeste melding.
- **Uleste (7.2):** en melding er ulest til mottakeren åpner samtalen. Egne meldinger er aldri uleste. Nye meldinger får «Ny» i visningen der samtalen åpnes. Menytallet er summen av uleste fra motparter i alle samtalene til brukeren, beregnes ved hver sidelasting, vises ikke ved 0 og leses som «Meldinger, 2 uleste». Lest-status er det eneste appen lagrer om hva brukeren har sett. Merkene i Mine oppdrag påvirkes ikke.
- **Sletting av konto:** alle samtaler der brukeren er part, slettes med alle meldingene, også motpartens. Teksten før sletting sier det. Testen som feiler slettingen med vilje til slutt, skal vise at ingenting er slettet.
- **Personvern:** hjelpeteksten ved feltet ber brukeren ikke dele adresse eller telefonnummer før hjelperen er valgt. Meldingstekst logges aldri.
- **Definition of Done:** hver regel testes direkte mot serveren, også dobbel innsending og tilgang for en tredje bruker. Seed har samtaler før valget (med melding ved interessen), med valgt hjelper, der det ikke kan skrives, og minst én på et oppdrag med bilde. 7.2 legger til at minst én testbruker har uleste. README sier hvilke testbrukere som har samtaler. Meldinger (med samtaler, med uleste og tom) og samtale (kan skrive, kan ikke skrive, med feil) er med i T1, uten vannrett rulling ved 320 px. Korte tilleggsrunder for T2 og T3 legges i protokollene i `docs/tester/`, så story 6.1 åpnes ikke igjen. Krav-ID-er (FR-28, FR-29, AD-19) står i commits og tester.

## Technical Decisions

- **Eierskap:** `oppdrag` eier `samtale` og `melding`. Reglene ligger i `app/oppdrag/meldinger.py`, som rutene kaller på samme måte som `service.py`. Ingen egen slice, fordi «Meld interesse» lager første melding, og det ville gitt sirkulære importer.
- **Tabeller:** `samtale(id, oppdrag_id, hjelper_id, opprettet, giver_lest_til, hjelper_lest_til)` med unik `(oppdrag_id, hjelper_id)`. `*_lest_til` er id-en til siste leste melding (NULL betyr at ingenting er lest). `melding(id, samtale_id, avsender_id, tekst, opprettet, skjema_id)` med unik `skjema_id`. Ingen `ON DELETE CASCADE`. Én migrering per story. Lest-kolonnene kan komme i 7.1 hvis det er enklere. Siste migrering i dag er 0009.
- **Opprettelse:** `meld_interesse` finner eller lager samtalen i samme transaksjon og legger inn en ikke-tom melding som første melding fra hjelperen.
- **Regler, beregnet ved lesing:** `samtale_for(db, samtale_id, seer)` gir samtalen bare til partene, ellers `FinnesIkke`. `kan_skrive(db, samtale) -> (bool, grunn)` gjelder både visning og `send_melding`, som sjekker i samme transaksjon som den skriver.
- **Unntak fra versjonsregelen:** å sende en melding øker ikke `oppdrag.versjon`. Ny versjon ville gitt bildet ny URL. SQLite bruker `BEGIN IMMEDIATE`. I Postgres godtas det at en melding som sendes i samme øyeblikk som hjelperen fjernes, blir lagret.
- **Dobbel innsending:** `skjema_id` som brudd på unik-constraint (fanget med SAVEPOINT) blir `Duplikat`, og brukeren sendes tilbake til samtalen.
- **Lest:** GET av samtalen setter seerens `*_lest_til` til nyeste melding-id i en egen `with db.begin():`. Det er det eneste unntaket fra at bare POST endrer. Meldinger med id over den gamle verdien får «Ny». `send_melding` setter avsenderens `*_lest_til` til den nye meldingen. Uleste er meldinger fra motparten med id over seerens verdi. Id brukes i stedet for tidspunkt, slik at to meldinger i samme sekund gir riktig tall.
- **Menyen:** menykroken skal gi `Menytall(mine_oppdrag: int, meldinger: int)` fra `core/domene.py`, med én spørring per tall. I dag gir kroken et `int` (`antall_trenger_handling`), og `core/render.py` må tilpasses.
- **Sletting:** `oppdrag` sletter brukerens samtaler med meldinger **før** resten av FR-4-tabellen behandles (`behandle_slettet_konto`, kalt fra `profil/service.slett_konto`).
- **Miniatyr:** `oppdrag.bilde_liten` brukes bare når seeren har innsyn i detaljene, med samme tilgangsregel som bildet.
- **Ruter:** `/meldinger` (`oppdrag.meldinger`) og `/meldinger/{samtale_id:int}` (GET `oppdrag.samtale`, POST `oppdrag.send_melding`). Etter «Send» kommer redirect med `?fokus=ny`.
- **Visning og sikkerhet:** meldingstekst er brukertekst. Den vises med `white-space: pre-line`, aldri `|safe` eller `Markup`. Ingen polling og ingen websockets.
- **Tester:** fabrikkene `lag_samtale` og `lag_melding` legges i `tests/conftest.py`. Testen for dobbel innsending og testen for uleste med to brukere og tre samtaler er påkrevd. Testen av `<script>` dekker samtalen og lista.

## UX & Interaction Patterns

- **Meny:** Oppdrag · Mine oppdrag · Meldinger · Profil. Under 768 px er det en bunnmeny med `repeat(4, minmax(0, 1fr))`, snakkeboble-ikon og tekst som brytes ved 320 px. `nav-badge` på «Mine oppdrag» og «Meldinger». På en samtale har «Meldinger» `aria-current="true"`.
- **Meldinger-siden:** `h1` «Meldinger», og linja «Du har 2 uleste meldinger.» / «Du har 1 ulest melding.» når noe er ulest (7.2). Tomtilstanden er «Du har ingen samtaler ennå. En samtale starter når noen melder interesse for et oppdrag ditt, eller når du melder interesse for et oppdrag.» med lenken «Se ledige oppdrag». Sidetittel: «Meldinger – Nabolagshelten».
- **`samtale-rad`:** lenkerad som `list-row`. Miniatyren til venstre er 72 × 72 px, `object-fit: cover`, `alt=""`, `loading="lazy"`, med `width`/`height`, og står over teksten under 360 px. Uten bilde er det ingen plassholder. Tittelen er lenken og `h2`. Linjene under er motpart, «2 nye meldinger» / «1 ny melding» som `action-tag` med skjult «Ulest: », siste melding kuttet på serveren ved 120 tegn med «…» (brytes, aldri skjult overflyt) og tidspunkt. Lenken har `aria-describedby` til linjene under.
- **Samtale-siden:** `h1` er oppdragets tittel. Under står «Samtale med Amir», «Se oppdraget» (bare med innsyn), «Se profil» og «Skriv en melding» (hopper til feltet, bare når det kan skrives). Meldingene står i en `<ol>`, eldste først. Sidetittel: «Måke snø i innkjørselen – samtale med Amir – Nabolagshelten».
- **`melding`:** avsender i `body-strong` og tidspunkt i `ink-muted`, «Ny» som `action-tag` (7.2), så teksten. Motpartens meldinger har flaten `surface-card`. Egne har `surface-input` med 4 px stripe til venstre i `primary`. Begge står i full bredde, og avsenderen står alltid som tekst.
- **Skrivefeltet:** etiketten er «Ny melding til Amir», med teller (1 000), hjelpeteksten «Ikke del adresse eller telefonnummer før hjelperen er valgt.», «Send» (primær), lenken «Se etter nye meldinger» (`button-text`, laster siden på nytt) og et skjult engangsfelt. Feiltekstene er «Skriv en melding.» og «Teksten kan ha høyst 1000 tegn. Nå har den 1001.».
- **Grunnen i stedet for feltet:** til hjelperen: «Du har trukket interessen. Meld interesse igjen for å skrive.» / «Kari valgte en annen hjelper.» / «Du er ikke lenger hjelper på dette oppdraget.» / «Oppdraget er avbrutt.». Til oppdragsgiveren: «Amir har trukket interessen.» / «Du valgte en annen hjelper.» / «Amir er ikke lenger hjelper på oppdraget.» / «Oppdraget er avbrutt.».
- **Fokus:** etter «Send» får den nye meldingen fokus (`li` med `tabindex="-1"`, rett over feltet), og det kommer ingen egen kvittering. «Skriv en melding» flytter fokus til feltet. Fra «Skriv til …» eller en rad i lista lastes siden som vanlig, uten fokusmål.
- **Lenker i detaljene:** den interesserte og valgt hjelper får «Skriv til Kari» under teksten om interessen eller under telefonboksen. Oppdragsgiveren får «Skriv til Amir» ved hver interessert (ved siden av «Se profil») og ved telefonboksen. Når det ikke kan skrives, heter lenken «Se samtalen med …». Lenkene er sekundære og står aldri inne i en annen lenke. Navnene er fulle navn, som ellers i appen.
- **Slett konto:** tilleggsteksten «Samtalene dine slettes, også meldingene fra den andre.».
- Mockupene oppdateres ikke. EXPERIENCE.md og DESIGN.md gjelder.

## Cross-Story Dependencies

- **7.1 → 7.2:** 7.2 bygger på tabellene, `samtale_for`, lista og menyen fra 7.1. 7.1 skal virke alene hvis 7.2 kuttes: da finnes ingen uleste, ingen «Ny» og intet tall, og lista sorteres bare etter nyeste melding.
- **Fra Epic 3 (i koden):** `meld_interesse` og `trekk_interesse` i `oppdrag/service.py` må lage eller gjenbruke samtalen. `hjelperen_gar` (fjernet, trakk seg, slettet), `er_fjernet`, `valgt_hjelper_id` og `tidligere_hjelper` gir grunnlaget for `kan_skrive` og grunnteksten. Interessertlista og telefonboksen i detaljene får lenkene.
- **Fra Epic 2 og 4 (i koden):** `hent_for_visning`/`hent_bilde` er innsynsregelen for miniatyren. `behandle_slettet_konto` må slette samtaler først. Menykroken og `core/render.py` gir i dag ett tall.
- **Videre:** story 6.3 (README) nevner meldinger og testbrukerne med samtaler. Story 5.2 bygges bare hvis det er tid igjen etter Epic 7 og 6.3.
