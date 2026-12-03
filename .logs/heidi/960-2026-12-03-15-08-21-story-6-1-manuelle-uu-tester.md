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

## 2026-12-03 kl. 18:16 — Heidi

### Oppgave
CI-jobben T1 (Playwright og axe) feilet for PR #27. Finn årsaken og rett den.

### Plan
- Les CI-loggen. Testen `test_stor_tekst_og_tekstavstand_ved_320[oppdrag-detaljer]` ga scrollWidth 322 > 320 i CI, men besto lokalt i Windows.
- Finn elementet som stikker ut, rett det og legg inn regresjonsdekning.

### Resultat
- `4a6450b` gjelder «Profil» i bunnmenyen. Ordet stakk ut lokalt like under 320 px, så bunnmenyen fikk `overflow-wrap: anywhere` og `hyphens: auto`. Det rettet ikke CI-feilen, men endringen ble stående.
- `a247a4d`: feilmeldingene i T1 for vannrett rulling lister nå de innerste elementene forbi høyrekanten (`FOR_BREDE`). Kanari-testen sjekker at hjelperen virker.
- Neste CI-kjøring viste at årsaken var «Avbryt oppdrag» (`a.knapp.knapp--sekundar`, høyre kant 322,1 px). Med Linux-skriftene ble minstebredden til `.knapp` for stor. «Hopp til innholdet» ville i tillegg gitt vannrett rulling med fokus.
- `1d9f822` gir `.knapp` og `.hopp-til-innhold` `overflow-wrap: anywhere` og `hyphens: auto`, og T1 sjekker nå også med fokus på hopplenken. Lokalt kom feilen fram ved 280 px. Etter rettingen er det ingen vannrett rulling ned til 260 px.
- Lokalt besto alle 366 T1-tester. I CI for PR #27 består alle fire jobbene.
- Etter bestilling fra Heidi ble PR #27 merget med merge-commit `734fc54`. Loggcommiten ble flyttet til `main`, og `main` ble pushet til `origin/main`.

### Åpne punkter
- Sprintstatus står fortsatt på `review` for 6.1. Avgjør om storyen settes til `done` nå, eller først når de manuelle punktene i T2–T5 er ferdige.
- De manuelle punktene i T2–T5 står fortsatt i issues.md.

## 2026-12-03 kl. 18:40 — Heidi

### Oppgave
Sett story 6.1 til `done`. Heidi kjørte de manuelle testene T2–T5 i dag.

### Plan
- Gjør som for 5.1 (PR #26): egen gren `status/6-1-done` med sprintstatus og logg, PR og merging ved grønn CI.

### Resultat
- Sprintstatus for `6-1-manuelle-tester-av-universell-utforming-t2-t5` er satt til `done`. Specen sto alt som `done`, og protokollene i `docs/tester/` viser at alle kontrollpunktene i T2–T5 er bestått (`6b28478`).
- Lukket i issues.md: punktet om de manuelle testene i T2–T5, punktet om sprintstatus og de 16 tastatursjekkene for stories i Epic 2–4 som var utsatt til 6.1. T2 dekker disse.

### Åpne punkter
- Ingen nye. De manuelle sjekkene for story 1.2 og 1.4 står fortsatt åpne, fordi de også omfatter `app.admin nytt-passord` i en ekte terminal og registrering uten JS.
