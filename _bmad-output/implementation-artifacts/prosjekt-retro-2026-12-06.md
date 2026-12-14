---
type: prosjekt-retro
date: 2026-12-06
headless: false
status: ferdig
updated: 2026-12-14
verdict: accepted-with-open-items
criteria: declared
---

# Sluttretro: Nabolagshelten

Retroen ser på hele prosjektet, fra product brief til leveransen, og ikke på én epic. Den er skrevet av Claude for Jenny 6.12.2026, ni dager før fristen, og oppdatert 8.12.2026 etter README-testen 12.12.2026 med review-historikken og den delvise sluttkontrollen, og 14.12.2026 med Heidi etter sluttkontrollen (#37). Den bygger bare på sporene i repoet: planleggingsdokumentene, de fire epic-retroene, sprint-status, git-historikken, PR-er og issues på GitHub, testprotokollene og sesjonsloggene. Sluttkontrollen er gjort, og retroen er ferdig. Det som gjenstår, står under [Gjenstår før fristen](#gjenstår-før-fristen).

Gruppens egne opplevelser står ikke i repoet. De står derfor som spørsmål til slutt, til bruk i refleksjonsrapporten (del 2, 30 %), og retroen gjetter ikke på dem.

## Prosjektet i tall

| Fase | Datoer | Spor i repoet |
|---|---|---|
| Oppstart, product brief og tilbakemelding | 7.9.–5.11. | Brief v2.1 (`92a0bf3`), faglærers tilbakemelding (`151ff01`, nå i `docs/`) |
| PRD og UX | 5.–12.11. | PRD v0.1–v1.1 med review med fire linser, UX-spinene (DESIGN.md, EXPERIENCE.md), tilbakemelding på PRD (`3e9e0ad`) |
| Arkitektur, epics og sprint-planlegging | 23.–24.11. | Arkitekturspinen med AD-1–AD-18, PRD v1.2, `epics.md`, `sprint-status.yaml` |
| Bygging | 24.11.–4.12. | 7 epicer, 29 stories, 2 herdinger (T-1, T-8), 2 endringsforslag (FR-27 bilde, FR-28/29 meldinger) |
| Klargjøring for sensur | 3.–8.12. | Story 6.3 (README, leveransekontroll), issues #36–#41, README-testen i to runder (#36, #52), nytt visuelt uttrykk (#51) |
| Sluttkontroll | 12.–14.12. | KI rettet (#67), `service.py` delt (#65), kjerneflyten klikket gjennom i produksjon (#66, #68), opprydding av testdata (#69), personverninnstillingene i OpenRouter (#70, #71), #37 lukket |

- **Krav:** FR-1–FR-29 og NFR-1–NFR-12. Ingen krav ble kuttet. To krav kom til underveis (FR-27, FR-28/29), og PRD-en gikk fra v1.0 til v1.5.1 med en rad i endringsloggen for hver endring.
- **Git:** 521 commits på `main` (14.12.). PR #1–#35, #42–#48, #50, #51 og #53–#71 er flettet, og ingen er åpne.
- **Tester:** 498 etter Epic 1, 1 894 etter Epic 2–4 2 079 per 8.12. og 2 121 etter at #64–#67 var flettet 13.12. (SQLite), pluss 396 T1-tester med Playwright og axe. CI kjører SQLite, Postgres 17, T1 og gitleaks på hver PR.
- **Dokumentasjon av KI-bruk:** 30 specer med triage-logg fra review, 4 epic-retroer 51 sesjonslogger i `.logs/heidi/` og 18 i `.logs/jenny/` (14.12.).

## Mot suksessmålene

| Mål | Status 14.12. | Bevis |
|---|---|---|
| SM-1 Alle krav dekket av akseptansekriterier og tester | Oppfylt, med avvikene i PRD §9.2 | `epics.md` FR Coverage Map; leveransekontrollen |
| SM-2 Hver regel R1–R13 har en automatisk test | Oppfylt | `docs/tester/leveransekontroll.md` (R1–R13 med testreferanser) |
| SM-3 En person utenfor gruppen starter appen fra README | Oppfylt for oppstarten 8.12. Installasjonen av Git og uv etter ny README er ikke prøvd på ren maskin | `docs/tester/readme-test-ekstern.md`: runde 2 på 14 minutter bare med README |
| SM-4 Legge ut et oppdrag på under to minutter | Delvis påvist | T6: påvist for TP2 og TP3, sannsynlig for TP1 (tiden gjelder hele runden) |
| SM-5 Ingen alvorlige axe-funn i T1 | Oppfylt | 396 T1-tester i CI |
| SM-C2 Ikke flere funksjoner før SM-1–SM-3 | **Brutt bevisst** 3.12. | Meldinger ble lagt til før SM-3, ført i PRD §9.2 |

## Mot sensorveiledningen

En grov selvvurdering per kriterium ut fra sporene i repoet. Den er ikke en karakter, men en liste over hva som er sterkt og hva som kan rettes før fristen.

| # | Kriterium (vekt) | Sterkt | Svakt eller gjenstår |
|---|---|---|---|
| 1 | Prosess og KI-styring (30 %) | Krav-ID-er går fra PRD via stories og specer til commit-emner. Dokumentene er oppdatert underveis (PRD v1.0–v1.5.2, to endringsforslag). Sesjonslogger knytter KI-økter til commits, nå også i `.logs/jenny/` | Nesten alle commits på `main` er gjort under ett navn (Heidi). Store enkeltcommits i 4.2–4.5, 5.1, 7.1 og 7.2, se [Review på GitHub og store commits](#review-på-github-og-store-commits) |
| 2 | Funksjonalitet og omfang (20 %) | Alle 29 FR levert, med roller, flere tilstander og ikke-trivielle regler (R1–R13). Avvik står i §9.2. Kjerneflyten er klikket gjennom i produksjon 13.12. | KI-forslagene i produksjon kom fra mock i stedet for OpenRouter fram til 13.12. (rettet i #67) |
| 3 | Kvalitetssikring og testing (15 %) | Over 2 000 automatiske tester, manuelle protokoller T2–T6, review med tre linser i alle specer, og triage-logger som viser hva som ble rettet og avvist. Sluttkontroll i produksjon 13.–14.12. | PR #1–#42 ble flettet uten review på GitHub, så sporene av kodegjennomgang fram til 6.12. finnes i specene. Fra PR #43 fikk ti PR-er review og godkjenning på GitHub, men 17 andre ble flettet uten, se [Review på GitHub og store commits](#review-på-github-og-store-commits) |
| 4 | Design og UX (10 %) | UX-spinene, skisser, T2–T5 bestått, axe i CI | – |
| 5 | Kodekvalitet og arkitektur (10 %) | Mappene følger AD-1, og en test håndhever importretningen | Ingen linter i CI fram til 6.12., da ruff kom med PR #48. `app/oppdrag/service.py` (2 444 linjer) ble delt i mindre moduler 13.12. (#65), men `app/oppdrag/routes.py` (1 510 linjer) er ikke delt |
| 6 | README og kjørbarhet (10 %) | README med status, kommandoer, testbrukere og lenker. README-testen med en person utenfor gruppen fant tre hindringer, README ble rettet, og runde 2 gikk uten hjelp (#36, #52) | Installasjonen av Git og uv etter den rettede teksten er ikke prøvd på en ren maskin |
| 7 | Ryddighet (5 %) | gitleaks i CI og på hele historikken, `.env.example` uten nøkler | Rotmappen og gitleaks ble kontrollert 4.12. (#35), og skal gjentas på leveranserevisjonen |

## Hva fungerte

- **BMAD-flyten ga sporbarhet.** Hvert krav har en ID som går igjen i stories, specer, commits og PR-titler. Når planen endret seg, ble det gjort med `bmad-correct-course` og et skriftlig endringsforslag (27.11. og 3.12.), ikke bare i koden.
- **Retroene førte til faktiske rettinger.** Etter Epic 1 kom herdingen T-1, og etter Epic 2–4 kom T-8. Funnene fra retroene (feil avrunding av stjerner, kappløp på Postgres, manglende tester) ble rettet før neste epic. Av 13 tiltak fra retroene er 5 bekreftet ferdige, 2 foreslås ferdige i retroen for Epic 5–7, og 4 er delvis gjort.
- **Review med flere linser fant ekte feil.** Triage-loggene viser feil som ville gått til produksjon: backfill som hoppet over tidligere hjelpere (7.1), «Send» som markerte motpartens melding som lest (7.2) og en returadresse som traff en POST-rute (5.1). De viser også at mange KI-funn ble vurdert og avvist med begrunnelse.
- **Testene ble skrevet sammen med koden.** Antallet tester vokste jevnt med hver epic, og CI kjører både SQLite og Postgres. Det fanget forskjeller mellom databasene som SQLite skjuler.
- **README-testen fant det KI-prøvekjøringen ikke fant.** Prøvekjøringen med KI 6.12. gikk uten problemer, men en ekte nybegynner sto fast på installasjonen av Git og uv. Etter rettingen i #52 klarte hun oppstarten bare med README.
- **Universell utforming var med fra starten.** axe i CI fra story 1.5, og de manuelle testene T2–T5 bestod på første runde etter små rettinger.
- **service.py ble delt før innlevering, routes.py ble bevisst ikke delt.** 12.12. ble `app/oppdrag/service.py` (2 444 linjer) delt i mindre moduler uten at selve koden ble endret, med sikkerhetskopi først og alle tester grønne ([PR #65](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/65)). Før fletting 13.12. viste en sammenligning av syntakstreet at alle 135 definisjonene var uendret. CI og publisering var grønne, og en klikktest av kjerneflyten i produksjon besto etterpå. Vi delte service.py fordi den var den største svakheten i kodestrukturen, og risikoen kunne kontrolleres med sikkerhetskopi og ren flytting av kode. Gevinsten ved å dele `app/oppdrag/routes.py` (1 510 linjer) var mindre, så der valgte vi å ikke ta risikoen så nær fristen.
- **Sluttkontrollen i produksjon fant det testene ikke kunne finne.** Den delvise sluttkontrollen 12.12. viste at KI-forslagene kom fra mock. Da nøkkelen var lagt inn i Vercel, svarte OpenRouter med HTTP 404, fordi gratisvarianten av modellen ikke lenger hadde noen leverandør. En ny modellprøve valgte `meta/muse-ember-1.1:free` (#67), Heidi testet «Få forslag» i produksjon, og kjerneflyten ble klikket gjennom etter #65 ([leveransekontrollen](../../docs/tester/leveransekontroll.md#sluttkontroll-13-desember-2026-37)).

## Hva fungerte mindre bra

- **Tempoet økte mot slutten.** Byggingen tok elleve dager. 3.12. alene har 75 commits, og fire agentøkter jobbet samtidig. Det ga flettekonflikter i `sprint-status.yaml`, like loggnumre og store commits der en agent bygget en hel story i én økt.
- **Scope vokste før SM-3 var nådd.** Både bildet (FR-27) og Meldinger (FR-28/29) kom fra produkteierens egne tester og var godt begrunnet. Men README-testen, som sensor vekter direkte, ble gjort først 8.12., og første runde viste at README var for vanskelig for en nybegynner.
- **Arbeidet er lite synlig fordelt i git.** Sensorveiledningen sier at ujevn commit-statistikk alene ikke gir trekk, men refleksjonsrapporten bør forklare hvem som gjorde hva, også det som ikke synes i git.
- **Lite menneskelig review på GitHub, og store commits.** Se eget avsnitt under.
- **Noen tiltak ble fulgt opp sent:** T-9 (føre R4 og R8 i `deferred-work.md`) ble gjort 6.12. (#41), og T-7 (sjekk av Vercel-bunten) først i sluttkontrollen 13.12. T-7 er bare kontrollert indirekte: funksjonen er 33,59 MB, mindre enn Playwright alene (116 MB), så dev-gruppen kan ikke være med.
- **Den eksterne KI-tjenesten var en skjult risiko.** Røyktesten etter publisering sjekker at appen svarer, ikke at KI-forslagene kommer fra OpenRouter. Derfor ble det først oppdaget i den delvise sluttkontrollen 12.12. at produksjonen brukte mock. Gratismodellen mistet leverandøren sin uten varsel. Standardinnstillingen i OpenRouter tillot dessuten leverandører som lagrer og trener på teksten, helt til #67 krevde `provider.data_collection: "deny"`. Heidi kontrollerte 14.12. at alle personverninnstillingene i OpenRouter-kontoen er slått av (#70, #71).
- **Testdata i produksjon måtte ryddes for hånd.** Klikktestene 12. og 13.12. og NVDA-testen la igjen en testkonto og tre testoppdrag. De ble slettet 14.12. med `app.admin slett-konto` og én sikret `DELETE` (AR-10, #69). Under oppryddingen havnet tilkoblingsadressen til databasen i den lokale terminalhistorikken. Den ble fjernet, og den kom aldri i repoet.

## Review på GitHub og store commits

**Hva som skjedde.** PR #1–#42 ble flettet uten menneskelig review eller kommentar på GitHub. Kodegjennomgangen ble gjort med KI-linser i BMAD (adversarial, edge-case og verification-gap) og står i triage-loggen i hver spec, men ingen i gruppen godkjente endringene på GitHub før fletting. Samtidig ble noen commits svært store. Story 7.1 er én commit på 2 313 innsatte linjer, og det er store enkeltcommits også i 4.2–4.5, 5.1 og 7.2. De to største commitene i historikken, BMAD-oppsettet (24 344 linjer) og Codex-integrasjonen (22 878 linjer), er rammeverksfiler og ikke appkode.

**Hva som ble endret.** 6. desember la Jenny synlige review-kommentarer på Heidis PR-er [#24](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/24#issuecomment-7466741845), [#33](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/33#issuecomment-7466735011) og [#34](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/34#issuecomment-7466727547). Kommentaren på #34 førte til issue #49 og retting i [#50](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/50). Fra PR #43 er review på GitHub tatt i bruk. Heidi godkjente ti PR-er før fletting: [#43](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/43) (først med forespurte endringer), [#44](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/44), [#45](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/45), [#46](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/46), [#47](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/47), [#48](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/48), [#50](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/50), [#58](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/58), [#60](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/60) og [#63](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/63).

**Det som fortsatt ikke er godt nok.** Ni PR-er etter #42 ble flettet uten review: [#51](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/51), [#53](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/53), [#54](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/54), [#55](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/55), [#56](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/56), [#57](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/57), [#59](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/59), [#61](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/61) og [#62](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/62), i tillegg til [#42](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/42). De fleste gjelder dokumentasjon og testprotokoller, men #51 endret utseendet på hele appen. Regelen om review ble altså innført sent og ikke fulgt for alle PR-er.

Etter 12.12. ble også alle de åtte siste PR-ene flettet uten review på GitHub: Jennys [#64](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/64), [#65](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/65) og [#66](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/66), og Heidis [#67](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/67)–[#71](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/pull/71). Heidi gikk gjennom Jennys tre med Claude før fletting, med prøvefletting, grønn CI og sammenligningen av syntakstreet for #65, men la ingen review på GitHub. Heidis egne PR-er ble flettet uten at noen andre i gruppen godkjente dem. Til sammen ble 10 PR-er godkjent på GitHub, og 17 etter #42 ble flettet uten.

**Hva vi lærte.**

- Review med KI-linser fant ekte feil, men erstatter ikke at et annet gruppemedlem leser og godkjenner endringen. Godkjenningen på GitHub er også det synlige beviset på at gruppen samarbeidet om koden.
- Små commits må bestilles. En agent som bygger en hel story alene, lager én stor commit (L1). Der stegene ble styrt ett og ett (5.2, 6.1, 6.3), ble commitene små.
- Review bør være en del av Definition of Done fra første story, og gjelde alle PR-er, også dokumentasjon.

## Lærdommer

| # | Lærdom | Bevis |
|---|---|---|
| L1 | En agent som bygger en hel story alene, committer i store klumper. Be om én commit per oppgave i specen, og sjekk `git log --stat` før PR | Epic 2–4 S6; Epic 5–7 S5 |
| L2 | SQLite og Postgres oppfører seg ulikt ved samtidighet. Test mot den databasen som kjører i produksjon | Epic 2–4 R3, R4, P3 |
| L3 | En spec for en story som endrer en tidligere storys flyt, bør liste den storyens regler. Ellers forsvinner de når specene blir kortere | Epic 1 T-6; Epic 2–4 S7 |
| L4 | Mål det kravet faktisk sier. Brukertesten målte hele runden, ikke tiden SM-4 ber om | T6 |
| L5 | Det sensor vekter tyngst (README-testen, synlig review), bør gjøres før nye funksjoner | SM-C2; Epic 5–7 P3 |
| L6 | Parallelle agenter trenger hver sin worktree og én eier av sprint-status | Epic 5–7 S6 |
| L7 | Et annet gruppemedlem bør godkjenne hver PR på GitHub før fletting, fra første story og også for dokumentasjon. KI-review i specen erstatter ikke det | [Review på GitHub og store commits](#review-på-github-og-store-commits) |
| L8 | En ekstern gratistjeneste kan endre seg uten varsel. Røyktesten etter publisering bør prøve den ekte integrasjonen, ikke bare at siden svarer | Leveransekontrollen 12. og 13.12.; #67 |
| L9 | Personvernvalg i eksterne API-er må settes eksplisitt i koden og kontrolleres i kontoen. Standardverdien tillot leverandører som trener på teksten | #67, #70, #71 |
| L10 | Planlegg testdata i produksjon med sletting fra starten, og hold tilkoblingsadresser til produksjon i én git-ignorert fil som slettes etterpå, ikke i terminalen | #69; leveransekontrollen 14.12. |

## Gjenstår før fristen

Sluttkontrollen (#37) er gjort og lukket 14.12. Jenny tok delene som ikke krever tilgang 12.12., og Heidi tok resten 13. og 14.12., se [leveransekontrollen](../../docs/tester/leveransekontroll.md#produksjon-og-sluttkontroll). T-7 og T-15 er satt til `done` i `sprint-status.yaml`. Igjen er:

- Frys `main`, lag taggen `innlevering-2026-12-15`, og før leveransens fulle Git-hash i leveransekontrollen. Gjenta da gitleaks og kontrollen av rotmappen på leveranserevisjonen.
- Jenny avgjør om kontoen hennes i produksjon skal beholdes. Hvis ikke, sletter hun den med «Slett konto».
- Valgfritt: prøv installasjonen av Git og uv etter den nye README-teksten på en ren maskin (oppfølging av #36).
- Valgfritt: bytt databasepassordet i Supabase, og oppdater da `DATABASE_URL` i Vercel og `MIGRATION_DATABASE_URL` i GitHub.

## Akseptanse

**accepted-with-open-items.** Kriteriene er suksessmålene i PRD-en (SM-1–SM-5) og sensorveiledningen. SM-1, SM-2 og SM-5 er oppfylt, SM-3 er oppfylt for oppstarten, og SM-4 er delvis påvist. Sluttkontrollen viste grønn CI og publisering, kjerneflyten klikket gjennom i produksjon, KI-forslag fra OpenRouter og slettede testdata. Produksjonen svarte med HTTP 200 da retroen ble oppdatert 14.12. Åpent er taggen, Jennys konto og installasjonen fra README på en ren maskin. Vurderingen er gjort av Heidi med Claude.

## Spørsmål til gruppen

Svarene hører hjemme i refleksjonsrapporten. Retroen gjetter ikke på dem:

1. Hvordan fordelte dere arbeidet, også det som ikke synes i git (testpersoner, manuelle tester, beslutninger som produkteier)?
2. Når stolte dere på KI-en, og når overstyrte dere den? Har dere et konkret eksempel der dere avviste et forslag og hadde rett?
3. Hva betydde det at én person styrte de fleste KI-øktene? Hva ville dere gjort annerledes med fire personer og fire agenter?
4. Var det riktig å legge til Meldinger 3.12.? Hva ville dere kuttet i stedet, om noe?
5. Hvilken del av BMAD ga mest verdi, og hvilken føltes som papirarbeid?
6. Hva tar dere med til neste prosjekt?
