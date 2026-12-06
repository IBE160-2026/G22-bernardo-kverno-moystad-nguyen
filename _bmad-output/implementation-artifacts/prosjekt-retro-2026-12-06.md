---
type: prosjekt-retro
date: 2026-12-06
headless: true
status: foreløpig
---

# Sluttretro: Nabolagshelten

Retroen ser på hele prosjektet, fra product brief til leveransen, og ikke på én epic. Den er skrevet av Claude for Jenny 6.12.2026, ni dager før fristen, og bygger bare på sporene i repoet: planleggingsdokumentene, de fire epic-retroene, sprint-status, git-historikken, PR-er og issues på GitHub, testprotokollene og sesjonsloggene. Den er **foreløpig**: README-testen (#36) og sluttkontrollen (#37) gjenstår, og retroen bør oppdateres når de er gjort.

Gruppens egne opplevelser står ikke i repoet. De står derfor som spørsmål til slutt, til bruk i refleksjonsrapporten (del 2, 30 %), og retroen gjetter ikke på dem.

## Prosjektet i tall

| Fase | Datoer | Spor i repoet |
|---|---|---|
| Oppstart, product brief og tilbakemelding | 7.9.–5.11. | Brief v2.1 (`92a0bf3`), faglærers tilbakemelding (`151ff01`, nå i `docs/`) |
| PRD og UX | 5.–12.11. | PRD v0.1–v1.1 med review med fire linser, UX-spinene (DESIGN.md, EXPERIENCE.md), tilbakemelding på PRD (`3e9e0ad`) |
| Arkitektur, epics og sprint-planlegging | 23.–24.11. | Arkitekturspinen med AD-1–AD-18, PRD v1.2, `epics.md`, `sprint-status.yaml` |
| Bygging | 24.11.–4.12. | 7 epicer, 29 stories, 2 herdinger (T-1, T-8), 2 endringsforslag (FR-27 bilde, FR-28/29 meldinger) |
| Klargjøring for sensur | 3.12.– | Story 6.3 (README, leveransekontroll), issues #36–#41 |

- **Krav:** FR-1–FR-29 og NFR-1–NFR-12. Ingen krav ble kuttet. To krav kom til underveis (FR-27, FR-28/29), og PRD-en gikk fra v1.0 til v1.5.1 med en rad i endringsloggen for hver endring.
- **Git:** 435 commits og 42 merger på `main`. PR #1–#35 og #42 er flettet, og #43–#47 er åpne.
- **Tester:** 498 etter Epic 1, 1 894 etter Epic 2–4 og 2 079 nå (SQLite), pluss 393 T1-tester med Playwright og axe. CI kjører SQLite, Postgres 17, T1 og gitleaks på hver PR.
- **Dokumentasjon av KI-bruk:** 30 specer med triage-logg fra review, 4 epic-retroer og 49 sesjonslogger i `.logs/heidi/`.

## Mot suksessmålene

| Mål | Status 6.12. | Bevis |
|---|---|---|
| SM-1 Alle krav dekket av akseptansekriterier og tester | Oppfylt, med avvikene i PRD §9.2 | `epics.md` FR Coverage Map; leveransekontrollen |
| SM-2 Hver regel R1–R13 har en automatisk test | Oppfylt | `docs/tester/leveransekontroll.md` (R1–R13 med testreferanser) |
| SM-3 En person utenfor gruppen starter appen fra README | **Ikke nådd** | Issue #36. Prøvekjøring med KI er gjort (PR #42) |
| SM-4 Legge ut et oppdrag på under to minutter | Delvis påvist | T6: påvist for TP2 og TP3, sannsynlig for TP1 (tiden gjelder hele runden) |
| SM-5 Ingen alvorlige axe-funn i T1 | Oppfylt | 393 T1-tester i CI |
| SM-C2 Ikke flere funksjoner før SM-1–SM-3 | **Brutt bevisst** 3.12. | Meldinger ble lagt til før SM-3, ført i PRD §9.2 |

## Mot sensorveiledningen

En grov selvvurdering per kriterium ut fra sporene i repoet. Den er ikke en karakter, men en liste over hva som er sterkt og hva som kan rettes før fristen.

| # | Kriterium (vekt) | Sterkt | Svakt eller gjenstår |
|---|---|---|---|
| 1 | Prosess og KI-styring (30 %) | Krav-ID-er går fra PRD via stories og specer til commit-emner. Dokumentene er oppdatert underveis (PRD v1.0–v1.5.1, to endringsforslag). Sesjonslogger knytter KI-økter til commits | Nesten alle commits på `main` er gjort under ett navn (Heidi). Store enkeltcommits i 4.2–4.5, 5.1, 7.1 og 7.2. Logger finnes bare i `.logs/heidi/` til PR #46 er flettet |
| 2 | Funksjonalitet og omfang (20 %) | Alle 29 FR levert, med roller, flere tilstander og ikke-trivielle regler (R1–R13). Avvik står i §9.2 | Ingen kjente brudd på kjerneflyten |
| 3 | Kvalitetssikring og testing (15 %) | Over 2 000 automatiske tester, manuelle protokoller T2–T6, review med tre linser i alle specer, og triage-logger som viser hva som ble rettet og avvist PR #1–#42 ble flettet uten review eller kommentar på GitHub, så sporene av kodegjennomgang fram til 6.12. finnes i specene. Under arbeid: Jennys review-kommentarer på #24, #33 og #34, og review av #43–#47 |
| 4 | Design og UX (10 %) | UX-spinene, skisser, T2–T5 bestått, axe i CI | – |
| 5 | Kodekvalitet og arkitektur (10 %) | Mappene følger AD-1, og en test håndhever importretningen | Ingen linter i CI fram til 6.12. Under arbeid: ruff i CI på grenen `jenny/ruff-ci`. `app/oppdrag/service.py` er 2 444 linjer |
| 6 | README og kjørbarhet (10 %) | README med status, kommandoer, testbrukere og lenker. Prøvekjørt med KI på ren maskin | README-testen med en person utenfor gruppen gjenstår (#36) |
| 7 | Ryddighet (5 %) | gitleaks i CI og på hele historikken, `.env.example` uten nøkler | Sluttkontroll av rotmappen før innlevering (#37) |

## Hva fungerte

- **BMAD-flyten ga sporbarhet.** Hvert krav har en ID som går igjen i stories, specer, commits og PR-titler. Når planen endret seg, ble det gjort med `bmad-correct-course` og et skriftlig endringsforslag (27.11. og 3.12.), ikke bare i koden.
- **Retroene førte til faktiske rettinger.** Etter Epic 1 kom herdingen T-1, og etter Epic 2–4 kom T-8. Funnene fra retroene (feil avrunding av stjerner, kappløp på Postgres, manglende tester) ble rettet før neste epic. Av 13 tiltak fra retroene er 5 bekreftet ferdige, 2 foreslås ferdige i retroen for Epic 5–7, og 4 er delvis gjort.
- **Review med flere linser fant ekte feil.** Triage-loggene viser feil som ville gått til produksjon: backfill som hoppet over tidligere hjelpere (7.1), «Send» som markerte motpartens melding som lest (7.2) og en returadresse som traff en POST-rute (5.1). De viser også at mange KI-funn ble vurdert og avvist med begrunnelse.
- **Testene ble skrevet sammen med koden.** Antallet tester vokste jevnt med hver epic, og CI kjører både SQLite og Postgres. Det fanget forskjeller mellom databasene som SQLite skjuler.
- **Universell utforming var med fra starten.** axe i CI fra story 1.5, og de manuelle testene T2–T5 bestod på første runde etter små rettinger.

## Hva fungerte mindre bra

- **Tempoet økte mot slutten.** Byggingen tok elleve dager. 3.12. alene har 75 commits, og fire agentøkter jobbet samtidig. Det ga flettekonflikter i `sprint-status.yaml`, like loggnumre og store commits der en agent bygget en hel story i én økt.
- **Scope vokste før SM-3 var nådd.** Både bildet (FR-27) og Meldinger (FR-28/29) kom fra produkteierens egne tester og var godt begrunnet. Men README-testen, som sensor vekter direkte, er fortsatt ikke gjort 6.12.
- **Arbeidet er lite synlig fordelt i git.** Sensorveiledningen sier at ujevn commit-statistikk alene ikke gir trekk, men refleksjonsrapporten bør forklare hvem som gjorde hva, også det som ikke synes i git.
- **Lite menneskelig review på GitHub.** Fram til 6.12. ble all kodegjennomgang gjort med KI-linser i BMAD, og PR #1–#42 ble flettet uten kommentarer. Jenny har begynt å legge synlige review-kommentarer på Heidis PR-er (#24, #33 og #34), og Jennys PR-er #43–#47 venter på review fra Heidi.
- **Noen tiltak ble aldri fulgt opp:** T-7 (sjekk av Vercel-bunten) og T-9 (føre R4 og R8 i `deferred-work.md`).

## Lærdommer

| # | Lærdom | Bevis |
|---|---|---|
| L1 | En agent som bygger en hel story alene, committer i store klumper. Be om én commit per oppgave i specen, og sjekk `git log --stat` før PR | Epic 2–4 S6; Epic 5–7 S5 |
| L2 | SQLite og Postgres oppfører seg ulikt ved samtidighet. Test mot den databasen som kjører i produksjon | Epic 2–4 R3, R4, P3 |
| L3 | En spec for en story som endrer en tidligere storys flyt, bør liste den storyens regler. Ellers forsvinner de når specene blir kortere | Epic 1 T-6; Epic 2–4 S7 |
| L4 | Mål det kravet faktisk sier. Brukertesten målte hele runden, ikke tiden SM-4 ber om | T6 |
| L5 | Det sensor vekter tyngst (README-testen, synlig review), bør gjøres før nye funksjoner | SM-C2; Epic 5–7 P3 |
| L6 | Parallelle agenter trenger hver sin worktree og én eier av sprint-status | Epic 5–7 S6 |

## Gjenstår før fristen

- #36 README-test på ren maskin, med protokoll i `docs/tester/` (Jenny).
- #37 Sluttkontroll av `main`, Vercel og Supabase, og sletting av testkontoen (story 6.3).
- PR #43–#47 (Jennys rettinger og logger) til review og fletting.
- Flett ruff i CI (grenen `jenny/ruff-ci`).
- Fullfør synlig review på GitHub: Jennys kommentarer på #24, #33 og #34, og Heidis review av #43–#47.
- Oppdater denne retroen og Epic 6-vurderingen når 6.3 er `done`.

## Spørsmål til gruppen

Svarene hører hjemme i refleksjonsrapporten. Retroen gjetter ikke på dem:

1. Hvordan fordelte dere arbeidet, også det som ikke synes i git (testpersoner, manuelle tester, beslutninger som produkteier)?
2. Når stolte dere på KI-en, og når overstyrte dere den? Har dere et konkret eksempel der dere avviste et forslag og hadde rett?
3. Hva betydde det at én person styrte de fleste KI-øktene? Hva ville dere gjort annerledes med fire personer og fire agenter?
4. Var det riktig å legge til Meldinger 3.12.? Hva ville dere kuttet i stedet, om noe?
5. Hvilken del av BMAD ga mest verdi, og hvilken føltes som papirarbeid?
6. Hva tar dere med til neste prosjekt?
