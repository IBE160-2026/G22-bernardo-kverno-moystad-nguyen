# Story 6.1 – manuelle UU-tester

## 2026-12-03 kl. 15:08 — Heidi

### Oppgave
Kjør bmad-build for story 6.1, de manuelle testene av universell utforming T2–T5.

### Plan
- Leste sprintstatus, storyen, T8-loggen og prosjektreglene. Samlet Epic 6-konteksten og undersøkte UX-krav, testoppsett og tidligere funn.
- Skrev [spesifikasjonen for story 6.1](../../_bmad-output/implementation-artifacts/spec-6-1-manuelle-tester-av-universell-utforming.md) med én protokoll per test, kravspor og kriterier for retest.

### Resultat
- Utkastet er klart for BMADs godkjenningspunkt. Sprintstatus er fortsatt `backlog`.
- `docs/tester/` finnes foreløpig ikke. Protokollene skal opprettes som del av arbeidet. Det kjente problemet med vannrett rulling ved 320 px og 200 % tekst er lagt inn under T4.
- T2–T5 ble ikke kjørt i planleggingsøkten.

### Åpne punkter
- Gjennomfør og dokumenter T2–T5 etter godkjenning. Verifiser tilgang til NVDA eller VoiceOver, og faktisk liggende telefon og 200 % tekst i operativsystemet for kontrollpunktene som krever det.

## 2026-12-03 kl. 15:21 — Heidi

### Oppgave
Fortsett etter godkjent spesifikasjon. Gjennomfør og dokumenter T2–T5 for story 6.1.

### Plan
- Kjør kjerneflytene med seed i isolert SQLite og Chromium. Dokumenter tastatur, tilgjengelighetstre, bredder, zoom, kontrast og tvungne farger med egne protokoller.
- Reproduser vannrett rulling ved stor tekst, rett årsaken og legg inn regresjonsdekning.

### Resultat
- Fire protokoller og seks skjermbilder ligger under [docs/tester](../../docs/tester/). Kjerneflytene med bilde ble kjørt ved 360, 768 og 1280 px og med emulerte tvungne farger. Detaljsiden med bilde ble kontrollert ved 200 % og 400 % nettleserzoom.
- Tekstbryting i logo, kvittering og kategorimerke løste det tidligere funnet ved 320 px med 200 % CSS-rotstørrelse og økt tekstavstand. 347 eksisterende E2E-tester og tre nye regresjonstilfeller besto.
- Storyen står som `in-progress`. Protokollene og README viser hva som er verifisert.
- Etter bestilling fra Heidi ble `main` pushet til `origin/main`. Pushen omfattet loggcommitene `f3d5ad1` og `516c800`.

### Åpne punkter
- Fullfør den visuelle tastatur- og kontrastgjennomgangen, inkludert dialoger, filvelger og fokustilstander.
- Bekreft opplesning med NVDA eller VoiceOver og test 200 % systemtekst, hele flyten med 200 % nettleserzoom og en liggende fysisk telefon med skjermtastatur.

## 2026-12-03 kl. 15:52 — Heidi

### Oppgave
Oppdater lokal main med PR #25 og #26, flytt storyarbeidet til egen gren, løs sprintstatuskonflikten og åpne PR.

### Plan
- Stash også nye testprotokoller og skjermbilder, hent main med fast-forward og legg endringene tilbake på storygrenen.
- Sjekk sprintstatus og kjør regresjonstestene før publisering av grenen.

### Resultat
- Main ble oppdatert til `ccdeda4`. Sprintstatus beholder 5.1 som `done` og 6.1 som `in-progress`.
- Tre målrettede Playwright-tester besto. Heidis Chrome-gjennomgang ble ført i T4.
- Rettingen og dokumentasjonen ligger i `5864f58` og `f83a359`. [PR #27](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/27) er åpnet som utkast.

### Åpne punkter
- De åpne kontrollene i T2–T5 står fortsatt i protokollene og i issues.md.
