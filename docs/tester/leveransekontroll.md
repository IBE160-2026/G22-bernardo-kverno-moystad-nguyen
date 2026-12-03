# Leveransekontroll for story 6.3

Kontrollen startet 3. desember 2026 fra `main` på `90deb4907070973e0c3f09ff91517edfe0e4d424`. Resultatene nedenfor gjelder denne revisjonen med mindre annet er oppgitt. Leveranserevisjonen fastsettes etter innfletting og endelig avgrensning av funksjonene.

## Oppstart fra README (NFR-1, NFR-2, SM-3)

I en ny Git-arbeidskopi på Windows (bygg 26300) med uv 0.12.13 og Python 3.12.14 opprettet `uv sync` miljøet. `uv run python -m app.seed` migrerte SQLite til 0009 og opprettet seks testbrukere og 15 eksempeloppdrag. Uvicorn svarte med HTTP 200 på innloggingssiden etter omtrent tre sekunder fra serverstart, via omdirigering fra forsiden.

Dette var en intern forhåndssjekk. En person utenfor gruppen skal følge README fra start på ren maskin eller i container. Mål hele runden fra første README-steg til appen starter og testpersonen har logget inn med eksempeldata. Før dato, operativsystem, forhåndsinstallert programvare, total tid og eventuelle hindringer her. Fristen i akseptansekriteriet er 15 minutter uten hjelp. Kjør på nytt etter betydelige rettelser.

## Git-historikk og repo (NFR-3)

[Gitleaks-jobben i CI](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/actions/runs/47171216858/job/144484968837) brukte v8.30.1 og repoets `.gitleaks.toml`. Loggen viser 388 skannede commits og «no leaks found». `git ls-files` viste ingen sporet `.env`, `.venv/`, `node_modules/`, byggmapper eller sikkerhetskopier med endelsene `.bak`, `.old` og `.orig`. Rotfilene var dokumentasjon, konfigurasjon eller filer for oppstart og pakking. Gjenta på leveranserevisjonen.

## Databaseskjema (NFR-9)

Gjennomgangen omfatter Alembic 0001–0010 og modellene for identitet, oppdrag, meldinger og KI.

| Tabell | Opplysninger og formål |
|---|---|
| `bruker` | Navn, e-post, passord-hash, telefon, postnummer, fødselsdato og valgfri «Om meg». Bruker-ID og opprettelses- og slettetidspunkt støtter konto og referanser. |
| `sesjon`, `innloggingsforsok` | Sesjonsnøkkel, bruker-ID og tidspunkt for levetid. Mislykkede forsøk registreres med e-post og tidspunkt for innloggingssperren. |
| `oppdrag`, `oppdragsbilde` | Opplysninger brukeren legger inn, inkludert bilde, bildetekst og postnummer. Miniatyr og mål brukes ved visning. ID-er, status, versjon, skjemanøkkel og tidspunkt støtter oppdragsflyten. |
| `interesse`, `tidligere_hjelper`, `tilbakemelding` | Eventuell interessemelding, vurdering og kommentar. Koblinger, årsak og tidspunkt støtter historikk, tilgang og statusoverganger. |
| `samtale`, `melding` | Meldingstekst (høyst 1 000 tegn) som partene selv skriver (FR-28). Oppdrag-ID, hjelper-ID, avsender-ID og tidspunkt knytter meldingen til samtalen. `giver_lest_til` og `hjelper_lest_til` er ID-en til siste leste melding for hver part, og er den eneste lagringen av hva brukeren har sett (FR-29). Skjemanøkkelen hindrer doble meldinger. |
| `ki_bruk` | Bruker-ID og tidspunkt for kvotetelling. Beskrivelsen som sendes til OpenRouter, og svaret lagres ikke (FR-24, story 5.2). |
| `postnummer`, `alembic_version` | Offentlig postnummerregister og teknisk migreringsstatus. |

Skjemaet har ingen adressekolonne. Frie brukerfelt kan inneholde opplysninger brukeren selv skriver inn. Testen `tests/oppdrag/test_bilde.py::test_nytt_med_bilde_lagres_snudd_uten_metadata_og_vises` kontrollerer at bilde behandles og lagres uten metadata. Epic 7 er levert, og migreringen 0010 for samtaler, meldinger og lest-status er tatt med i tabellen. Samtalene til en bruker slettes med alle meldingene når kontoen slettes (FR-4). Alle tabellene stemmer med opplysningene NFR-9 lister i PRD v1.5.

## Produktregler (SM-1, SM-2)

Testene kan kjøres med `uv run pytest`. R12 har også en nettlesertest som kjøres med `uv run pytest -m e2e` etter Chromium-oppsettet i README. [CI på utgangsrevisjonen](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/actions/runs/47171216858) var grønn for SQLite, Postgres og Playwright.

