# Utsatt arbeid

- source_spec: `_bmad-output/implementation-artifacts/spec-1-1-skjelett-lokalt-og-ci.md`
  summary: Origin-sjekken i `app/core/csrf.py` sammenligner bare `netloc` i `Origin` med `Host`, uten hensyn til proxy, skjema (http/https) eller standardport.
  evidence: maybe-false, medium hvis sant. Avgjøres i story 1.3: send innloggingsskjemaet i produksjon på Vercel og se om POST godtas. Avvises den med 403, må sjekken bruke den offentlige verten (f.eks. `X-Forwarded-Host`) eller normalisere standardport.
  resolution: Løst 2026-11-24 (story 1.3). Funnet var falskt. Røyktesten i produksjon sendte innloggingsskjemaet med `Origin` og fikk 422 («Feil e-post eller passord.»), ikke 403. Vercel sender den offentlige verten i `Host`, så sjekken trenger ingen endring.

- source_spec: `_bmad-output/implementation-artifacts/spec-1-1-skjelett-lokalt-og-ci.md`
  summary: `core/postnummer.finnes()` og `poststed()` leser `data/postnumre.tsv` ved kjøring, mens fremmednøkkelen sjekker tabellen `postnummer` som migreringen lastet.
  evidence: maybe-false, medium hvis sant. De er like så lenge TSV-fila og migrering 0001 er uendret. Avgjøres i story 1.3: sjekk at `data/` følger med i Vercel-funksjonen (ellers `FileNotFoundError`), og vurder å lese fra tabellen eller fra `postnumre.json` i stedet.
  resolution: Løst 2026-11-24 (story 1.3). `lag_app()` laster nå registeret ved oppstart, så en manglende fil stopper appen i stedet for å gi feil senere (testet i `tests/core/test_postnummer.py`). `data/` følger med i Vercel-funksjonen: publiseringen startet og røyktesten var grønn.

- source_spec: `_bmad-output/implementation-artifacts/spec-1-4-registrere-konto.md`
  summary: `app/core/static/js/poststed.js` (poststed ved postnummerfeltet) kjøres ikke av noen automatisk test. Uten test merkes det ikke om skriptet slutter å fylle inn eller tømme poststedet, eller om sjekken av utdaterte svar forsvinner.
  evidence: Funnet i reviewen av story 1.4 (V3 og B8). Repoet har ingen JS- eller nettlesertester ennå, og pytest sjekker bare HTML-en og at filene svarer 200. Tas i story 1.5 (Playwright): skriv `5006`, forvent «Bergen», skriv `57`, forvent tomt.
  resolution: Delvis løst 2026-11-25 (story 1.5). `tests/e2e/test_klientatferd.py::test_poststed_vises_ved_gyldig_postnummer` skriver `5006` og forventer «Bergen», og så `57` og forventer tomt. Sjekken av utdaterte svar (feltet endres mens `postnumre.json` hentes) har fortsatt ingen test.

- source_spec: `_bmad-output/implementation-artifacts/spec-1-5-automatisk-test-uu.md`
  summary: Bare `APP_ENV` hindrer at den offentlige ruta `POST /_test/tilstand` (som tømmer `bruker` med `seed=1`) og standardnøkkelen kommer i produksjon. Settes `APP_ENV=test` ved en feil i Vercel, starter appen med ruta mot Supabase.
  evidence: Funnet i reviewen av story 1.5 (B5). Feilkonfigureringen fantes fra før: med `APP_ENV=local` starter appen også med standardnøkkelen. Story 1.5 gjør skaden større. Røyktesten oppdager det etter publisering (GET gir 405, ikke 404, og nå testet), men ruta er åpen til noen ruller tilbake. Mulig retting: `Settings` nekter `test` og `local` når `VERCEL` er satt, med en test. Severity medium.
  resolution: Løst 2026-11-26 (T-1-herdingen etter retro Epic 1, `spec-t-1-herding-epic-1.md`). `Settings` har feltet `vercel` (miljøvariabelen `VERCEL`, som Vercel setter ved bygging og kjøring). Er det satt og `APP_ENV` ikke er `production`, stopper oppstarten med `KonfigFeil` og en melding som nevner `APP_ENV` og `VERCEL`. Testet i `tests/core/test_config.py::test_vercel_uten_produksjon_stopper` (local og test) og `test_vercel_i_produksjon_godtas`.

