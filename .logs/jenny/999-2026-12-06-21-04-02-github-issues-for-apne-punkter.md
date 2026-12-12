# GitHub Issues for åpne punkter

## 2026-12-06 kl. 21:04 — Jenny

### Oppgave
Jenny spurte om prosjektet hadde en issue-mappe, og om det burde ha en. Hun ba deretter KI-en om å gjøre de åpne punktene før innlevering til GitHub Issues («start med punkt 3»).

### Hva KI-en foreslo
- Claude svarte at prosjektet ikke har GitHub Issues, og at sensorveiledningen nevner «branches, PR-er og issues» under prosess (30 %). Forslaget var noen få ekte issues som lukkes fra PR-er med `Closes #N`, men ingen issue-mal eller mappe så nær fristen.
- Claude gikk gjennom de 24 åpne punktene i [Heidis issues.md](../heidi/issues.md) og `deferred-work.md` og foreslo seks issues. Valgene var alle seks, bare de tre første, eller å endre listen. Claude anbefalte alle seks.

### Jennys vurderinger
- Før noe ble opprettet, ba Jenny om å lære `pull`, `branch` og `push` først. Hun ville forstå arbeidsflyten før hun tok den i bruk.
- Hun spurte om GitHub Issues ville ødelegge noe, siden `.logs/heidi/issues.md` allerede fantes. Svaret var at issues ligger på GitHub og ikke rører fila. Faren er dobbel bokføring, og den løses ved å skrive issue-nummeret ved punktet.
- Hun spurte hva `.logs/heidi/issues.md` egentlig er, når det ikke finnes noen issue-mappe. Det er Heidis private huskeliste. GitHub Issues er saker som sensor kan se og koble til PR-er.
- Av forslagene på hva som gjenstod, valgte hun issues først (punkt 3) og ikke ryddingen (punkt 4).
- Hun godtok alle seks issuene slik KI-en foreslo dem, uten endringer. Begrunnelse: Hun gikk gjennom forslagene kritisk. Alle punktene viste reelle svakheter i kvalitet, sikkerhet eller brukervennlighet, og endringene lå godt innenfor prosjektets rammer.
- Hun logget selv inn på GitHub i nettleseren i Claude-appen, slik at issuene står med henne som forfatter.

### Resultat
- Claudes GitHub-app fikk 403 ved oppretting av issues. Claude fylte derfor ut issuene i nettleseren der Jenny var logget inn.
- Opprettet med etiketter (`bug` eller `documentation`):
  - #36 Story 6.3: README-test på ren maskin (SM-3, NFR-1)
  - #37 Story 6.3: Sluttsjekk av main, Vercel og Supabase, og slett testkontoen (AR-10)
  - #38 Feil: 403 ved innsending etter at nettleseren har vært lukket (FR-2, AD-5)
  - #39 Personverntekst mangler behandlingsansvarlig, formål og lagringstid (story 1.4)
  - #40 Feil: doble eksempeloppdrag når seed kjøres etter at en testkonto er slettet (story 4.5)
  - #41 Rydde åpne punkter før innlevering
- Jenny spurte etterpå om alle issuene var lukket. Svaret var nei, og at det er meningen. De lukkes én og én av en PR med `Closes #N`.

### Åpne punkter
- #37 sluttsjekk av main, Vercel og Supabase, og sletting av testkontoen, er ikke påbegynt.
