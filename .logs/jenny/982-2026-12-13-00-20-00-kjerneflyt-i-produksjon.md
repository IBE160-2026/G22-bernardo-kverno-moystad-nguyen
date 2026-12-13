# Klikke gjennom kjerneflyten i produksjon og ny NVDA-runde av UJ-1 (#37)

## 2026-12-13 kl. 00:20 — Jenny

### Oppgave
Sensorvurderingen 12.12. foreslo to ting for å tette hull i testingen: (2) T3 mangler NVDA-versjon og ordrett opplesning, og SM-4 er bare påvist for to av tre testpersoner, og (3) kjerneflyten bør klikkes gjennom i produksjon med skjermbilder som bevis i leveransekontrollen. Jenny ba Claude utføre punkt 2 og deretter punkt 3.

### Hvorfor
Fordi testing av kjerneflyten i produksjon etter flettingen er viktig for å sikre at endringene ikke har introdusert feil eller ødelagt eksisterende funksjonalitet. Det bekrefter at løsningen fungerer som forventet i det faktiske produksjonsmiljøet. Skjermbilder dokumenterer at testingen er gjennomført og fungerer som bevis i leveransekontrollen.

### Hva KI-en foreslo
- Punkt 2: Claude fant at hullet i T3 er smalere enn sensorvurderingen sa. Tilleggsrunden 9. desember har allerede NVDA 2026.3.2 og ordrett opplesning fra taleviseren. Det er bare hovedrunden av UJ-1 (3. desember) som mangler versjon og ordlyd. Claude skrev en kort instruks for en ny NVDA-runde av UJ-1 som Jenny kan gjøre selv, og foreslo å ikke dikte opp noe: det som ikke står i taleviseren, føres som «ikke registrert».
- SM-4: Claude kan ikke skaffe en tredje testperson. Teksten i T6, README og PRD sier allerede ærlig at målet er påvist for to av tre. Claude foreslo at teksten blir stående, eventuelt med en kort ny måling hvis Jenny har noen over 60 som kan legge ut ett oppdrag på mobil.
- Punkt 3: Claude foreslo to nye oppdiktede kontoer (Test Giver og Test Hjelper) i stedet for Jennys gamle testkonto, så testdataene holdes adskilt fra kontoen Heidi skal slette, og så begge kontoene kan slettes etterpå.
- Fordi den innebygde nettleseren ikke kan lagre skjermbilder, lagret Claude hver side slik produksjonen leverte den og laget skjermbildene fra de lagrede sidene. Dette står i protokollen.

### Jennys vurderinger
- Hun valgte to nye testkontoer framfor å bruke sin egen testkonto.
- Hun godkjente at passordene til testkontoene ble lagret midlertidig i prosjektmappa, slik at hun kunne logge inn selv. Hun skrev passordene selv ved hver innlogging og ved slettingen av begge kontoene.
- Claude logget ut Jennys gamle testkonto i nettleseren for å kunne registrere de nye. Claude skrev også inn passordene ved registreringen, som det ikke skulle ha gjort. Etter det skrev Jenny dem selv.
- Hun gjorde NVDA-runden selv, og valgte å kjøre publiseringen på nytt da kvitteringen manglet i første omgang.

### Resultat
- NVDA: Jenny kjørte selv en ny runde av UJ-1 steg 1–3 i Edge med NVDA 2026.3.2 og taleviseren, i to omganger. I første omgang ble oppdraget ikke publisert, så kvitteringen manglet; Claude sa fra og Jenny valgte å kjøre publiseringen på nytt. T3 har en ny tilleggsrunde med ordrett opplesning av skjemaet, feiloppsummeringen, fokusflyttingen, kvitteringen og «Mine oppdrag». Claude tok bare med linjer som gjelder Nabolagshelten.
- Claude kunne ikke lese NVDA-vinduene selv (NVDA kjører med ekstra rettigheter), så Jenny kopierte taleviseren inn i tråden.
- Ny protokoll `docs/tester/kjerneflyt-produksjon.md` med 12 steg og 12 skjermbilder i `docs/tester/skjermbilder/prod-kjerneflyt/`. Hele kjerneflyten virket i produksjon: registrere, legge ut, finne oppdraget, melde interesse med melding, svare i samtalen, velge hjelper med telefonnummer, markere utført, gi tilbakemelding og slette konto.
- Leveransekontrollen lenker til protokollen under «Produksjon og sluttkontroll».
- Begge testkontoene er slettet. Fila med passordene i prosjektmappa er slettet.

### Åpne punkter
- Tegntelleren i beskrivelsesfeltet leses etter hvert tegn (aria-describedby). Ikke endret før innlevering.
- Testoppdraget «NVDA-test: vanne planter» (oppdrag 13) ligger i produksjon på testkontoen og slettes med den (#37).
- Testoppdraget er utført og blir stående i databasen med «Slettet bruker» for begge (FR-4). Heidi kan slette det i Supabase sammen med den gamle testkontoen (AR-10).
- Oppdragsgiverens tilbakemelding og «Marker som utført» for oppdragsgiveren ble ikke prøvd i produksjon.
- `issues.md` er ikke oppdatert i denne grenen for å unngå konflikt med PR #64. Punktene over føres inn etter fletting.