- source_spec: `_bmad-output/implementation-artifacts/spec-t-1-herding-epic-1.md`
  summary: Ref-vakten på jobben `deploy` (`if: github.ref == 'refs/heads/main'`) hindrer bare publisering fra en annen branch ved et uhell. Den som kan pushe, kan endre `deploy.yml` på sin branch og starte den med `workflow_dispatch`, og jobben får da `MIGRATION_DATABASE_URL` og `VERCEL_TOKEN`.
  evidence: Funnet i reviewen av T-1 (Blind Hunter). `workflow_dispatch` kjører workflow-fila fra den valgte branchen, og repo-hemmeligheter er tilgjengelige for alle brancher. Fantes før T-1. Ekte vern er et GitHub Environment `production` som bare tillater `main`, med hemmelighetene flyttet dit. Det krever en innstilling i GitHub (admin), som ingen i gruppen har (AR-7). Severity medium, lav sannsynlighet (bare gruppemedlemmer kan pushe).
  resolution: Bevisst utsatt 2026-12-06 (#41). Krever admin i organisasjonen IBE160-2026, som gruppen ikke har. Risikoen er lav fordi bare gruppemedlemmene kan pushe. Står her som kjent risiko.

- source_spec: `_bmad-output/implementation-artifacts/spec-2-1-legge-ut-oppdrag.md`
  summary: `endre_status(..., ikke_passert=True)` gir `Konflikt` («Oppdraget er endret. Last siden på nytt.») også når tidspunktet bare er passert. Brukeren får da en melding som ikke hjelper.
  evidence: Funnet i reviewen av 2.1 (BH). Ingen rute bruker `ikke_passert` ennå. Tas når Epic 3 (3.1 melde interesse, 3.3 velge hjelper) første gang kaller den: skill passert fra endret (egen melding etter FR-8/EXPERIENCE). Severity medium når den tas i bruk.
  resolution: Løst 2026-12-01 (story 3.1). Lesingen etter 0 rader ligger i `_avvis` i `app/oppdrag/service.py`, som både `endre_status`, `meld_interesse` og `trekk_interesse` bruker. Er status `apen` og tidspunktet passert, gir den `Konflikt` med «Tidspunktet er passert.» (feilmeldingen `passert` i `core/kvittering.py`), uten «Last siden på nytt». Testet i `tests/oppdrag/test_status.py::test_passert_tidspunkt_gir_konflikt` og i testene for interesse.

- source_spec: `_bmad-output/implementation-artifacts/spec-2-1-legge-ut-oppdrag.md`
  summary: `bytt_ut_eksempeloppdrag` i `app/seed.py` sletter testbrukernes oppdrag med en vanlig `DELETE`. Når `interesse` (Epic 3) får fremmednøkkel til `oppdrag`, feiler `python -m app.seed` nummer to med FK-feil.
  evidence: Funnet i reviewen av 2.1 (BH), og nevnt av spec-forfatteren. Ingen barnetabell finnes nå. Tas i story 3.1: slett barneradene til testbrukernes oppdrag først. README bør også si tydelig at oppdrag som er laget for hånd på testkontoene, forsvinner.
  resolution: Løst 2026-12-01 (story 3.1). `bytt_ut_eksempeloppdrag` sletter `interesse` for testbrukernes oppdrag før bildene og oppdragene. README sier at oppdrag og interesser laget for hånd på testkontoene forsvinner ved ny seed. Testet i `tests/test_seed_og_admin.py` (seed to ganger med interesser, og andre brukeres oppdrag og interesser røres ikke).

- source_spec: `_bmad-output/implementation-artifacts/spec-2-5-redigere-og-avbryte.md`
  summary: Detaljsiden ruller vannrett ved 320 px når rotstørrelsen er 200 % (366 px > 320 px), også før dialogen åpnes.
  evidence: Funnet i 2.5 under testen av dialogen ved 200 % tekst, reprodusert i story 6.1.
  resolution: Løst for 200 % CSS-rotstørrelse 2026-12-03. Logo, kategorimerke og kvittering kan bryte lange ord. Detaljsiden med og uten bilde og tilbakemeldingsskjemaet målte 320 px også med økt tekstavstand. Full flyt med 200 % nettleserzoom, 200 % skjermskalering i Windows og liggende Android-telefon med skjermtastatur ble bestått manuelt 2026-12-03 ([T4](../../docs/tester/T4-bredder-og-zoom.md)).

- source_spec: `_bmad-output/implementation-artifacts/spec-6-1-manuelle-tester-av-universell-utforming.md`
  summary: Full tastaturgjennomgang, skjermleseropplesning og visuelle kontrast- og tilstandskontroller gjenstår.
  evidence: Åpne kontrollpunkter i [T2](../../docs/tester/T2-tastatur.md), [T3](../../docs/tester/T3-skjermleser.md) og [T5](../../docs/tester/T5-kontrast-og-farge.md).
  resolution: Løst 2026-12-03. Heidi gjennomførte T2 med bare tastatur, T3 med NVDA i Chrome på Windows og T5 med Windows' kontrasttema. Alle besto, og det ble ikke funnet feil. Kontrasten for valgt stjerne (5,39 / 6,36:1) og for fokus i toppmenyen (5,09:1) er regnet ut fra CSS og ført i T5.

- source_spec: `_bmad-output/implementation-artifacts/spec-2-6-utlopt-innlogging.md`
  summary: CSRF-cookien har ingen `Max-Age`, så etter at nettleseren har vært lukket, gir en innsending 403 før AD-7 slår inn, og det utfylte innholdet går tapt.
  evidence: Funnet ved planleggingen av 2.6. AD-7 beskytter bare mot utløpt sesjon, ikke mot manglende CSRF-cookie. Retten er en `Max-Age` på CSRF-cookien som er lengre enn sesjonen (7 dager, FR-2). Det er utenfor 2.6.
  resolution: Løst 2026-12-06 (#38). CSRF-cookien har fått `Max-Age` på 30 dager (`CSRF_SEKUNDER` i `app/core/csrf.py`), lengre enn sesjonen på 7 dager. Testen `test_csrf_cookie_varer_lenger_enn_sesjonen` sjekker dette.

- source_spec: `_bmad-output/implementation-artifacts/spec-2-6-utlopt-innlogging.md`
  summary: 401-siden og den gjenoppbygde kroppen i `SesjonMellomvare` beholder bare siste verdi per feltnavn og ingen filer, så et skjema med gjentatte feltnavn (avkrysningsgruppe, flervalg) mister verdier etter innlogging på 401-siden.
  evidence: Funnet i reviewen av 2.6. Ingen skjema i dag har gjentatte navn, og 401-siden har aldri filfelt, så ingenting går tapt nå. Skjemaene i Epic 4 (profil) og Epic 5 (KI) må enten unngå gjentatte navn eller få mellomvaren over på `form.multi_items()`.
  resolution: Avklart 2026-12-06 (#41). Ingen skjema har gjentatte feltnavn etter Epic 4, 5 og 7 (spec 4.4 krever det eksplisitt, og eneste avkrysningsboks, `fjern_bilde`, har unikt navn). `SesjonMellomvare` bruker fortsatt `skjema.items()`, så begrensningen gjelder hvis et nytt skjema får gjentatte navn.
- source_spec: `_bmad-output/implementation-artifacts/spec-3-1-melde-og-trekke-interesse.md`
  summary: Sletting av egne åpne oppdrag ved sletting av konto (story 4.5, FR-4) må slette `interesse`-radene til oppdragene først, ellers feiler den på fremmednøkkelen.
  evidence: Funnet i reviewen av 3.1 (BH, #14). `interesse.oppdrag_id` har fremmednøkkel uten `ON DELETE CASCADE` (AD-2), som `oppdragsbilde`. Seed løser det samme i `bytt_ut_eksempeloppdrag`. Gjelder også `tidligere_hjelper` fra 3.4. Severity medium.
  resolution: Løst 2026-12-03 (story 4.5). `behandle_slettet_konto` i `app/oppdrag/service.py` sletter `oppdragsbilde`, `interesse` og `tidligere_hjelper` for brukerens egne Åpne og Avbrutte oppdrag eksplisitt før oppdragene, etter en betinget `UPDATE` av `versjon` (AD-2). Testet i `tests/profil/test_slette_konto.py::test_riktig_passord_utforer_fr4` (side og admin), som bygger alle radene i FR-4-tabellen og sjekker at barneradene er borte.
- source_spec: `_bmad-output/implementation-artifacts/spec-3-4-fjerne-hjelper-eller-trekke-seg.md`
  summary: `hjelper_med` tar med oppdrag der nyeste rad i `tidligere_hjelper` har `arsak='slettet'`, og `situasjon_hjelper` gir da `ValueError` (500 for hele hjelper-fanen). Filtrer `slettet` bort i underspørringen for hjelper-fanen når FR-4 begynner å skrive den (story 4.5).
  evidence: Funnet i reviewen av 3.4 (EC, BH). Ingen kode skriver `slettet` før Epic 4, og en slettet bruker ser aldri fanen, men spørringen hindrer det ikke. Severity medium når 4.5 kommer.
  resolution: Løst 2026-12-03 (story 4.5). `_nyeste_arsak(bruker_id)` filtrerer bort `arsak='slettet'` når den brukes for hjelper-fanen, mens «Hjelperen trakk seg» hos oppdragsgiveren fortsatt ser `slettet`. Testet i `tests/profil/test_slette_konto.py::test_hjelper_med_for_gravsteinen_gir_ingen_feil` og `test_tidligere_hjelper_slettet_for_kari_som_trakk_seg`.
- source_spec: `_bmad-output/implementation-artifacts/spec-3-4-fjerne-hjelper-eller-trekke-seg.md`
  summary: Ingen migrering har test av `downgrade()` (upgrade head → downgrade forrige → upgrade head).
  evidence: Funnet i reviewen av 3.4 (VG). AD-13 bygger trygg tilbakerulling på at migreringer bare legger til, ikke på `downgrade()`, men en feil i `downgrade()` oppdages først når noen kjører den. Bør tas for alle migreringer samlet (for eksempel i 6.3). Severity low.
  resolution: Løst 2026-12-03 (story 6.3). `tests/core/test_migrering.py::test_hele_migreringskjeden_kan_rulles_tilbake_og_kjores_pa_nytt` kjører `downgrade base` og `upgrade head` for hele kjeden og sjekker at skjemaet stemmer med modellene etterpå. Dokumentert i `docs/tester/leveransekontroll.md`.
- source_spec: `_bmad-output/implementation-artifacts/spec-4-5-slette-egen-konto.md`
  summary: Slettes en testkonto som eier utførte oppdrag i seed (for eksempel Kari eller Sofie), og `python -m app.seed` kjøres på nytt, blir gravsteinens utførte oppdrag stående ved siden av de nye kopiene. Hjelperen får da dobbelt opp i profil og «Mine oppdrag».
  evidence: Funnet i planleggingen av 4.5. `bytt_ut_eksempeloppdrag` finner testbrukerne på e-post, og gravsteinen har ikke lenger e-post. `seed=1` i T1 tømmer alle tabellene og påvirkes ikke. Mulig retting: la `bytt_ut_eksempeloppdrag` også slette oppdrag som en gravstein eier, når tittelen står i `EKSEMPELOPPDRAG`. Severity low.
  resolution: Løst 2026-12-06 (#40). `bytt_ut_eksempeloppdrag` sletter nå også oppdrag som en gravstein eier, når tittelen står i `EKSEMPELOPPDRAG`. Testet i `tests/test_seed_og_admin.py::test_ny_seed_etter_slettet_testkonto_gir_ikke_doble_oppdrag`.

- source_spec: `_bmad-output/implementation-artifacts/spec-6-1-manuelle-tester-av-universell-utforming.md`
  summary: Forstørring av bare tekst gjennom operativsystemet (største skriftstørrelse på Android, eller «Tekststørrelse» i Windows) er ikke prøvd manuelt. T4 brukte skjermskalering i Windows, og forstørring av bare tekst er emulert med 200 % CSS-rotstørrelse.
  evidence: Funnet i reviewen av 6.1 (Edge Case Hunter), medium og ikke verifisert. Det avgjøres med fem minutter på Android-telefonen med største skriftstørrelse gjennom UJ-1 og UJ-2, gjerne i økten for T6 (story 6.2). Resultatet føres i T4. I samme økt kan NVDAs ordlyd for treffantallet, feiloppsummeringen og en kvittering skrives ned ordrett i T3.
  resolution: Bevisst utsatt 2026-12-06 (#41). Ble ikke tatt i økten for T6. 200 % CSS-rotstørrelse i T4 dekker samme risiko (tekst som flyter over), så det tas bare hvis det blir tid før fristen.

- source_spec: `_bmad-output/implementation-artifacts/spec-7-1-samtale-om-et-oppdrag-og-fanen-meldinger.md`
  summary: Korte tilleggsrunder med T2 (tastatur) og T3 (skjermleser) for «Meldinger» og samtalen er ikke lagt inn i protokollene i `docs/tester/`. Gjelder fokus etter «Send», at «Skriv en melding» hopper til feltet, og `aria-describedby` på radene.
  evidence: Funnet i reviewen av 7.1 (Blind Hunter), medium. Står i Definition of Done for Epic 7 og som åpent punkt i `.logs/heidi/issues.md`. Kjøres manuelt én gang for begge storyene, etter 7.2 (eller etter 7.1 hvis 7.2 kuttes).
  resolution: Løst 2026-12-03. Heidi kjørte tilleggsrundene for T2 og T3 etter 7.2, og alt fungerte. Ført i [T2](../../docs/tester/T2-tastatur.md) og [T3](../../docs/tester/T3-skjermleser.md).

- source_spec: `_bmad-output/implementation-artifacts/epic-2-3-4-retro-2026-12-03.md`
  summary: R4. Kappløp mellom `velg_hjelper` eller `meld_interesse` og sletting av konto. Sluttsjekken `igjen` i `behandle_slettet_konto` ser bare committede skrivinger, så en gravstein kan bli stående som valgt hjelper.
  evidence: Funnet i retrospektiven for Epic 2–4 (A, E). Merkes bare på Postgres, fordi SQLite serialiserer alt. Samme løsning som R3 (lås raden), men sjeldnere og ikke skadelig for personvernet. Ført her 2026-12-06 etter T-9 (#41). Severity low.
  resolution: Bevisst utsatt 2026-12-06 (#41). Lite sannsynlig med dagens bruk, og ingen personopplysninger lekker.

- source_spec: `_bmad-output/implementation-artifacts/epic-2-3-4-retro-2026-12-03.md`
  summary: R8. Ingen forklaring når tilbakemelding er umulig fordi motparten har slettet kontoen. Skjemaet og merket forsvinner uten tekst.
  evidence: Funnet i retrospektiven for Epic 2–4 (A). Skulle tas i 6.2 hvis brukertesten viste forvirring. T6 nevner ikke dette. Retten krever tekst i EXPERIENCE.md. Ført her 2026-12-06 etter T-9 (#41). Severity low.
  resolution: Bevisst utsatt 2026-12-06 (#41). Brukertesten (T6) tok det ikke opp, og retten krever ny tekst i EXPERIENCE.md.
