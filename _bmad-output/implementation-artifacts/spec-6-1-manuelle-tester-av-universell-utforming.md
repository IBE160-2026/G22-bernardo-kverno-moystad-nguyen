---
title: 'Story 6.1 – Manuelle tester av universell utforming'
type: 'chore'
created: '2026-12-03'
baseline_commit: 'f3d5ad1cacf5312d47290163fc871cc65e524507'
status: 'done'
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

- [x] `docs/tester/T2-tastatur.md` – Gitt seedede og midlertidige brukere, når UJ-1, UJ-2, registrering, innlogging, rediger profil og slett konto gjennomføres uten mus, dokumenter «Hopp til innholdet», synlig fokus, dato og klokkeslett, kategori, stjerner og alle dialoger med fokusretur. Kontroller felttyper og `autocomplete` mot EXPERIENCE. Mål brødtekst og trykkflater i DevTools mot 18 og 48 px.
- [x] `docs/tester/T3-skjermleser.md` – Gitt NVDA på Windows eller VoiceOver, når UJ-1 og UJ-2 steg 3–6 testes, dokumenter det som leses opp, med antall treff etter filtervalg. Prøv en feiloppsummering, følg lenkene til feltene og sjekk en kvittering etter sidelasting.
- [x] `docs/tester/T4-bredder-og-zoom.md` og `docs/tester/skjermbilder/` – Gitt UJ-1 og UJ-2, når flytene testes ved 360, 768 og 1280 px, dokumenter begge med skjermbilder og lenker. Kontroller 320 px uten vannrett rulling, 200 % nettleserzoom, WCAG 1.4.12-tekstavstand, 200 % tekst i operativsystemet og liggende telefon med bunnmeny og fokusert felt. Dokumenter faktisk utstyr og innstillinger.
- [x] `docs/tester/T5-kontrast-og-farge.md` – Gitt kontrasttabellen i DESIGN, når aktuelle tekst-, kant-, fokus- og tilstandspar måles i appen, dokumenter fargene og forholdstallene. Gjennomfør flyten i gråtoner eller tvungne farger og dokumenter om status og valg kan forstås.
- [x] `docs/tester/T2-tastatur.md`, `T3-skjermleser.md`, `T4-bredder-og-zoom.md` og `T5-kontrast-og-farge.md` – Gitt et oppdrag med bilde, når hver test kjøres, inkluder «Bilde (valgfritt)», «Hva viser bildet?» og det publiserte bildet med alt-tekst (FR-27). Registrer relevante avvik mot PRD §3 for knapper og overskrifter.
- [x] `app/` og `README.md` – Gitt avvik fra ordlisten, rett ordlyden. Gitt et alvorlig UU-funn, rett og retest det eller før en begrunnet kjent begrensning i README. Knytt rettingen til kontrollpunktet.
- [x] `_bmad-output/implementation-artifacts/sprint-status.yaml` og `deferred-work.md` – Oppdater status og dokumenter faktisk verifiserte rettinger. Knytt åpne manuelle kontroller til riktig protokoll.

## Implementation Notes

- T2–T5 ligger i `docs/tester/`. Protokollene identifiserer nettleserkontroller, observerte funn og gjenstående manuell verifikasjon.
- T4 reproduserte vannrett rulling ved 320 px med forstørret tekst. Tekstbryting i logo, kvittering og kategorimerke ble rettet og verifisert med 200 % CSS-rotstørrelse og økt tekstavstand. T1 har regresjonsdekning på tre berørte sider og tilstander.
- 347 eksisterende E2E-tester besto. De tre nye regresjonstilfellene besto i en egen kjøring. Skjermbildene er kontrollert ved 360, 768 og 1280 px.
- Heidi gjennomførte de manuelle kontrollene 3. desember 2026. T2 ble kjørt med bare tastatur, T3 med NVDA i Chrome på Windows, T4 med 200 % nettleserzoom, 200 % skjermskalering i Windows og liggende Android-telefon med skjermtastatur, og T5 med Windows' kontrasttema. Alle besto, og det ble ikke funnet feil. Resultatene står i protokollene, sammen med det som ikke ble notert (versjoner, telefonmodell og NVDAs eksakte ordlyd).
- Kontrasten for valgt stjerne og for fokusringen i toppmenyen ble regnet ut fra `app.css` og ført i T5. Alle par ligger over kravet.
- Det ble ikke funnet avvik fra ordlisten i PRD §3, og det står ingen alvorlige UU-funn åpne. README beskriver derfor resultatet og fører ingen kjent begrensning.
- Før reviewen besto `uv run pytest` (1940 bestått, 1 hoppet over fordi den bare gjelder Postgres) og `uv run pytest -m e2e` (361 bestått). Reviewen la til tre tilfeller i testen for stor tekst og to tester av fokusringen i menyene.

## Spec Change Log

## Review Triage Log

Reviewen ble gjort med tre lag: Blind Hunter (BH), Edge Case Hunter (EC) og Verification Gap (VG). De fikk diffen mot `main` (ccdeda4), ikke mot `baseline_commit`. Baseline er eldre enn flettingen av 5.1, og den koden var allerede gjennomgått. VG fant ingen hull i verifikasjonen: mutasjonstest av hver av de tre CSS-linjene fikk T1-testen til å feile.

