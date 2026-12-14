# G22 ZipIT – Nabolagshelten

Gruppeprosjekt i **IBE160 Programmering med KI** ved Høgskolen i Molde, høsten 2026 (15 studiepoeng).

Repoet inneholder gruppens applikasjon og dokumentasjon av utvikling, testing og kvalitetssikring med KI.

> **For sensor: kom i gang.** Har du Git og uv, kjører du disse fem kommandoene én og én i en terminal og åpner <http://127.0.0.1:8000/> i nettleseren:
>
> ```bash
> git clone https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen.git
> cd G22-bernardo-kverno-moystad-nguyen
> uv sync
> uv run python -m app.seed
> uv run uvicorn main:app --reload
> ```
>
> Logg inn som **Kari** (`kari@eksempel.no` / `kari-lokal-1`) for å se oppdrag hun har lagt ut og velge hjelper, eller som **Ola** (`ola@eksempel.no` / `ola-lokal-1`) for å se oversikten og melde interesse. Testene kjøres med `uv run pytest`. Mangler du Git eller uv, se [Forutsetninger](#forutsetninger). Alle testbrukerne står under [Testbrukere](#testbrukere-bare-for-lokal-testing). Vil du se appen uten å installere noe, kan du lage en konto med oppdiktede opplysninger i produksjonsversjonen på <https://nabolagshelten.vercel.app/registrer>.

## Nabolagshelten

Nabolagshelten er en webapp som kobler personer som trenger hjelp til små, praktiske hverdagsoppgaver – snømåking, hagearbeid, bærehjelp, dyrepass, teknologihjelp – med naboer i samme postnummer som har tid til å hjelpe.

Appen har én kjerneflyt: legge ut et oppdrag → melde interesse → velge hjelper → markere som utført → gi tilbakemelding. Fullførte oppdrag og tilbakemeldinger samles i hjelperens profil, slik at småjobber blir dokumentert erfaring. En avgrenset KI-funksjon foreslår kategori, tittel og beskrivelse når et oppdrag legges ut, men appen fungerer fullt ut uten KI.

![Oppdragsdetaljene for «Måke snø i innkjørselen» med bilde, sett av Kari, med menyen Oppdrag, Mine oppdrag, Meldinger og Profil](docs/tester/skjermbilder/readme-oppdrag-1280.png)

## Status

Frist for innlevering er 15. desember 2026. Tabellen viser status 14. desember 2026. Ingen krav er kuttet: alle Må- og Bør-krav i PRD-en (FR-1–FR-29, NFR-1–NFR-12) er levert. NFR-1 og SM-3 bekreftes av README-testen med en person utenfor gruppen 8. desember 2026 ([protokoll](docs/tester/readme-test-ekstern.md)). I første runde trengte testpersonen hjelp til å installere Git og uv. Etter at README ble rettet, kom samme testperson fra første README-steg til innlogget på 14 minutter, bare med README. Git og uv var da installert fra første runde, så installasjonen etter den rettede teksten er ikke prøvd på en helt ren maskin.

| Område | Status |
|---|---|
| Planlegging | Ferdig: product brief v2.2, PRD v1.5.3, UX-design, arkitektur (AD-1–AD-19) og epics. PRD og epics er avstemt mot det som er levert. |
| Kjerneflyt og profiler (Epic 1–4) | Ferdig, inkludert bilder, tilbakemeldinger og kontosletting |
| KI-forslag (Epic 5) | Ferdig. Mock-modus (5.1) er standard lokalt og i testene. Produksjon bruker OpenRouter (5.2) med den faste gratismodellen `meta/muse-ember-1.1:free`, byttet 13. desember 2026, se [Forslag i «Nytt oppdrag»](#forslag-i-nytt-oppdrag). |
| Meldinger (Epic 7) | Ferdig: samtaler og fanen «Meldinger» (7.1), og uleste meldinger med tall i menyen (7.2), med tilleggsrunder i T2 og T3 |
| Kvalitetssikring (Epic 6) | T2–T5 er ferdige. T6 er godtatt 4. desember 2026 med målebegrensningen i protokollen. Klargjøring for sensor (6.3) er ferdig, med README-testen over. Sluttkontrollen (#37) ble gjort 12.–14. desember 2026: CI og publisering var grønne, KI-forslag fra OpenRouter ble prøvd i produksjon, kjerneflyten ble klikket gjennom i produksjon, og testdataene ble ryddet bort. Se [leveransekontrollen](docs/tester/leveransekontroll.md#produksjon-og-sluttkontroll). |

Se [sprintstatus](_bmad-output/implementation-artifacts/sprint-status.yaml) og [epics og stories](_bmad-output/planning-artifacts/epics.md).

## Kom i gang

Appen kjører lokalt mot en SQLite-fil, uten `.env`, kontoer eller nøkler (NFR-1). Vil du overstyre en innstilling, kopierer du [`.env.example`](.env.example) til `.env` og fyller inn verdien. Fila har bare tomme verdier og ingen hemmeligheter, og tomme verdier gir standardverdien (NFR-3).

Produksjonsversjonen ligger på <https://nabolagshelten.vercel.app/>. Der finnes ingen testbrukere fra seed. Lag en egen konto på <https://nabolagshelten.vercel.app/registrer> (FR-1). Bruk bare oppdiktede opplysninger. Kontoen kan slettes under «Profil» → «Slett konto» (FR-4). Se [Publisering i produksjon](#publisering-i-produksjon).

### Forutsetninger

Du trenger Git og uv. Har du ikke Python 3.12, laster `uv sync` det ned automatisk (versjonen står i `.python-version`). Lokal oppstart bruker SQLite og krever ingen separat databaseserver, Node eller Docker.

Alle kommandoene skrives i en terminal:

- **Windows:** Trykk Windows-tasten, skriv `PowerShell` og trykk Enter.
- **Mac:** Trykk Cmd + mellomrom, skriv `Terminal` og trykk Enter.

Skriv eller lim inn én kommando om gangen, og trykk Enter etter hver.

**1. Sjekk om du har Git og uv fra før**

```bash
git --version
uv --version
```

Får du et versjonsnummer, for eksempel `git version 2.55.0` og `uv 0.12.13`, er verktøyet installert, og du kan gå videre til [Start appen](#start-appen). Er uv eldre enn 0.12.13, oppdaterer du med `uv self update`. Har du installert uv med winget, Homebrew eller pip, oppdaterer du med det samme verktøyet. Får du en feilmelding som `The term 'git' is not recognized` (Windows) eller `command not found` (Mac), mangler verktøyet. På Mac kan `git --version` i stedet åpne et vindu som tilbyr å installere «Command Line Tools». Installer det som mangler, som vist under.

**2. Installer det som mangler**

| | Windows (PowerShell) | Mac (Terminal) |
| --- | --- | --- |
| Git | `winget install --id Git.Git -e --source winget` | Velg «Installer» i vinduet som `git --version` åpner, og vent til det er ferdig. |
| uv | `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 \| iex"` | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |

Godta eventuelle spørsmål om tillatelse underveis. Kommandoene er hentet fra installasjonssidene til [Git](https://git-scm.com/downloads) og [uv](https://docs.astral.sh/uv/getting-started/installation/).

**3. Lukk terminalen og åpne den på nytt**

Det er nødvendig for at terminalen skal finne de nye programmene. Kjør deretter `git --version` og `uv --version` igjen. Begge skal nå vise et versjonsnummer. Testet med Git 2.55 og uv 0.12.13.

### Start appen

Har du allerede en lokal kopi av repoet, går du inn i rotmappa, kjører `git pull` og begynner på steg 3.

Kjør kommandoene én og én, i denne rekkefølgen:

| Steg | Kommando | Hva du skal se |
| --- | --- | --- |
| 1. Last ned repoet | `git clone https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen.git` | Linjer som slutter med `done.` |
| 2. Gå inn i mappa | `cd G22-bernardo-kverno-moystad-nguyen` | Mappenavnet vises foran markøren. |
| 3. Installer avhengigheter | `uv sync` | `Installed … packages`. Første gang kan uv også laste ned Python. |
| 4. Lag database og testdata | `uv run python -m app.seed` | `Databasen er klar`, `Testbrukere: 6` og `Eksempeloppdrag: 15`. |
| 5. Start appen | `uv run uvicorn main:app --reload` | `Uvicorn running on http://127.0.0.1:8000` |

La terminalen stå åpen mens appen kjører. Åpne <http://127.0.0.1:8000/> i nettleseren og logg inn med en av [testbrukerne](#testbrukere-bare-for-lokal-testing), eller lag en ny konto under «Registrer deg» (<http://127.0.0.1:8000/registrer>). Stopp appen med Ctrl + C i terminalen.

- **Port 8000 er i bruk:** får du en feilmelding med `error while attempting to bind on address`, kjører et annet program på port 8000. Start da med `uv run uvicorn main:app --reload --port 8001` og åpne <http://127.0.0.1:8001/>.
- **Ny terminal:** vil du kjøre seed eller testene mens appen kjører, åpner du en ny terminal og går inn i mappa med `cd G22-bernardo-kverno-moystad-nguyen` først.

- `uv sync` installerer avhengighetene i `.venv/` med de låste versjonene i `uv.lock`.
- `uv run python -m app.seed` kjører `alembic upgrade head`. Det lager SQLite-fila `nabolagshelten.db` med tabellene og postnumrene, og legger inn de seks testbrukerne og de 15 eksempeloppdragene under. Seed kan kjøres flere ganger: brukere som finnes, røres ikke, og testbrukernes oppdrag og interessene for dem legges inn på nytt, så tidspunktene alltid er regnet fra når du kjørte seed. Oppdrag du har laget for hånd på testkontoene, forsvinner derfor når du kjører seed på nytt. Andre brukere og deres oppdrag røres ikke.
- **Kjør aldri seed mot produksjonsdatabasen.** Seed nekter bare å kjøre når `APP_ENV=production`. Peker `DATABASE_URL` mot en annen database, for eksempel Supabase, migrerer seed den og legger inn testbrukerne der. Har du satt `DATABASE_URL` eller `APP_ENV` i terminalen eller i `.env`, fjerner du dem før du kjører seed lokalt.

### Forslag i «Nytt oppdrag»

«Få forslag» bruker mock-modus lokalt og i testene (FR-23–FR-26). Mock trenger
ingen API-nøkkel og lager forslagene i appen etter faste regler. Skriv minst 10 tegn
i beskrivelsen, og velg «Bruk» eller «Ikke bruk» for hvert forslag før du publiserer.
Funksjonen krever JavaScript.

**I produksjon er OpenRouter på** med den faste gratismodellen
`meta/muse-ember-1.1:free` (`OPENROUTER_API_KEY` og `OPENROUTER_MODEL` i
Vercel). Ved knappen står det da at teksten i beskrivelsen sendes til en ekstern
KI-tjeneste. Bare beskrivelsen sendes, og verken teksten eller svaret lagres i appen.
Forespørselen ber OpenRouter bruke bare leverandører som ikke lagrer eller trener på
teksten (`provider.data_collection: "deny"`). Finnes ingen slik leverandør for modellen,
viser appen en feilmelding, og brukeren fyller inn feltene selv. Heidi kontrollerte 14. desember 2026
at personverninnstillingene i OpenRouter-kontoen ikke tillater trening på teksten eller publisering
av den (NFR-9, #70, #71). Ut over dette behandler OpenRouter og modelleverandøren teksten etter egne vilkår. Feil fra OpenRouter logges med HTTP-status
og en fast årsak, aldri med nøkkelen, teksten eller OpenRouters egen feiltekst. Appen bruker
mock når den kjører utenfor produksjon, når modell-ID-en er en annen, når nøkkelen mangler eller når den har feil format.
Modellen ble byttet 13. desember 2026, fordi gratisvarianten av den forrige modellen (`baidu/ernie-5.5-flash-preview:free`)
ikke lenger hadde leverandører i OpenRouter (PR #67, PRD v1.5.3). [Modellprøven for FR-24 og FR-25](docs/tester/FR-24-openrouter-modellprove.md)
viser hvordan du kan prøve gratismodellen lokalt med fem faste testtekster.

### Testbrukere (bare for lokal testing)

Seed legger inn seks oppdiktede brukere i tre postnumre (NFR-2). E-post og passord er **bare for lokal testing**. De finnes aldri i produksjon, fordi seed nekter å kjøre med `APP_ENV=production`. Passordene lagres bare som hash (NFR-4).

| Navn | E-post | Passord | Postnummer | Brukes til |
|---|---|---|---|---|
| Kari Nordmann | kari@eksempel.no | kari-lokal-1 | 0571 Oslo | Oppdragsgiver (UJ-1): legger ut oppdrag og velger hjelper. |
| Ola Hansen | ola@eksempel.no | ola-lokal-1 | 0571 Oslo | Hjelper i samme postnummer som Kari: melder interesse og konkurrerer med Amir. |
| Amir Haddad | amir@eksempel.no | amir-lokal-1 | 0572 Oslo | Hjelper (UJ-2): melder interesse, blir valgt og bygger profil. |
| Nora Berg | nora@eksempel.no | nora-lokal-1 | 0572 Oslo | Oppdragsgiver i 0572: oppdrag i et annet postnummer enn Kari. |
| Sofie Lie | sofie@eksempel.no | sofie-lokal-1 | 5006 Bergen | Oppdragsgiver i Bergen: viser at oversikten bare viser eget postnummer. |
| Jonas Dahl | jonas@eksempel.no | jonas-lokal-1 | 5006 Bergen | Hjelper i Bergen: tester postnummerfilteret og andre postnumre. |

Kari har 2 uleste meldinger og Ola 1, og Amir har ingen samtaler. Se [Samtaler](#samtaler-bare-for-lokal-testing).

Etter fem feil passord på samme e-post innen 15 minutter er innloggingen sperret i 15 minutter (FR-2).

### Eksempeloppdrag (bare for lokal testing)

Seed legger inn 15 eksempeloppdrag (NFR-2). Bare Kari, Nora og Sofie har lagt ut oppdrag. Alle seks kategorier finnes blant de åpne oppdragene. Ett er utgått (tidspunktet er passert, FR-8), ett er avbrutt, to har valgt hjelper (Jonas), og for det ene er tidspunktet passert, og to er utført. Både Nora og Jonas har ett fullført oppdrag (FR-9). Tidspunktene er regnet fra dagen du kjørte seed («+1» betyr i morgen), alltid på hel time mellom kl. 09 og 18 i norsk tid.

Alle 15 oppdragene har et bilde (FR-27): «Måke snø i innkjørselen», «Raking av løv i hagen», «Hjelp med nytt nettbrett», «Bære ved opp til tredje etasje», «Lufte hunden mens jeg er bortreist», «Mate katten i helgen», «Flytte sofa ned i kjelleren», «Henge opp gardiner», «Måke trappa før helgen», «Klippe hekken», «Sette opp skriver», «Handle og bære opp varer», «Bytte lyspære i taket», «Sette sammen bokhylle» og «Bære ut gammelt kjøleskap». Bildene er KI-genererte illustrasjoner som Jenny laget med Gemini etter sin egen stilmal, og de erstatter de enkle tegningene seed lagde med Pillow i story 2.7. De viser ingen mennesker, ansikter, kroppsdeler, tekst, husnummer eller bilskilt (NFR-9). De ligger i `data/eksempelbilder/`, skalert ned til høyst 1024 × 576 px (cirka 1,3 MB til sammen), og seed sender dem gjennom den samme bildebehandlingen som en opplasting. Bildene vises i detaljene og øverst på kortet i oversikten, men ikke under «Mine oppdrag». `bilde.js` skalerer et valgt bilde ned i nettleseren (høyst 1 600 px, JPEG) før det sendes. Uten JavaScript sendes fila som den er, og i produksjon avviser Vercel bilder over cirka 4,5 MB (kjent begrensning, FR-27).

| Tittel | Lagt ut av | Kategori | Postnummer | Når | Godtgjørelse | Status |
|---|---|---|---|---|---|---|
| Måke snø i innkjørselen | Kari | Snømåking | 0571 Oslo | +1 dag kl. 09 | 200 kr | Åpen |
| Raking av løv i hagen | Kari | Hage | 0571 Oslo | +4 dager kl. 11 | 300 kr | Åpen |
| Hjelp med nytt nettbrett | Kari | Teknologihjelp | 0571 Oslo | +6 dager kl. 14 | Uten betaling | Åpen |
| Bære ved opp til tredje etasje | Kari | Bærehjelp/flytting | 0571 Oslo | −2 dager kl. 10 | 400 kr | Åpen, utgått |
| Lufte hunden mens jeg er bortreist | Kari | Dyrepass | 0571 Oslo | +10 dager kl. 16 | 500 kr | Avbrutt |
| Mate katten i helgen | Nora | Dyrepass | 0571 Oslo | +3 dager kl. 12 | 250 kr | Åpen |
| Flytte sofa ned i kjelleren | Nora | Bærehjelp/flytting | 0572 Oslo | +5 dager kl. 17 | 600 kr | Åpen |
| Henge opp gardiner | Nora | Annet | 0572 Oslo | +8 dager kl. 13 | 350 kr | Åpen |
| Måke trappa før helgen | Nora | Snømåking | 0572 Oslo | +2 dager kl. 15 | 150 kr | Åpen |
| Klippe hekken | Sofie | Hage | 5006 Bergen | +7 dager kl. 10 | 450 kr | Åpen |
| Sette opp skriver | Sofie | Teknologihjelp | 5006 Bergen | −4 dager kl. 18 | 200 kr | Utført, med Jonas som hjelper, venter på tilbakemelding |
| Handle og bære opp varer | Sofie | Annet | 5006 Bergen | +1 dag kl. 16 | Uten betaling | Åpen |
| Bytte lyspære i taket | Kari | Annet | 0571 Oslo | −5 dager kl. 12 | 150 kr | Utført, med Nora som hjelper og tilbakemelding fra begge |
| Sette sammen bokhylle | Nora | Annet | 0572 Oslo | +2 dager kl. 14 | 300 kr | Hjelper valgt, med Jonas som hjelper |
| Bære ut gammelt kjøleskap | Sofie | Bærehjelp/flytting | 5006 Bergen | −1 dag kl. 15 | 300 kr | Hjelper valgt, med Jonas som hjelper, tidspunktet er passert |

Oversikten viser åpne oppdrag som ikke er passert, i ditt postnummer og uten dine egne, sortert etter tidspunkt (FR-10). Logg inn som Ola for å se fire oppdrag i 0571 Oslo, alle med bilde. Tidspunktene er regnet fra da eksempeldataene ble lagt inn, så antallet kan endre seg etter noen dager. Kjør `uv run python -m app.seed` på nytt hvis det ikke stemmer. Du kan filtrere på kategori og skrive et annet postnummer, for eksempel 5006 (FR-11). Dine egne oppdrag finner du under «Mine oppdrag», og du kan legge ut nye med «+ Legg ut oppdrag» på oversikten (FR-5). Logg inn som Kari for å se seks oppdrag under «Mine oppdrag», delt i gruppene «Trenger handling», «Pågår» og «Ferdige» (se [«Trenger handling» og tallet i menyen](#trenger-handling-og-tallet-i-menyen-bare-for-lokal-testing)). På «Bære ved opp til tredje etasje» kan Kari prøve «Endre tidspunkt» (skjemaet åpnes med fokus i «Dato») og «Avbryt oppdrag» (en bekreftelsesdialog, eller en egen bekreftelsesside uten JavaScript). Får oppdraget et tidspunkt fram i tid, forsvinner «Tidspunktet er passert» og snarveiene, og Ola ser det i oversikten (FR-6, FR-7, FR-8). Fordi Ola er interessert, får oppdraget i stedet merket «Velg hjelper», så tallet i menyen er fortsatt 3. Åpne oppdrag kan også endres med «Rediger» i detaljene. På «Måke snø i innkjørselen» kan Kari prøve «Bytt bilde» og «Fjern bildet», og et nytt oppdrag kan få et bilde med «Bilde (valgfritt)» (JPEG, PNG eller WebP, høyst 4 MB). Kjør seed på nytt for å få eksempeloppdragene tilbake slik de var.

### Interesser (bare for lokal testing)

Seed legger også inn åtte interesser (FR-12, FR-14, FR-18). Ola har tre: «Raking av løv i hagen» (åpen, med en melding), «Bære ved opp til tredje etasje» (tidspunktet er passert) og «Lufte hunden mens jeg er bortreist» (avbrutt). Nora (med en melding) og Jonas har meldt interesse for «Måke snø i innkjørselen», og Jonas også for «Raking av løv i hagen». «Raking av løv i hagen» fikk en vesentlig endring 12 timer før seed ble kjørt, etter Olas interesse og før Jonas sin (FR-6). Jonas (med en melding) og Sofie har meldt interesse for Noras «Sette sammen bokhylle», og seed velger Jonas som hjelper, slik appen gjør (FR-15).

Logg inn som Kari og åpne «Måke snø i innkjørselen» fra «Mine oppdrag»: under «Rediger» og «Avbryt oppdrag» står «2 har meldt interesse» med Nora først og så Jonas, hver med erfaring, meldingen og «Se profil» (FR-14). På «Raking av løv i hagen» har Ola merkelappen «Meldt før endring», og «Hjelp med nytt nettbrett» viser «Ingen har meldt interesse ennå. Oppdraget vises for alle som ser på 0571 Oslo.». Radene under «Oppdrag jeg har lagt ut» viser «2 har meldt interesse», «1 har meldt interesse» eller «Ingen har meldt interesse ennå» på åpne oppdrag (FR-18). Endrer Kari tidspunktet, godtgjørelsen eller postnummeret på «Måke snø i innkjørselen», får både Nora og Jonas «Meldt før endring».

Logg inn som Ola og velg fanen «Oppdrag jeg hjelper med» under «Mine oppdrag» for å se situasjonene «Venter på svar», «Tidspunktet er passert» og «Avbrutt». Raden for «Raking av løv i hagen» har merket «Oppdraget er endret etter at du meldte interesse», og det samme merket står i detaljene (FR-6, FR-18). På «Raking av løv i hagen» kan Ola prøve «Trekk interessen» og melde interesse på nytt (FR-13). Da forsvinner merket, fordi den nye interessen er meldt etter endringen. Amir har ingen interesser. Logg inn som Amir, åpne «Flytte sofa ned i kjelleren» fra oversikten, skriv en melding i «Melding til Nora Berg (valgfritt)» og trykk «Meld interesse» (UJ-2). Etterpå står oppdraget under «Oppdrag jeg hjelper med» med «Venter på svar». Kjør seed på nytt for å få interessene tilbake slik de var. Oppdrag og interesser du har laget for hånd på testkontoene, forsvinner da.

Velge hjelper og telefonnummer (FR-15, FR-16, FR-18): logg inn som Kari og åpne «Måke snø i innkjørselen». Hver interessert har knappen «Velg Nora Berg» eller «Velg Jonas Dahl». Den åpner dialogen «Velge Jonas Dahl?» med «Dere får se hverandres telefonnummer.» og «Gjelder «Måke snø i innkjørselen».» (uten JavaScript en egen bekreftelsesside). «Ja, velg Jonas Dahl» gir kvitteringen «Du har valgt Jonas Dahl. Avtal detaljene direkte.», status «Hjelper valgt» og telefonboksen med Jonas sitt nummer (410 00 006). Oppdraget forsvinner fra oversikten, og raden under «Mine oppdrag» viser «Hjelper: Jonas Dahl». På «Bære ved opp til tredje etasje» er tidspunktet passert, så der står «Velg et nytt tidspunkt for å kunne velge hjelper.» i stedet for knappene. Logg inn som Nora for å se «Hjelper: Jonas Dahl» på «Sette sammen bokhylle» og Jonas sitt nummer i detaljene. Under «Oppdrag jeg hjelper med» ser Nora «Bytte lyspære i taket» som «Utført», og telefonboksen der viser Karis nummer. Jonas ser «Sette sammen bokhylle» med «Du er valgt» og Noras nummer (410 00 004) i detaljene. Sofie ser det samme oppdraget som «Ikke valgt», uten lenke og uten telefonnummer. Telefonnummeret vises bare for oppdragsgiveren og valgt hjelper, og bare ved «Hjelper valgt» og «Utført».

Fjerne hjelper og trekke seg (FR-12, FR-17, FR-18): seed kjører to forløp gjennom appens egne regler. Sofie meldte interesse for Noras «Henge opp gardiner», ble valgt og så fjernet av Nora. Jonas meldte interesse for Noras «Måke trappa før helgen», ble valgt og trakk seg. Begge oppdragene er åpne igjen, uten interesserte. Logg inn som Sofie og velg «Oppdrag jeg hjelper med»: «Henge opp gardiner» står med «Du er ikke lenger valgt», og detaljene viser «Du er ikke lenger valgt til dette oppdraget» i stedet for «Meld interesse». Logg inn som Jonas: «Måke trappa før helgen» står med «Du trakk deg», og i detaljene kan han melde interesse på nytt. Da står raden med «Venter på svar». Logg inn som Nora og åpne «Sette sammen bokhylle»: ved siden av «Avbryt oppdrag» står «Fjern hjelper». Den åpner dialogen «Fjerne Jonas Dahl som hjelper på «Sette sammen bokhylle»?» med «Oppdraget blir åpent igjen, og telefonnumrene skjules.» (uten JavaScript en egen bekreftelsesside). «Ja, fjern Jonas Dahl» gir kvitteringen «Jonas Dahl er fjernet. Oppdraget er åpent igjen.», telefonboksen forsvinner, og lista viser Sofie med «Velg Sofie Lie». Logger du i stedet inn som Jonas, står «Trekk meg fra oppdraget» under telefonboksen. Den åpner dialogen «Trekke deg fra «Sette sammen bokhylle»?», og «Ja, trekk meg» gir «Du har trukket deg fra oppdraget.». Kjør seed på nytt for å få forløpene tilbake.

### «Trenger handling» og tallet i menyen (bare for lokal testing)

Begge fanene under «Mine oppdrag» deler radene i gruppene «Trenger handling», «Pågår» og «Ferdige», i den rekkefølgen og uten tomme grupper (FR-18). Et oppdrag står under «Trenger handling» når det har minst ett handlingsmerke. «Hjelperen trakk seg», «Velg hjelper» og «Tidspunktet er passert» gjelder egne oppdrag. «Oppdraget er endret etter at du meldte interesse» gjelder oppdrag der du har meldt interesse. «Er jobben gjort?» og «Gi tilbakemelding» kan vises for begge parter. «Trenger handling» og «Pågår» er sortert med tidligste tidspunkt først, «Ferdige» med nyeste først. Tallet ved «Mine oppdrag» i menyen er antall oppdrag med minst ett merke i begge fanene, og det regnes hver gang en side lastes (NFR-11). Uten merker står det ikke noe tall.

Rett etter at eksempeldataene er lastet:

- **Kari** har tallet 3. Under «Trenger handling» står «Bære ved opp til tredje etasje» («Tidspunktet er passert»), «Måke snø i innkjørselen» og «Raking av løv i hagen» (begge «Velg hjelper»). Under «Pågår» står «Hjelp med nytt nettbrett», og under «Ferdige» «Lufte hunden mens jeg er bortreist» og «Bytte lyspære i taket». I detaljene står «Velg hjelper» rett under «N har meldt interesse».
- **Ola** har tallet 1, og «Mine oppdrag» åpner fanen «Oppdrag jeg hjelper med», fordi det bare er der han har noe under «Trenger handling»: «Raking av løv i hagen» med «Oppdraget er endret …». De to andre står under «Ferdige».
- **Nora** har tallet 1: «Måke trappa før helgen» står med «Hjelperen trakk seg», fordi Jonas trakk seg (se [Fjerne hjelper og trekke seg](#interesser-bare-for-lokal-testing)). Melder noen interesse og Nora velger en ny hjelper, flyttes oppdraget til «Pågår».
- **Sofie** og **Jonas** har tallet 2. «Bære ut gammelt kjøleskap» har merket «Er jobben gjort?», og «Sette opp skriver» har merket «Gi tilbakemelding». Begge merkene står i «Oppdrag jeg hjelper med» for Jonas, så «Mine oppdrag» åpner den fanen for ham.

Uten `?fane=` åpner «Mine oppdrag» fanen som har noe under «Trenger handling», og «Oppdrag jeg har lagt ut» hvis begge eller ingen har det. Senere kan flere oppdrag være passert, så tallene endrer seg etter noen dager. Kjør seed på nytt for å få dem tilbake.

### Markere som utført (bare for lokal testing)

Et oppdrag med «Hjelper valgt» avsluttes med «Marker som utført» (FR-19). Oppdragsgiveren kan markere når tidspunktet er passert, og valgt hjelper fra kl. 00:00 norsk tid på datoen for oppdraget. Begge ser da merket «Er jobben gjort?» når tidspunktet er passert (FR-18).

- Logg inn som **Jonas** og åpne «Bære ut gammelt kjøleskap» fra «Mine oppdrag». Under telefonboksen med Sofies nummer står merket «Er jobben gjort?» og knappen «Marker som utført». Den åpner dialogen «Marker som utført?» med «Det kan ikke angres.» og «Gjelder «Bære ut gammelt kjøleskap».» (uten JavaScript en egen bekreftelsesside). «Ja, marker som utført» gir kvitteringen «Oppdraget er markert som utført.» og status «Utført». Under telefonboksen kommer skjemaet for tilbakemelding. Begge parter får merket «Gi tilbakemelding» på raden under «Trenger handling».
- Logger du i stedet inn som **Sofie**, står «Er jobben gjort?» over handlingene og «Marker som utført» først, foran «Fjern hjelper» og «Avbryt oppdrag».
- På «Sette sammen bokhylle» (om 2 dager) ser Jonas ingen knapp, men «Du kan markere oppdraget som utført fra …» med ukedag og dato. Nora ser verken knappen eller merket før tidspunktet er passert.

**Gi tilbakemelding (FR-18, FR-20).** Logg inn som Jonas og åpne «Sette opp skriver». Velg stjerner, legg eventuelt til en kommentar og trykk «Send». Kvitteringen vises, og skjemaet erstattes av «Din tilbakemelding til Sofie Lie». Oppdraget flyttes til «Ferdige» for Jonas. Sofie har fortsatt skjemaet og merket til hun sender sin egen tilbakemelding. Kari og Nora kan åpne «Bytte lyspære i taket» for å se tilbakemeldingen de selv har gitt.

**Vise dokumentert erfaring (FR-21, FR-9, FR-14).** Logg inn som Kari og åpne «Profil» for å se vurderingen hun fikk av Nora etter «Bytte lyspære i taket». Følg Noras navn til profilen hennes for å se Karis kommentar, «5,0 av 5, 1 vurdering» og ett fullført oppdrag i kategorien «Annet». På «Måke snø i innkjørselen» viser interessentlisten det samme snittet for Nora. Ola og Amir har verken mottatte vurderinger eller fullførte oppdrag. Jonas har fullført «Sette opp skriver» som hjelper og har ingen vurderinger fra start. Send en tilbakemelding til Sofie på dette oppdraget og åpne profilen hennes for å se kommentaren og snittet.

**Redigere egen profil (FR-22).** Logg inn som Jonas, åpne «Profil» og trykk «Rediger profil». Navn, e-post og fødselsdato står som tekst og kan ikke endres. Skriv litt under «Om meg», bytt postnummer fra 5006 til 0571 og trykk «Lagre endringer». Profilen viser «Profilen er oppdatert.», teksten og «0571 Oslo», og oversikten og «Nytt oppdrag» bruker det nye postnummeret med en gang, så oversikten viser oppdragene i Oslo. Bytt også telefonnummeret, logg inn som Sofie og åpne «Bære ut gammelt kjøleskap»: telefonboksen viser Jonas sitt nye nummer straks. «Rediger profil» er den eneste siden som viser egen e-post, telefon og fødselsdato. Seed endrer ikke brukere som finnes fra før, så profilendringene blir stående. Sett Jonas tilbake for hånd til postnummer 5006 og telefon 41000006 (og tøm «Om meg») før du går gjennom de andre flytene.

**Slette egen konto (FR-4).** Gjør først Amir til valgt hjelper: logg inn som Amir, velg postnummer 0571 i oversikten, åpne «Hjelp med nytt nettbrett» og meld interesse. Logg inn som Kari, åpne oppdraget og velg Amir. Logg så inn som Amir igjen, åpne «Profil» og trykk lenken «Slett konto» nederst. Siden forklarer hva som slettes og hva som blir stående. Et feil passord gir «Passordet er feil. Kontoen er ikke slettet.» og telles som et mislykket innloggingsforsøk (fem på 15 minutter sperrer, som ved innlogging). Med riktig passord (`amir-lokal-1`) og «Slett kontoen min» kommer du til innloggingssiden med «Kontoen din er slettet.», og Amir kan ikke logge inn igjen. Logg inn som Kari: «Hjelp med nytt nettbrett» er «Åpen» igjen og har merket «Hjelperen trakk seg» i «Mine oppdrag», og Amirs interesse er borte. En direkte lenke til profilen til Amir (`/profil/<id>`, id-en finner du før slettingen i adressen til profilen hans) gir «Denne brukeren har slettet kontoen sin.». Resten av tabellen i FR-4 (egne oppdrag som slettes eller avbrytes, utførte oppdrag og tilbakemeldinger med «Slettet bruker») vises bare hvis Amir har slike data, og den er testet i `tests/profil/test_slette_konto.py`. E-posten kan registreres på nytt som en ny konto. Kjør seed på nytt for å få Amir tilbake: seed lager en ny Amir med ny id, og gravsteinen blir stående.

Kjør seed på nytt for å få «Bære ut gammelt kjøleskap» tilbake med «Hjelper valgt».

### Samtaler (bare for lokal testing)

Oppdragsgiveren og hver som har meldt interesse, kan skrive til hverandre i en samtale om oppdraget (FR-28). Samtalen starter ved første «Meld interesse», og meldingen derfra blir første melding. Alle samtalene står under «Meldinger» i menyen, med oppdragets tittel, miniatyren av bildet når du kan se oppdraget, motparten og starten av siste melding (FR-29). Nye meldinger kommer bare når siden lastes på nytt («Se etter nye meldinger»). I detaljene står «Skriv til …» ved hver interessert og ved telefonboksen, eller «Se samtalen med …» når det ikke lenger kan skrives.

Appen har ingen varsler, så tallet ved «Meldinger» i menyen viser hvor mange meldinger fra andre du ikke har sett ennå, i alle samtalene dine (FR-29). Skjermlesere leser det som «Meldinger, 2 uleste», og tallet vises ikke når det er 0. En melding er ulest til du åpner samtalen, og egne meldinger er aldri uleste. Under «Meldinger» står linja «Du har 2 uleste meldinger.», samtalene med uleste står først med «2 nye meldinger», og i samtalen har de nye meldingene «Ny» til du laster siden på nytt. Merkene og tallet ved «Mine oppdrag» påvirkes ikke.

Seed har en samtale for hver interesse, og for valgt hjelper på «Sette opp skriver», «Bytte lyspære i taket» og «Bære ut gammelt kjøleskap»:

- **Kari** har sju samtaler. På «Måke snø i innkjørselen» (med bilde) har Nora og Kari skrevet sammen før Kari har valgt hjelper, og Jonas har ingen meldinger ennå. På «Raking av løv i hagen» har Kari svart Ola. «Lufte hunden mens jeg er bortreist» er avbrutt, så Olas melding kan leses, men ingen kan skrive («Oppdraget er avbrutt.»).
- **Nora** og **Jonas** har skrevet sammen på «Sette sammen bokhylle», der Jonas er valgt hjelper. Meldingen fra Jonas står over to linjer.
- **Sofie** kan lese, men ikke skrive i samtalene om «Sette sammen bokhylle» («Nora Berg valgte en annen hjelper.») og «Henge opp gardiner» («Du er ikke lenger hjelper på dette oppdraget.»).
- **Ola** har tre samtaler med Kari, og **Jonas** har i tillegg samtaler med Kari og Sofie.
- **Amir har ingen samtaler**, så «Meldinger» viser «Du har ingen samtaler ennå. …» med lenken «Se ledige oppdrag». Melder Amir interesse for et oppdrag, får han en samtale med oppdragsgiveren.
- **Uleste:** Kari har 2 uleste meldinger fra Nora på «Måke snø i innkjørselen», og Ola har 1 ulest melding («Takk, Ola!» fra Kari på «Raking av løv i hagen»). Alle andre meldinger i seed er lest.

Logg inn som Kari: «Meldinger» i menyen har tallet 2. Åpne «Meldinger»: samtalen med Nora står først med «2 nye meldinger». Åpne den: de to siste meldingene fra Nora har «Ny», og tallet i menyen er borte. Skriv en melding og trykk «Send»: meldingen står nederst med «Du» og får fokus, og Nora får 1 ulest. En tom melding gir «Skriv en melding.» ved feltet. Kjør seed på nytt for å få samtalene tilbake slik de var.

### Nytt passord eller sletting av konto for en bruker

Appen har ikke «glemt passord» i v1 (PRD §6.2). Gruppen setter et nytt passord for hånd:

```bash
uv run python -m app.admin nytt-passord kari@eksempel.no
```

Kommandoen viser hvilken database den er koblet til (uten passord), spør etter det nye passordet to ganger (8–64 tegn, vises ikke på skjermen) og krever at du skriver `ja`. Brukerens gamle innlogginger og mislykkede forsøk slettes. Den virker mot den `DATABASE_URL` som er satt, også mot produksjon, så sjekk databasenavnet før du skriver `ja`.

En bruker som har glemt passordet, kan ikke slette kontoen selv. Da sletter gruppen den for hånd (FR-4, AR-9):

```bash
uv run python -m app.admin slett-konto kari@eksempel.no
```

Kommandoen gjør det samme som «Slett konto» i appen, uten passord: personopplysningene, innloggingene og de mislykkede forsøkene slettes, og oppdragene og tilbakemeldingene behandles etter tabellen i FR-4. Den viser databasen (uten passord) og krever `ja`, og den skriver aldri ut e-post eller navn. Ukjent eller allerede slettet bruker gir «Fant ingen aktiv bruker …», og ingenting endres. Slett bare når forespørselen kommer fra e-postadressen som er registrert på kontoen.


### Kjør testene

```bash
uv run pytest
```

Kjøringen tar et par minutter. 14. desember 2026 ga den 2 121 bestått og 1 hoppet over: testen for låsing av rader, som bare kjører mot PostgreSQL. Testene bruker en midlertidig SQLite-fil som slettes etterpå. Med miljøvariabelen `TEST_DATABASE_URL` kjører de mot Postgres i stedet, slik CI gjør.

Vanlig `uv run pytest` hopper over de 396 nettlesertestene i T1 (se under). De er valgt bort, ikke feilet, så kommandoen virker uten nettleser.

#### Linter (ruff)

```bash
uv run ruff check .
```

Ruff finner ubrukte og doble importer, udefinerte navn, syntaksfeil og to tester med samme navn (da kjøres bare den siste). Regelsettet står under `[tool.ruff]` i [`pyproject.toml`](pyproject.toml). Det er bevisst lite, så det ikke krever omformatering av eksisterende kode. CI kjører samme kommando.

#### T1: universell utforming i nettleser

T1 åpner sidene i en ekte nettleser (Chromium) med Playwright og sjekker dem med axe (SM-5, NFR-6, NFR-7). Alt installeres med uv, uten npm. Den første kommandoen laster ned nettleseren og trengs bare én gang:

```bash
uv run playwright install chromium
uv run pytest -m e2e
```

- Hver side og tilstand sjekkes med axe ved 360 og 1280 px. Brudd med alvorlighet «serious» eller «critical» stopper testen, og feilmeldingen viser regel, alvorlighet og selektor.
- Hver side sjekkes for vannrett rulling ved 320 px.
- I tillegg testes JavaScript-oppførselen: «Vis passord», sendeknappen (`aria-disabled`), poststed ved postnummerfeltet, «Nytt oppdrag» i to steg og fokus i oversikten etter kategori, «Vis» og «Velg et annet postnummer». Kortene i oversikten sjekkes i 1, 2 og 3 kolonner ved 360, 768 og 1280 px.
- Testene starter en egen server på en ledig port med en egen SQLite-fil i temp-mappen, og setter tilstanden (testbrukere og klokke) gjennom `POST /_test/tilstand`. Den ruta finnes bare når `APP_ENV=test`.
- Lista over sider står i `SIDER` i [`tests/e2e/test_t1.py`](tests/e2e/test_t1.py). Hver story som lager en ny side eller tilstand, legger den inn der (Definition of Done).
- På Linux trenger nettleseren systembiblioteker: `uv run playwright install --with-deps chromium`.

#### T2–T5 – Universell utforming

- [T2 – Tastatur](docs/tester/T2-tastatur.md)
- [T3 – Skjermleser](docs/tester/T3-skjermleser.md)
- [T4 – Bredder, zoom og stor tekst](docs/tester/T4-bredder-og-zoom.md)
- [T5 – Kontrast og farge](docs/tester/T5-kontrast-og-farge.md)

T2–T5 er bestått (3. desember 2026). Hovedrundene ble kjørt med tastatur, NVDA i Chrome på Windows, 200 % nettleserzoom og skjermskalering, liggende Android-telefon med skjermtastatur og Windows' kontrasttema, og de ble supplert med målinger i Chromium. I hovedrundene ble NVDAs eksakte ordlyd ikke skrevet ned, og versjonene av nettleser, NVDA og telefon ble ikke notert. Etter nytt utseende og eksempelbilder ble T2, T4 og T5 kjørt på nytt 8. desember 2026. T4 fant vannrett rulling i kategorifilteret ved 320 px og 200 % tekst, som er rettet og testet på nytt. T3 ble kjørt på nytt med NVDA 2026.3.2 i Edge 9. desember 2026, og en tilleggsrunde for UJ-1 ble kjørt 13. desember 2026 med NVDA 2026.3.2 i Edge 159. I begge rundene ble opplesningen logget ordrett, og ingen av dem fant feil i appen. Ingen alvorlige funn står åpne. Forstørring av bare tekst i operativsystemet er ikke prøvd, se [Kjente begrensninger](#kjente-begrensninger). Se protokollene.

#### T6 – Brukertest

- [T6 – Brukertest med personer utenfor gruppen](docs/tester/T6-brukertest.md)

Tre personer utenfor gruppen testet appen på mobil 2. og 3. desember 2026: én på 57 år som er lite vant med apper (iPhone, Safari) og to i 30-årene (Android, Chrome). Alle registrerte en fiktiv bruker, la ut et oppdrag og tok et oppdrag uten hjelp, og ingen stusset over ord eller steg. Tiden ble målt for hele runden, ikke for utleggingen alene (SM-4): 2 minutter for de to i 30-årene og 2,5 minutter for den på 57. SM-4 er dermed påvist for to av tre. For testpersonen som er lite vant med apper, er målet sannsynlig, men ikke påvist.

### Arbeidsflyt og CI

- All kode går via pull request mot `main`, og en PR merges bare når CI er grønn. Logger (`.logs/`) og `sprint-status.yaml` kan pushes direkte til `main`.
- Regelen er skrevet her fordi ingen i gruppen har admin-rettighet på repoet, så GitHubs beskyttelse av `main` kan ikke slås på (avvik ført i PRD §9.2).
- CI ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) kjører på hver PR og ved push til `main`: ruff (linter), pytest mot SQLite og mot Postgres 17, sjekk av at Alembic har nøyaktig ett hode, T1 med Playwright og axe (SM-5), og gitleaks over hele historikken (NFR-3).
- Etter merge til `main` publiseres appen automatisk, se under.

### Publisering i produksjon

Appen kjører på Vercel (region `dub1`, Irland) med database hos Supabase (`eu-west-1`): <https://nabolagshelten.vercel.app/> (AR-1, AR-7).

- **Når:** hver push til `main` som endrer kode, kjører [`.github/workflows/deploy.yml`](.github/workflows/deploy.yml). Endringer som bare gjelder `.logs/`, `_bmad-output/`, `docs/` eller `.md`-filer, publiseres ikke. Workflowen kan også startes for hånd (Actions → Deploy → Run workflow), men publiseringen kjører bare fra `main`. Startes den fra en annen branch, kjører bare CI.
- **Hva:** først kjører hele CI ([`ci.yml`](.github/workflows/ci.yml)) på samme commit (`needs: ci`), så bare testet kode publiseres. Deretter kjører `alembic upgrade head` mot Supabase gjennom session pooler (port 5432). Feiler migreringen, publiseres ingenting. Så kjører `vercel deploy --prod` med Vercel CLI (`vercel@66.6.0`), og til slutt en røyktest mot produksjonsadressen. Vercels GitHub-app og preview-miljøer brukes ikke (`vercel.json`). En publisering avbrytes aldri midt i; neste venter i kø.
- **Røyktest:** `uv run python scripts/roykttest.py [url]` sjekker at innloggingssiden og registreringssiden svarer med sikkerhetsheaderne, at et innloggingsforsøk med e-posten `roykttest@nabolagshelten` avvises med «Feil e-post eller passord.» (det viser at CSRF-sjekken virker bak Vercels proxy og at databasen svarer), at testruta `/_test/tilstand` gir 404, og at CSS-fila lastes. E-posten kan ikke registreres (domenet mangler punktum), så ingen kan lage kontoen og gjøre publiseringen rød. At det ikke finnes testbrukere fra seed i produksjon, sikres av at seed nekter å kjøre der. Hvem som helst kan likevel registrere en adresse som `kari@eksempel.no` som en vanlig konto (den er da ikke en seed-konto), og derfor ser røyktesten ikke lenger etter den. Røyktesten registrerer aldri kontoer. Den kan også kjøres mot en lokal server, også med seed; da er eneste avvik at CSRF-cookien mangler `Secure`, fordi den bare settes i produksjon. `tests/test_roykttest.py` kjører den i CI mot en app med `APP_ENV=production` (ingen avvik), mot en lokal app og mot testappen.
- **Feiler røyktesten etter publisering:** eieren ruller tilbake i Vercel (Deployments → forrige versjon → Instant Rollback) og retter feilen i en ny PR.
- **Keepalive:** [`.github/workflows/keepalive.yml`](.github/workflows/keepalive.yml) besøker forsiden hver tredje dag med en falsk sesjonscookie. Appen slår opp sesjonen i databasen og svarer 303, så Supabase-prosjektet ikke settes på pause. Feiler jobben, sender GitHub e-post.
- **Ingen seed i produksjon:** seed nekter å kjøre med `APP_ENV=production` og skal aldri kjøres lokalt med `DATABASE_URL` mot Supabase. Etter første publisering legger migreringene bare til, de sletter ingenting.
- **Testkonto i produksjon:** gruppen registrerer én testkonto for hånd på `/registrer` for å sjekke registrering, innlogging og utlogging etter publisering. Den har bare oppdiktede opplysninger, verdiene står aldri i repoet, i logger eller i chat, og kontoen slettes med `uv run python -m app.admin slett-konto <e-post>` (mot produksjonsdatabasen) eller med «Slett konto» i appen når den ikke trengs lenger (AR-10).

Hemmelighetene ligger bare hos Vercel og GitHub, aldri i repoet, i logger eller i chat (NFR-3). Her står bare navnene:

| Hvor | Navn | Innhold |
|---|---|---|
| Vercel env (Production) | `APP_ENV` | `production` (appen nekter å starte på Vercel med `local` eller `test`) |
| Vercel env (Production) | `DATABASE_URL` | Supabase transaction pooler (port 6543), brukt av appen |
| Vercel env (Production) | `SECRET_KEY` | tilfeldig nøkkel på minst 32 tegn |
| Vercel env (Production) | `OPENROUTER_API_KEY` | valgfri API-nøkkel. La feltet stå tomt for mock |
| Vercel env (Production) | `OPENROUTER_MODEL` | valgfri modell. Bruk `meta/muse-ember-1.1:free` sammen med nøkkelen |
| GitHub Secrets | `MIGRATION_DATABASE_URL` | Supabase session pooler (port 5432), brukt av migreringen |
| GitHub Secrets | `VERCEL_TOKEN` | token for Vercel CLI |
| GitHub Secrets | `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID` | id-ene fra `.vercel/project.json` etter `vercel link` |

Verdiene legges inn i Vercels nettside og med `gh secret set <NAVN>` (verdien limes inn skjult). `gh secret list` viser navnene uten verdier.

### Kjente begrensninger

Dette er de viktigste kjente punktene som ikke er rettet før innlevering. Alle åpne punkter, med begrunnelse og mulig retting, står i [utsatt arbeid](_bmad-output/implementation-artifacts/deferred-work.md).

- **Store bilder uten JavaScript:** `bilde.js` skalerer bildet ned i nettleseren. Uten JavaScript sendes fila som den er. I produksjon stopper Vercel forespørsler over cirka 4,5 MB før appen ser dem, og da vises Vercels feilside i stedet for appens feilmelding (FR-27).
- **Tekststørrelse i operativsystemet:** forstørring av bare tekst (største skriftstørrelse på Android eller «Tekststørrelse» i Windows) er ikke prøvd manuelt. T4 brukte nettleserzoom, skjermskalering og 200 % tekststørrelse i nettleseren.
- **Publisering fra en annen branch:** den som kan pushe til repoet, kan endre `deploy.yml` på sin egen branch og starte den med `workflow_dispatch`. Jobben får da `MIGRATION_DATABASE_URL` og `VERCEL_TOKEN`. Ekte vern er et GitHub Environment som bare tillater `main`, men det krever admin-rettighet på repoet, som ingen i gruppen har (AR-7). Bare gruppemedlemmene kan pushe.

### Data og lisens

Postnummerdata fra Posten Bring, lisensiert under NLOD 2.0.

`data/postnumre.tsv` er Brings postnummerregister (<https://www.bring.no/postnummerregister-ansi.txt>) konvertert til UTF-8 med alle rader og kolonner uendret. Appen godtar bare postnumre for gateadresser (Brings kategori G og B). `app/core/static/postnumre.json` lages fra TSV-fila med `uv run python -m app.core.postnummer`.

## Dokumentasjon

| Dokument | Innhold |
|---|---|
| [Product brief](_bmad-output/planning-artifacts/product-brief-nabolagshelten.md) | Problem, målgruppe, regler (R1–R13) og suksesskriterier (SK1–SK10). Brukes som «proposal» i sensorveiledningen. |
| [Tilbakemelding fra faglærer](docs/tilbakemelding-product-brief.md) | Faglærers vurdering av product brief |
| [PRD](_bmad-output/planning-artifacts/prds/prd-G22-bernardo-kverno-moystad-nguyen-2026-11-05/prd.md) | Krav med faste ID-er (FR-1–FR-29, NFR-1–NFR-12), sporing fra briefen (§9.1) og avvik fra briefen (§9.2) |
| [Reviewer av PRD-en](_bmad-output/planning-artifacts/prds/prd-G22-bernardo-kverno-moystad-nguyen-2026-11-05/) | Review-rapporter, hva som ble gjort med hvert funn, og beslutningsloggen (`.memlog.md`) |
| [Skisser av skjermbilder](_bmad-output/planning-artifacts/skisser-skjermbilder.md) | Første utkast til de viktigste skjermbildene; videreført i UX-designet under |
| [DESIGN.md](_bmad-output/planning-artifacts/ux-designs/ux-G22-bernardo-kverno-moystad-nguyen-2026-11-07/DESIGN.md) | Hvordan appen ser ut: farger med kontrastverdier, typografi, layout og komponenter |
| [EXPERIENCE.md](_bmad-output/planning-artifacts/ux-designs/ux-G22-bernardo-kverno-moystad-nguyen-2026-11-07/EXPERIENCE.md) | Hvordan appen oppfører seg: navigasjon, tekster, feilmeldinger, tomtilstander, fokus og universell utforming (NFR-7) med testplan |
| [Mockups](_bmad-output/planning-artifacts/ux-designs/ux-G22-bernardo-kverno-moystad-nguyen-2026-11-07/mockups/) | Klikkbare HTML-mockups av nøkkelskjermbildene og fargetemaer |
| [Tilgjengelighetsgjennomgang](_bmad-output/planning-artifacts/ux-designs/ux-G22-bernardo-kverno-moystad-nguyen-2026-11-07/review-accessibility.md) | Gjennomgang av UX-designet mot WCAG 2.1 AA, med funn og testdekning |
| [Arkitekturspine](_bmad-output/planning-artifacts/architecture/architecture-G22-bernardo-kverno-moystad-nguyen-2026-11-08/ARCHITECTURE-SPINE.md) | Arkitekturbeslutningene (AD-1–AD-19) som alle stories skal følge, med stack, miljøer, datamodell og kobling til FR/NFR. Beslutningsloggen (`.memlog.md`) og reviewene ligger i samme mappe. |
| [Epics og stories](_bmad-output/planning-artifacts/epics.md) | Epic 1–7 med stories, akseptansekriterier, kuttrekkefølge og leveransen |
| [Sprintstatus](_bmad-output/implementation-artifacts/sprint-status.yaml) | Status for hver epic og story |
| [Endringsforslag 27. november](_bmad-output/planning-artifacts/sprint-change-proposal-2026-11-27.md) og [3. desember](_bmad-output/planning-artifacts/sprint-change-proposal-2026-12-03.md) | Begrunnelse for bilde av oppdraget (FR-27) og Meldinger (FR-28, FR-29) |
| [Specer og kontekst for stories](_bmad-output/implementation-artifacts/) | Én `spec-*.md` per story med plan, review-funn og verifikasjon, og `epic-*-context.md` per epic |
| Retrospektiver | [Epic 1](_bmad-output/implementation-artifacts/epic-1-retro-2026-11-26.md), [Epic 2–4](_bmad-output/implementation-artifacts/epic-2-3-4-retro-2026-12-03.md), [Epic 5–7](_bmad-output/implementation-artifacts/epic-5-6-7-retro-2026-12-06.md) og [sluttretro](_bmad-output/implementation-artifacts/prosjekt-retro-2026-12-06.md) |
| [Utsatt arbeid](_bmad-output/implementation-artifacts/deferred-work.md) | Funn fra reviewene som er utsatt, med begrunnelse og hva som er løst senere |
| [T2](docs/tester/T2-tastatur.md), [T3](docs/tester/T3-skjermleser.md), [T4](docs/tester/T4-bredder-og-zoom.md), [T5](docs/tester/T5-kontrast-og-farge.md) og [T6](docs/tester/T6-brukertest.md) | Protokollene for de manuelle testene av universell utforming og brukertesten |
| [Modellprøve for FR-24](docs/tester/FR-24-openrouter-modellprove.md) | Gratismodellen i OpenRouter prøvd med fem faste testtekster |
| [Leveransekontroll for story 6.3](docs/tester/leveransekontroll.md) | README-prøve, testsporbarhet, skjema, Git-historikk, produksjonskontroll og sluttkontrollen 12.–14. desember 2026 |
| [Kjerneflyten i produksjon](docs/tester/kjerneflyt-produksjon.md) | Kjerneflyten klikket gjennom i produksjon i sluttkontrollen, med skjermbilder |
| [README-test](docs/tester/readme-test-ekstern.md) og [testinstruks](docs/tester/readme-testinstruks.md) | Protokollen for README-testen med en person utenfor gruppen (SM-3), og instruksen testpersonen fikk |
| [KI-sesjonslogger](.logs/) | Oppgaver, valg, resultater og åpne punkter per gruppemedlem |
| [Sensorveiledning del 1](docs/sensorveiledning-del1.md) | Kriteriene prosjektet vurderes etter |

## Slik jobber vi med KI

- Vi bruker [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD) (v6.12.4) med Claude Code. Arbeidet går i rekkefølgen brief → PRD → UX → arkitektur → epics og stories → kode, og hvert steg bygger på dokumentet fra steget før.
- Krav-ID-ene i PRD-en (FR-N, NFR-N) brukes i stories, commits og PR-er, slik at et krav kan spores fra briefen til koden.
- Hver KI-økt logges i `.logs/<navn>/`: hva vi ba om, hvordan det ble løst, resultatet og hva som gjenstår. Åpne punkter samles i `.logs/<navn>/issues.md`.
- [CLAUDE.md](CLAUDE.md) gir Claude Code prosjektets regler, blant annet at sensorveiledningen skal følges i alt arbeid.

## Mappestruktur

```text
main.py             Inngangspunkt for uvicorn og Vercel: app = lag_app()
app/                Appen: core/ (felles kjerne) og slicene identity/, oppdrag/ (med meldinger.py), profil/, ki/
app/seed.py         Gjør databasen klar lokalt (uv run python -m app.seed)
app/admin.py        Manuell hjelp: nytt-passord og slett-konto (uv run python -m app.admin <kommando> <e-post>)
data/postnumre.tsv  Brings postnummerregister i UTF-8
data/eksempelbilder/  Bildene til de 15 eksempeloppdragene i seed
migrations/         Alembic-migreringer (skjema og postnumre); alembic.ini er oppsettet
tests/              pytest-tester per slice; tests/core/ har arkitektur, mellomvare, tilgang, feil og migrering
tests/e2e/          T1: Playwright og axe i ekte nettleser (uv run pytest -m e2e)
scripts/roykttest.py  Røyktest mot en publisert versjon (brukes av deploy.yml)
scripts/prov_openrouter.py  Modellprøven for FR-24 og FR-25 mot OpenRouter
.github/workflows/  CI (ci.yml), publisering (deploy.yml) og keepalive (keepalive.yml)
vercel.json         Vercel-oppsett: region, maks kjøretid, Git-publisering av; .vercelignore utelater dokumenter og tester
pyproject.toml      Avhengigheter; uv.lock låser versjonene
.claude/skills/     BMAD-skills og sesjonslogg-skillen for Claude Code
.agents/skills/     BMAD-skillene for andre KI-agenter som leser AGENTS.md
_bmad/              BMAD-rammeverket: konfigurasjon og skript
_bmad-output/       BMAD-dokumenter: planning-artifacts/ (brief, PRD, UX, arkitektur, epics) og
                    implementation-artifacts/ (specer, retroer, utsatt arbeid, sprint-status.yaml)
docs/               Sensorveiledning og faglærers tilbakemelding på product brief
docs/tester/        Manuelle testprotokoller (T2–T6), modellprøve og leveransekontroll
.logs/              KI-sesjonslogger per gruppemedlem
CLAUDE.md           Instruksjoner til Claude Code
AGENTS.md           Instruksjoner til andre KI-agenter, med henvisning til CLAUDE.md
```

## For gruppen: oppsett for BMAD

BMAD-skillene kjører skriptene i `_bmad/scripts/` med `uv run`. Det krever:

- Python 3.11 eller nyere. Python installeres for hele maskinen, ikke i prosjektmappa.
- [uv](https://docs.astral.sh/uv/getting-started/installation/)

Sjekk med `python --version` og `uv --version`. Personlige BMAD-innstillinger ligger i `_bmad/config.user.toml`, som ikke er i repoet.

## Kontoer for drift

Appen publiseres på Vercel med database hos Supabase (se [Publisering i produksjon](#publisering-i-produksjon) og arkitekturspinen). Hemmeligheter ligger i Vercel og GitHub Secrets, aldri i repoet.

Eieren sjekker i Supabase at prosjektet er aktivt (ikke satt på pause) og at siste keepalive-kjøring er grønn, før hver demo og jevnlig til sensuren er ferdig, ikke bare før innlevering. GitHub slår av planlagte workflows etter 60 dager uten aktivitet i repoet, og da stopper keepalive.

| Tjeneste | Eier | Reserve |
|---|---|---|
| Vercel | Heidi Kverno | ingen |
| Supabase | Heidi Kverno | ingen |
| OpenRouter (KI i produksjon) | Heidi Kverno | ingen |

Det finnes ingen reserve for driftskontoene (avvik fra AR-10, ført i PRD §9.2). Heidi har satt opp og eier alle tre kontoene, og ingen andre i gruppen har tilgang til dem. Risikoen begrenses slik:

- Keepalive hindrer at Supabase settes på pause.
- Feiler en publisering, ruller Heidi tilbake med Instant Rollback i Vercel.
- Heidi sjekker produksjonen og Supabase før hver demo og før innlevering.
- Oppsettet, hemmelighetene (bare navnene) og publiseringen er dokumentert i [Publisering i produksjon](#publisering-i-produksjon), slik at noen andre kan sette det opp på nytt med egne kontoer.
- Går OpenRouter ned eller gratismodellen forsvinner, får brukeren en feilmelding og fyller inn feltene selv. Fjernes nøkkelen i Vercel, bruker appen mock.

## Medlemmer

- Reika Bernardo
- Heidi Kverno
- Anders Møystad
- Jenny T Nguyen
