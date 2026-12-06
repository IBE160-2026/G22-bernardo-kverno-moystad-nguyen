# README-test: prøvekjøring med KI (#36)

## 2026-12-06 kl. 21:15 — Jenny

### Oppgave
Jenny ba om å starte på #36, README-testen på ren maskin (SM-3, NFR-1). Målet var at en person utenfor gruppa får appen i gang bare ved å følge README.

### Plan
- Claude prøvekjørte «Kom i gang» i README fra en fersk kopi av `main` i en tom Linux-container, og laget en protokoll som testpersonen kan følge.
- Jenny spurte om testen kunne erstattes av at en ekstern bare leser README. Claude svarte nei: SM-3 og sensorveiledningen krever at appen faktisk kjøres etter README.
- Jenny bestemte at leveransekontrollen inntil videre skal si at testen ikke er sendt til en person utenfor gruppa, og at det er gjort en prøvekjøring med KI.

### Resultat
- Prøvekjøringen: alle tre kommandoene gikk uten feil på under ett minutt, og som Ola viste appen fire oppdrag, slik README sier. Ingen hindringer funnet.
- Protokollen for testpersonen ligger utenfor repoet (prosjektmappen i Claude), ikke i `docs/`.
- edce61e: `docs/tester/leveransekontroll.md` fikk et avsnitt om at README-testen med ekstern person ikke er gjort, så SM-3 ikke er bekreftet, og at prøvekjøringen med KI ikke erstatter den. Claude laget commiten og PR #42 i Jennys navn via nettleseren. PR-en viser til #36 uten å lukke det.
- Alle fire CI-jobbene ble grønne. Jenny flettet PR #42 før Heidi hadde sett på den. Claude anbefalte å la den stå i stedet for å reversere (bare ett avsnitt i en dokumentasjonsfil), og at Heidi får lenken og kan kommentere i etterkant. Lærdom: legg til reviewer før «Merge pull request».

### Åpne punkter
- #36: README-testen med en person utenfor gruppa (helst Windows eller Mac, uten hjelp, under 15 minutter) gjenstår. Etterpå oppdateres leveransekontrollen, og story 6.3 og epic 6 settes til `done`.