| Regel | Eksempler på automatisert dekning |
|---|---|
| R1 · FR-3 | `tests/core/test_tilgang.py::test_get_uten_innlogging_gir_303_med_neste`, `test_post_uten_innlogging_gir_401_uten_endring` |
| R2 · FR-12 | `tests/oppdrag/test_interesse_regler.py::test_eget_oppdrag_gir_konflikt` |
| R3 · FR-8, FR-12, FR-13, FR-15 | `tests/oppdrag/test_interesse_regler.py::test_finnes_fra_for_gir_konflikt_og_beholder_forste`, `test_ikke_apen_gir_finnes_ikke`, `test_passert_gir_tidspunktet_er_passert`, `test_trekk_etter_tidspunktet_beholder_interessen` |
| R4 · FR-6, FR-7 | `tests/oppdrag/test_redigere_regler.py::test_hent_eget_oppdrag_finnes_ikke_og_andres`, `test_hent_eget_oppdrag_feil_status_gir_konflikt`, `test_hent_eget_oppdrag_hjelper_valgt_kan_avbrytes` |
| R5 · FR-15 | `tests/oppdrag/test_velge_regler.py::test_velg_hjelper_for_andre_enn_eieren_gir_finnesikke`, `test_andre_valg_gir_konflikt_og_forste_hjelper_star`, `test_ikke_apen_gir_konflikt` |
| R6 · FR-17 | `tests/oppdrag/test_fjerne_og_trekke_seg.py::test_nora_fjerner_jonas`, `test_jonas_trekker_seg` |
| R7 · FR-19, avvik i PRD §9.2 | `tests/oppdrag/test_utfort_regler.py::test_grensene_for_eier_og_hjelper`, `test_ikke_part_gir_finnes_ikke` |
| R8 · FR-20 | `tests/oppdrag/test_tilbakemelding.py::test_avvist_status_eller_part`, `test_skjemaet_og_en_rad_per_part` |
| R9 · FR-9, FR-14, FR-18, FR-21 | `tests/oppdrag/test_oversikt.py::test_annen_status_gir_samme_404_for_andre`, `tests/profil/test_profil.py::test_andres_profil` |
| R10 · FR-16 | `tests/oppdrag/test_velge_regler.py::test_telefon_for_motpart_til_begge_partene`, `test_telefon_for_motpart_gir_none_for_andre_apen_og_avbrutt` |
| R11 · FR-1 | `tests/identity/test_registrering_regler.py::test_fyller_18_i_dag_godtas`, `test_fyller_18_i_morgen_avvises` |
| R12 · FR-23, FR-24, FR-25 | `tests/oppdrag/test_forslag.py::test_leverandor_far_bare_beskrivelsen_og_fragmentet_escaper`, `tests/e2e/test_ki.py::test_forslag_brukes_per_felt_og_erstattes`, og for OpenRouter `tests/ki/test_openrouter.py` (nyttelast, frist, feilsvar og at tekst og nøkkel ikke logges). Modellprøven med fem tekster står i [FR-24-openrouter-modellprove.md](FR-24-openrouter-modellprove.md). |
| R13 · FR-4 | `tests/profil/test_slette_konto.py::test_annen_bruker`, `test_riktig_passord_utforer_fr4` |
| Tillegg · FR-28, FR-29 (ingen regel i briefen) | `tests/oppdrag/test_meldinger_regler.py::test_meld_interesse_lager_samtale_med_meldingen_som_forste_melding`, `tests/oppdrag/test_meldinger.py::test_andre_far_404_pa_get_og_post`, `test_avbrutt_kan_leses_men_ikke_skrives`, `test_a_apne_samtalen_gir_ny_og_nullstiller_tallet` |

Den lokale arbeidskopien for 6.3 ga 1941 bestått etter at testen for hele migreringskjeden ble lagt til. Én test for låsing i Postgres ble hoppet over lokalt, og 366 nettlesertester var valgt bort i standardkjøringen. PostgreSQL-kjøringen i CI gjelder utgangsrevisjonen.

## Produksjon og sluttkontroll

En GET mot forsiden 3. desember ga HTTP 200 på innloggingssiden etter omdirigering. Tilstanden til Supabase er ennå ikke bekreftet for innleveringen. Før innlevering registreres leveransens fulle Git-hash, testresultater på `main`, gitleaks, produksjonskontroll og bekreftelse på at Supabase er aktiv. README, PRD v1.5 (§6.1 og endringsloggen) og epics ble avstemt 3. desember mot leveransen med Epic 7 og story 5.2, uten kutt. Kontroller på nytt hvis noe endres før innlevering, og sjekk også om «Få forslag» i produksjon viser teksten for mock eller for ekstern KI-tjeneste, slik at README beskriver riktig modus.
