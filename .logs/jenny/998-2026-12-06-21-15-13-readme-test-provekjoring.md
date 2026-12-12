# README-test: prøvekjøring med KI (#36)

## 2026-12-06 kl. 21:15 — Jenny

### Oppgave
Jenny ba om å starte på #36, README-testen på ren maskin (SM-3, NFR-1). Målet er at en person utenfor gruppa får appen i gang bare ved å følge README.

### Hva KI-en foreslo
- Claude prøvekjørte «Kom i gang» fra en fersk kopi av `main` i en tom Linux-container, og laget en protokoll for testpersonen. Den har instruks, et skjema og et mål om under 15 minutter uten hjelp.
- Claude foreslo å finne en medstudent fra en annen gruppe, helst på Windows eller Mac.

### Jennys vurderinger
- Jenny spurte om testen må sendes fysisk til testpersonen. Svaret var nei, en lenke til repoet holder.
- Hun spurte om testen kunne erstattes av at en ekstern bare ser på README. Claude svarte nei, fordi SM-3 og sensorveiledningen krever at appen faktisk kjøres etter README.
- Hun valgte å ikke skjule at testen mangler. Leveransekontrollen skulle inntil videre si at testen ikke er sendt til en person utenfor gruppa, og at det er gjort en prøvekjøring med KI. Da ser sensor den faktiske statusen.
- Hun flettet PR #42 før Heidi hadde sett på den. Hun valgte selv å flette, fordi avsnittet bare var en foreløpig status og ikke endelig. Hun spurte så hvordan hun kunne gå tilbake og legge Heidi til som reviewer. Claude anbefalte å la PR-en stå fremfor å reversere den, og Jenny gjorde det. Grunnen var at det bare gjaldt ett avsnitt i en dokumentasjonsfil, at CI var grønn, og at en reversering ville gitt tre PR-er for ett avsnitt. Heidi fikk lenken og kan kommentere i etterkant. Lærdommen er å legge til reviewer før «Merge pull request».

### Resultat
- Prøvekjøringen: alle tre kommandoene gikk uten feil på under ett minutt, og som Ola viste appen fire oppdrag, slik README sier.
- Protokollen for testpersonen ligger utenfor repoet, i prosjektmappen i Claude.
- edce61e: `docs/tester/leveransekontroll.md` fikk et avsnitt om at README-testen med ekstern person ikke er gjort, så SM-3 ikke er bekreftet, og at prøvekjøringen med KI ikke erstatter den. Claude laget committen og PR #42 i Jennys navn via nettleseren. PR-en viser til #36 uten å lukke det.
- Alle fire CI-jobbene ble grønne før PR-en ble flettet.

### Åpne punkter
- #36: README-testen med en person utenfor gruppa gjenstår. Etterpå oppdateres leveransekontrollen, og story 6.3 og epic 6 settes til `done`.
