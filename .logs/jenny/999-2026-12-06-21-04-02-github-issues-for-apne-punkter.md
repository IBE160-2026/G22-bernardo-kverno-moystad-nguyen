# GitHub Issues for åpne punkter

## 2026-12-06 kl. 21:04 — Jenny

### Oppgave
Jenny ba om å gjøre de åpne punktene før innlevering synlige som GitHub Issues, slik at hvert punkt kan lukkes fra en egen PR og spores (prosess og KI-styring i sensorveiledningen).

### Plan
- Claude gikk gjennom de 24 åpne punktene i [Heidis issues.md](../heidi/issues.md) og `_bmad-output/implementation-artifacts/deferred-work.md` og laget et utkast med seks issues.
- Jenny fikk utkastet som et valg med tre alternativer (alle seks, bare tre, endre listen) og valgte å opprette alle seks.

### Resultat
- Claudes GitHub-app fikk 403 ved oppretting av issues. Jenny logget inn på GitHub i nettleseren i Claude-appen, og Claude fylte ut issuene der. Issuene står derfor med Jenny (jttn186) som forfatter.
- Opprettet med etiketter (`bug` eller `documentation`):
  - #36 Story 6.3: README-test på ren maskin (SM-3, NFR-1)
  - #37 Story 6.3: Sluttsjekk av main, Vercel og Supabase, og slett testkontoen (AR-10)
  - #38 Feil: 403 ved innsending etter at nettleseren har vært lukket (FR-2, AD-5)
  - #39 Personverntekst mangler behandlingsansvarlig, formål og lagringstid (story 1.4)
  - #40 Feil: doble eksempeloppdrag når seed kjøres etter at en testkonto er slettet (story 4.5)
  - #41 Rydde åpne punkter før innlevering
- Avtalt arbeidsmåte: en PR lukker sitt issue med `Closes #N` i beskrivelsen.

### Åpne punkter
- #37 sluttsjekk av main, Vercel og Supabase, og sletting av testkontoen, er ikke påbegynt.
- #41 rydding av åpne punkter i `issues.md`, `deferred-work.md` og `sprint-status.yaml` før innlevering er ikke påbegynt.