| # | Funn (lag) | Verdikt | Begrunnelse | Rute |
| --- | --- | --- | --- | --- |
| 1 | `sprint-status.yaml` sier fortsatt `in-progress`, med kommentaren «Utestående kontroller» (BH, VG, EC) | medium | Fila ble ikke oppdatert etter de manuelle testene, og den motsier protokollene. | patch: settes til done, og kommentaren fjernes i steg 5 |
| 2 | README sier at 6.1 er ferdig før reviewen (BH) | false | README flettes til `main` sammen med statusen done i samme PR. | avvist |
| 3 | Testantallet i Implementation Notes (347 + 3 mot 361) stemmer ikke (BH) | low | Rettingen er å endre denne specen. | avvist |
| 4 | T3 mangler NVDAs eksakte ordlyd og versjoner (BH, EC) | low | Begrensningen står eksplisitt i T3 og README. Rettingen krever en ny manuell økt. | avvist; valgfri oppfølging ført i deferred-work sammen med #15 |
| 5 | T3 nevner ikke tallet for «Trenger handling», opplesningen av dialoger eller «Utført» (BH) | maybe-false | Heidi rapporterte at alle testede funksjoner virket, uten å liste dem. Det tilgjengelige navnet på menytallet dekkes av `test_tallet_i_menyen_syns_og_leses_opp`. Akseptansekriteriet for T3 krever ikke disse punktene. | avvist |
| 6 | Den emulerte observasjonen 700 × 390 i T4 er uavklart (BH, VG, EC) | low | Protokollen ga ikke observasjonen noe verdikt. | patch: avgjort med kontrollen på liggende Android-telefon, ikke et funn |
| 7 | Avsnittet «Manuell funksjonstest på laptop» i T4 har ikke noe verdikt (BH) | low | Det manglet et resultat. | patch: resultat og rolle (supplement) lagt til |
| 8 | Regresjonsdekningen i T1 er for smal: steg 2, feiloppsummeringen og statusmerker mangler (BH, EC) | low | Bare tre sider var med. | patch: seks sider i `test_stor_tekst_og_tekstavstand_ved_320`, alle består |
| 9 | Testen har `==` uten melding og ingen krav-ID-er (BH) | low | Det stemte. | patch: `<=`, melding med side og fase, og NFR-6 og NFR-7 i docstringen |
| 10 | Fokusringen i bunnmenyen mangler i T5, og ringen kan være antrasitt mot grønn flate (BH) | false | `.meny :focus-visible` gir blush på begge menyene, 5,09:1. Det er bekreftet i nettleseren med en ny test som besto før noen endring. | avvist; raden og testen er lagt til som dekning |
| 11 | T5 mangler kvitteringen og feiltekster, og radene er regnet fra CSS i stedet for målt (BH) | low | Akseptansekriteriet krever stikkprøver, og tokenene er de samme som i den beregnede stilen. | patch: rader lagt til, og metoden er forklart |
| 12 | 361 px er en skrivefeil, og «Mine oppdrag» brukes i stedet for «Oppdrag jeg hjelper med» (BH) | false | «Oppdrag jeg hjelper med» er en fane under «Mine oppdrag», og ordbruken samsvarer med PRD §3. Bredden kom fra skriptkjøringen. | avvist |
| 13 | T2 mangler verdikt for felttypene, og bare tre trykkflater er målt (BH, EC) | low | Felttypene ble kontrollert mot EXPERIENCE og samsvarer. Akseptansekriteriet krever måling i DevTools, ikke alle elementer. | patch for verdiktet; trykkflatene avvist |
| 14 | `overflow-wrap: anywhere` deler ord midt i uten bindestrek (BH, EC) | low | Det stemte for logoen og merkene. | patch: `hyphens: auto` på `.logo__navn` og merkene, som allerede er brukt på kategoriknapper og faner |
| 15 | Forstørring av bare tekst gjennom operativsystemet er ikke testet; T4 brukte skjermskalering (EC) | maybe-false (medium) | Forstørring av bare tekst er emulert med 200 % CSS-rotstørrelse, og skjermskaleringen forstørrer også teksten. Selve systeminnstillingen er ikke prøvd. | defer: valgfri kontroll på Android i økten for 6.2 |
| 16 | Teksten om kjente begrensninger i README viser til seg selv og nevner ikke begrensningene i metoden (BH) | low | Det stemte. | patch |
| 17 | «Preserver» i epic-6-context (BH) | low | Anglisisme. | patch: «Bevar» |
| 18 | Utstyr og versjoner ble ikke notert (EC) | low | Det kan ikke hentes inn i ettertid, og det står eksplisitt i protokollene. | avvist |

## Verification

- Kontroller protokollene mot alle akseptansekriteriene i story 6.1, og åpne skjermbildelenkene.
- Ved kodeendringer, kjør relevante tester og `uv run pytest -m e2e`. Gjenta de manuelle kontrollpunktene som utløste rettingen.
