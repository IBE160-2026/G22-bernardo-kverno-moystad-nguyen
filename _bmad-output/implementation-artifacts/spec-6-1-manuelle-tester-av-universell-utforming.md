---
title: 'Story 6.1 – Manuelle tester av universell utforming'
type: 'chore'
created: '2026-12-03'
baseline_commit: 'f3d5ad1cacf5312d47290163fc871cc65e524507'
status: 'in-progress'
route: 'dispatch'
review_loop_iteration: 0
context: ['{project-root}/_bmad-output/implementation-artifacts/epic-6-context.md']
---

<frozen-after-approval reason="Godkjent omfang">

## Intent

Det skal være dokumentert at brukere med tastatur, skjermleser, stor tekst og nedsatt syn kan gjennomføre kjerneflytene. Gjennomfør T2–T5 og rett alvorlige funn eller dokumenter dem i README. Spor arbeidet mot NFR-6, NFR-7, NFR-8, NFR-11, FR-27, UX-DR32 og UX-DR33.

## Boundaries & Constraints

Bruk en separat lokal database med oppdiktede data. Før dato, testmiljø, kontrollpunkter, observasjon, funn og eventuell retest i hver protokoll. Oppgi hvilke kontroller som gjenstår når nødvendig utstyr mangler. T1 kan supplere protokollene med automatisert evidens. T6 og README-test på ren maskin tilhører andre stories.

</frozen-after-approval>

## Code Map

- `_bmad-output/planning-artifacts/epics.md` § Story 6.1 beskriver akseptansekriteriene. `EXPERIENCE.md` beskriver UJ-1, UJ-2, dialogene, fokus, opplesning og feltattributtene. `DESIGN.md` gir kontrastparene. PRD §3 gir ordlisten.
- `README.md` beskriver oppstart, seed og testkontoer med oppdrag i relevante tilstander. `tests/e2e/test_t1.py` og `tests/e2e/test_klientatferd.py` gir automatisert regresjonsdekning.
- `app/oppdrag/templates/oppdrag/detaljer.html` har dialogene Avbryt oppdrag, Velg hjelper, Fjern hjelper, Trekk meg fra oppdraget og Marker som utført. Sjekk også dialogvarianter fra Mine oppdrag og den egne siden for sletting av konto. Felles fokuslogikk ligger i `app/core/static/js/dialog.js`.
- `_bmad-output/implementation-artifacts/deferred-work.md` registrerer vannrett rulling på detaljsiden ved 320 px med 200 % tekst. Reproduser og retest i T4.

## Tasks & Acceptance

- [ ] `docs/tester/T2-tastatur.md` – Gitt seedede og midlertidige brukere, når UJ-1, UJ-2, registrering, innlogging, rediger profil og slett konto gjennomføres uten mus, dokumenter «Hopp til innholdet», synlig fokus, dato og klokkeslett, kategori, stjerner og alle dialoger med fokusretur. Kontroller felttyper og `autocomplete` mot EXPERIENCE. Mål brødtekst og trykkflater i DevTools mot 18 og 48 px.
- [ ] `docs/tester/T3-skjermleser.md` – Gitt NVDA på Windows eller VoiceOver, når UJ-1 og UJ-2 steg 3–6 testes, dokumenter det som leses opp, med antall treff etter filtervalg. Prøv en feiloppsummering, følg lenkene til feltene og sjekk en kvittering etter sidelasting.
- [ ] `docs/tester/T4-bredder-og-zoom.md` og `docs/tester/skjermbilder/` – Gitt UJ-1 og UJ-2, når flytene testes ved 360, 768 og 1280 px, dokumenter begge med skjermbilder og lenker. Kontroller 320 px uten vannrett rulling, 200 % nettleserzoom, WCAG 1.4.12-tekstavstand, 200 % tekst i operativsystemet og liggende telefon med bunnmeny og fokusert felt. Dokumenter faktisk utstyr og innstillinger.
- [ ] `docs/tester/T5-kontrast-og-farge.md` – Gitt kontrasttabellen i DESIGN, når aktuelle tekst-, kant-, fokus- og tilstandspar måles i appen, dokumenter fargene og forholdstallene. Gjennomfør flyten i gråtoner eller tvungne farger og dokumenter om status og valg kan forstås.
- [ ] `docs/tester/T2-tastatur.md`, `T3-skjermleser.md`, `T4-bredder-og-zoom.md` og `T5-kontrast-og-farge.md` – Gitt et oppdrag med bilde, når hver test kjøres, inkluder «Bilde (valgfritt)», «Hva viser bildet?» og det publiserte bildet med alt-tekst (FR-27). Registrer relevante avvik mot PRD §3 for knapper og overskrifter.
- [ ] `app/` og `README.md` – Gitt avvik fra ordlisten, rett ordlyden. Gitt et alvorlig UU-funn, rett og retest det eller før en begrunnet kjent begrensning i README. Knytt rettingen til kontrollpunktet.
- [x] `_bmad-output/implementation-artifacts/sprint-status.yaml` og `deferred-work.md` – Oppdater status og dokumenter faktisk verifiserte rettinger. Knytt åpne manuelle kontroller til riktig protokoll.

## Implementation Notes

- T2–T5 ligger i `docs/tester/`. Protokollene identifiserer nettleserkontroller, observerte funn og gjenstående manuell verifikasjon.
- T4 reproduserte vannrett rulling ved 320 px med forstørret tekst. Tekstbryting i logo, kvittering og kategorimerke ble rettet og verifisert med 200 % CSS-rotstørrelse og økt tekstavstand. T1 har regresjonsdekning på tre berørte sider og tilstander.
- 347 eksisterende E2E-tester besto. De tre nye regresjonstilfellene besto i en egen kjøring. Skjermbildene er kontrollert ved 360, 768 og 1280 px.
- Storyen står som `in-progress` mens blant annet skjermleseropplesning, operativsystemets tekstskalering og en liggende fysisk telefon gjenstår.

## Spec Change Log

## Review Triage Log

## Verification

- Kontroller protokollene mot alle akseptansekriteriene i story 6.1, og åpne skjermbildelenkene.
- Ved kodeendringer, kjør relevante tester og `uv run pytest -m e2e`. Gjenta de manuelle kontrollpunktene som utløste rettingen.
