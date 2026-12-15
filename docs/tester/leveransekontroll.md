# Leveransekontroll for story 6.3

Kontrollen startet 3. desember 2026 fra `main` på `90deb4907070973e0c3f09ff91517edfe0e4d424`. Resultatene nedenfor gjelder denne revisjonen med mindre annet er oppgitt. Leveranserevisjonen fastsettes etter innfletting og endelig avgrensning av funksjonene.

## Oppstart fra README (NFR-1, NFR-2, SM-3)

I en ny Git-arbeidskopi på Windows (bygg 26300) med uv 0.12.13 og Python 3.12.14 opprettet `uv sync` miljøet. `uv run python -m app.seed` migrerte SQLite til 0009 og opprettet seks testbrukere og 15 eksempeloppdrag. Uvicorn svarte med HTTP 200 på innloggingssiden etter omtrent tre sekunder fra serverstart, via omdirigering fra forsiden. Forhåndssjekken ble gjort før Epic 7, story 5.2 og endringene i README i story 6.3, og den uavhengige README-testen på `main` erstatter den.

Dette var en intern forhåndssjekk. En person utenfor gruppen skal følge README fra start på ren maskin eller i container. Mål hele runden fra første README-steg til appen starter og testpersonen har logget inn med eksempeldata. Før dato, operativsystem, forhåndsinstallert programvare, total tid og eventuelle hindringer her. Fristen i akseptansekriteriet er 15 minutter uten hjelp. Kjør på nytt etter betydelige rettelser.

**Samlet status 12. desember 2026:** SM-3 er bekreftet i runde 2 under: testpersonen kom fra første README-steg til innlogget på 14 minutter, bare med README. Det som ikke er prøvd, er installasjonen av Git og uv etter den nye README-teksten på en helt ren maskin, fordi Git og uv var installert fra runde 1. Rundene står under, nyeste nederst.

**Runde 1, 8. desember 2026:** README-testen er gjort med en person utenfor gruppen, på Windows uten Git, uv eller Python fra før. Hun kom fram til oversikten som Ola på ca. 7 minutter, men trengte ChatGPT for å installere Git og uv. SM-3 var derfor ikke bekreftet etter runde 1. README er rettet i [#52](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/issues/52), og testen gjentas. Se [protokollen](readme-test-ekstern.md).

**Runde 2, 8. desember 2026:** Samme testperson kom fra første README-steg til innlogget som Ola på 14 minutter, bare med README og uten hindringer. Git og uv var installert fra runde 1, så installasjonen etter den nye README-teksten er ikke prøvd av en testperson. Se [protokollen](readme-test-ekstern.md).

**Status 6. desember 2026:** README-testen er ennå ikke sendt til en testperson utenfor gruppen, så SM-3 er ikke bekreftet ([#36](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/issues/36)). I stedet er det gjort en prøvekjøring med Claude Code (KI-assistent) på `main` (`91730b9`): fersk `git clone` i en tom Linux-container med uv 0.11.32 og Git, deretter de tre kommandoene i README § Start appen. `uv sync` og `uv run python -m app.seed` tok cirka 8 sekunder til sammen. Migreringen gikk til 0010, og seed lagde 6 testbrukere og 15 eksempeloppdrag. Forsiden sendte videre til `/logg-inn` (303), innlogging som Ola (`ola@eksempel.no`) lyktes, og oversikten viste fire oppdrag, som README sier. Ingen hindringer ble funnet. Prøvekjøringen er ikke uavhengig, brukte en eldre uv enn README oppgir og dekker ikke Windows eller macOS, så den erstatter ikke testen med en person utenfor gruppen.

## Git-historikk og repo (NFR-3)

[Gitleaks-jobben i CI](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/actions/runs/47171216858/job/144484968837) brukte v8.30.1 og repoets `.gitleaks.toml`. Loggen viser 388 skannede commits og «no leaks found». `git ls-files` viste ingen sporet `.env`, `.venv/`, `node_modules/`, byggmapper eller sikkerhetskopier med endelsene `.bak`, `.old` og `.orig`. Rotfilene var dokumentasjon, konfigurasjon eller filer for oppstart og pakking. Gjenta på leveranserevisjonen.

**PR #35 (story 6.3), 4. desember 2026:** [CI-kjøringen for PR-en](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/actions/runs/47222835119) på `8dd26041566edaa9c96abf3fa15f4d26d2f73667` (flettet med `main` som `pull/35/merge`) var grønn i alle fire jobbene. Gitleaks-jobben brukte samme konfigurasjon (v8.30.1 og `.gitleaks.toml`), skannet 420 commits og fant ingen lekkasjer («no leaks found»). `git ls-files` i rotmappa viste bare `.env.example`, `.gitattributes`, `.gitignore`, `.gitleaks.toml`, `.python-version`, `.vercelignore`, `AGENTS.md`, `CLAUDE.md`, `README.md`, `alembic.ini`, `main.py`, `pyproject.toml`, `uv.lock` og `vercel.json`. Lokale filer som `.env.local`, `.vercel/` og `nabolagshelten.db` er ignorert av `.gitignore` og ikke sporet. Kjøringen for den siste committen i PR-en og for `main` etter merge gjentas før innlevering.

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

Skjemaet har ingen adressekolonne. Frie brukerfelt kan inneholde opplysninger brukeren selv skriver inn. Testen `tests/oppdrag/test_bilde.py::test_nytt_med_bilde_lagres_snudd_uten_metadata_og_vises` kontrollerer at bilde behandles og lagres uten metadata. Epic 7 er levert, og migreringen 0010 for samtaler, meldinger og lest-status er tatt med i tabellen. Samtalene til en bruker slettes med alle meldingene når kontoen slettes (FR-4). Alle tabellene stemmer med opplysningene NFR-9 lister i PRD v1.5.3 (NFR-9 er ikke endret siden v1.5.1).

Tre forhold er ikke brudd på NFR-9, men noteres:

- **`innloggingsforsok`** lagrer e-posten fra hvert mislykkede forsøk, også når e-posten ikke tilhører en bruker. Det trengs for sperren i FR-2, slik at det ikke avsløres hvilke adresser som finnes. Rader eldre enn 15 minutter slettes ved neste innloggingsforsøk (`_rydd_gamle_forsok` i `app/identity/service.py`), og forsøkene for en e-post slettes ved vellykket innlogging, registrering, nytt passord og sletting av konto.
- **Fritekst og bilder** (tittel, beskrivelse, bildetekst, interessemelding, kommentar, «Om meg» og meldinger) kan inneholde stedsinformasjon, for eksempel en adresse eller et hus på bildet. Appen ber ikke om adresse og har ingen adressekolonne, men kan ikke hindre at brukeren skriver eller viser den. Bildene lagres uten metadata, så GPS-posisjon fra kameraet følger ikke med.
- **Plattformloggene hos Vercel** kan inneholde IP-adresser og forespørsler. Det styrer ikke appen. Appen logger selv verken beskrivelsesteksten som sendes til KI, svaret eller nøkkelen (AR-30).

**OpenRouter i produksjon:** produksjon bruker OpenRouter med den faste gratismodellen `meta/muse-ember-1.1:free` (beslutning av Heidi 4. desember 2026, PRD §9.2; modellen byttet 13. desember fordi gratisvarianten av `baidu/ernie-5.5-flash-preview:free` ikke lenger hadde leverandører). Bare beskrivelsesteksten sendes, og verken teksten eller svaret lagres i appen. `ki_bruk` lagrer bare bruker-ID og tidspunkt. Forespørselen krever leverandører som ikke lagrer eller trener på teksten (`provider.data_collection: "deny"`). Heidi kontrollerte 14. desember 2026 at innstillingene for OpenRouter-kontoen (Settings → Privacy) ikke tillater trening på teksten eller publisering av den. Alle innstillingene der er slått av. Ut over det styres OpenRouters og modelleverandørens behandling av teksten ikke av appen, og skjemaet sier ved knappen at teksten sendes til en ekstern KI-tjeneste (FR-23). Mock er standard lokalt og i testene.

**Migreringene kan rulles tilbake:** `tests/core/test_migrering.py::test_hele_migreringskjeden_kan_rulles_tilbake_og_kjores_pa_nytt` kjører `downgrade base` og `upgrade head` for hele kjeden 0001–0010 og sjekker at modellene og skjemaet stemmer etterpå. Det lukker det utsatte punktet om manglende test av `downgrade()` fra story 3.4.

## Produktregler (SM-1, SM-2)

Testene kan kjøres med `uv run pytest`. R12 har også en nettlesertest som kjøres med `uv run pytest -m e2e` etter Chromium-oppsettet i README. [CI på utgangsrevisjonen](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/actions/runs/47171216858) var grønn for SQLite, Postgres og Playwright.

NFR-5 krever at reglene håndheves på serveren. Hoveddekningen er derfor HTTP-tester som sender forespørsler direkte til rutene med testklienten, uten nettleser. Testene av regel-laget (`*_regler.py`), som kaller service-laget direkte, står som tillegg.

| Regel | HTTP-tester (hoveddekning) | Tillegg (regel-laget og nettleser) |
|---|---|---|
| R1 · FR-3 | `tests/core/test_tilgang.py::test_get_uten_innlogging_gir_303_med_neste`, `test_post_uten_innlogging_gir_401_uten_endring` | |
| R2 · FR-12 | `tests/oppdrag/test_interesse.py::test_eget_oppdrag_gir_konflikt` | `tests/oppdrag/test_interesse_regler.py::test_eget_oppdrag_gir_konflikt` |
| R3 · FR-8, FR-12, FR-13, FR-15 | `tests/oppdrag/test_interesse.py::test_to_ganger_gir_en_rad_og_konflikt`, `test_utgatt_gir_tidspunktet_er_passert` | `tests/oppdrag/test_interesse_regler.py::test_finnes_fra_for_gir_konflikt_og_beholder_forste`, `test_ikke_apen_gir_finnes_ikke`, `test_passert_gir_tidspunktet_er_passert`, `test_trekk_etter_tidspunktet_beholder_interessen` |
| R4 · FR-6, FR-7 | `tests/oppdrag/test_redigere.py::test_andres_oppdrag_gir_samme_404`, `tests/oppdrag/test_avbryte.py::test_andres_oppdrag_gir_samme_404` | `tests/oppdrag/test_redigere_regler.py::test_hent_eget_oppdrag_finnes_ikke_og_andres`, `test_hent_eget_oppdrag_feil_status_gir_konflikt`, `test_hent_eget_oppdrag_hjelper_valgt_kan_avbrytes` |
| R5 · FR-15 | `tests/oppdrag/test_velge.py::test_ikke_eier_gir_404`, `test_dobbeltklikk_eller_to_faner` | `tests/oppdrag/test_velge_regler.py::test_velg_hjelper_for_andre_enn_eieren_gir_finnesikke`, `test_andre_valg_gir_konflikt_og_forste_hjelper_star`, `test_ikke_apen_gir_konflikt` |
| R6 · FR-17 | `tests/oppdrag/test_fjerne_og_trekke_seg.py::test_nora_fjerner_jonas`, `test_jonas_trekker_seg` | |
| R7 · FR-19, avvik i PRD §9.2 | `tests/oppdrag/test_utfort.py::test_ikke_part_gir_404`, `test_for_tidlig_gir_konflikt` | `tests/oppdrag/test_utfort_regler.py::test_grensene_for_eier_og_hjelper`, `test_ikke_part_gir_finnes_ikke` |
| R8 · FR-20 | `tests/oppdrag/test_tilbakemelding.py::test_avvist_status_eller_part`, `test_skjemaet_og_en_rad_per_part` | |
| R9 · FR-9, FR-14, FR-18, FR-21 | `tests/oppdrag/test_interesserte.py::test_andre_ser_ingen_liste`, `tests/profil/test_profil.py::test_ar24_ingen_get_rute_viser_telefon_epost_eller_fodselsdato`, `tests/oppdrag/test_oversikt.py::test_annen_status_gir_samme_404_for_andre` | `tests/profil/test_profil.py::test_andres_profil` |
| R10 · FR-16 | `tests/profil/test_profil.py::test_fr16_telefonnummeret_bare_for_partene` | `tests/oppdrag/test_velge_regler.py::test_telefon_for_motpart_til_begge_partene`, `test_telefon_for_motpart_gir_none_for_andre_apen_og_avbrutt` |
| R11 · FR-1 | `tests/identity/test_registrering.py::test_grenseverdier_som_godtas`, `test_feil_i_ett_felt` (én dag under 18 år gir 422 og ingen bruker) | `tests/identity/test_registrering_regler.py::test_fyller_18_i_dag_godtas`, `test_fyller_18_i_morgen_avvises` |
| R12 · FR-23, FR-24, FR-25 | `tests/oppdrag/test_forslag.py::test_forslag_endrer_ikke_oppdrag` (en POST til forslagsruta lar antall rader i `oppdrag` og alle feltene i eksisterende oppdrag være uendret), `test_leverandor_far_bare_beskrivelsen_og_fragmentet_escaper` | `tests/e2e/test_ki.py::test_forslag_brukes_per_felt_og_erstattes`, og for OpenRouter `tests/ki/test_openrouter.py` (nyttelast, frist, feilsvar og at tekst og nøkkel ikke logges). Modellprøven med fem tekster står i [FR-24-openrouter-modellprove.md](FR-24-openrouter-modellprove.md). |
| R13 · FR-4 | `tests/profil/test_slette_konto.py::test_annen_bruker`, `test_riktig_passord_utforer_fr4` | |
| Tillegg · FR-28, FR-29 (ingen regel i briefen) | `tests/oppdrag/test_meldinger.py::test_andre_far_404_pa_get_og_post`, `test_avbrutt_kan_leses_men_ikke_skrives`, `test_a_apne_samtalen_gir_ny_og_nullstiller_tallet` | `tests/oppdrag/test_meldinger_regler.py::test_meld_interesse_lager_samtale_med_meldingen_som_forste_melding` |

Den lokale arbeidskopien for 6.3 ga 2079 bestått 4. desember 2026, etter at main (Epic 7 og story 5.2) var flettet inn og testen for R12 var lagt til. Én test for låsing i Postgres ble hoppet over lokalt, og nettlesertestene (T1) er valgt bort i standardkjøringen. Postgres og T1 kjøres i CI på PR-en.

## Produksjon og sluttkontroll

**Kjerneflyten i produksjon 13. desember 2026:** Hele kjerneflyten ble klikket gjennom i produksjon med to oppdiktede kontoer som ble slettet etterpå: registrere, legge ut oppdrag, melde interesse med melding, svare i samtalen, velge hjelper, markere utført, gi tilbakemelding og slette konto. Ingen feil. Se [protokollen med skjermbilder](kjerneflyt-produksjon.md).

En GET mot forsiden 3. desember ga HTTP 200 på innloggingssiden etter omdirigering. Sluttkontrollen 12.–14. desember under bekreftet CI med gitleaks, testresultatene på `main`, produksjonen og at Supabase er aktiv. Leveransen er taggen `innlevering-2026-12-15`, se [Innlevering 15. desember 2026](#innlevering-15-desember-2026). README, PRD v1.5.1 (§6.1, §9.2 og endringsloggen) og epics ble avstemt 3. og 4. desember mot leveransen med Epic 7 og story 5.2, uten kutt. Kontroller på nytt hvis noe endres før innlevering. Heidi besluttet 4. desember at OpenRouter skal være på i produksjon, og README sier det. Ved produksjonskontrollen bekreftes det at «Nytt oppdrag» i produksjon viser teksten om ekstern KI-tjeneste, uten å endre konfigurasjonen.

### Delvis sluttkontroll 12. desember 2026 (#37)

Jenny tok de delene av #37 som ikke krever tilgang til Vercel eller Supabase, med Claude i den innebygde nettleseren og med `gh api`. Kontrollen gjelder `main` på `7fdb2e1`.

| Sjekk | Resultat |
|---|---|
| CI på `main` | Alle fem jobbene grønne: ruff, pytest mot SQLite og Alembic-hoder, pytest mot Postgres, T1 med Playwright og axe, gitleaks over hele historikken. |
| README på ren klone | `uv sync`, seed og `uvicorn` virket i en tom Linux-container. `uv run pytest`: 2 101 bestått, 1 hoppet over. `uv run ruff check .`: ingen funn. |
| Publisering | Siste Deploy-kjøring 12. desember kl. 13.40 (commit `f3da042`) var grønn, med migrering og røyktest. Senere commits på `main` endret bare logger og dokumenter, som ikke publiseres. |
| Keepalive | Siste kjøring 10. desember var grønn. Neste er ventet rundt 13. desember. |
| Produksjonen svarer | <https://nabolagshelten.vercel.app/> svarte, og en innlogget konto fikk oversikten. Databasen svarer, så Supabase er ikke satt på pause. |
| KI-forslag i produksjon | **Avvik.** «Nytt oppdrag» viste «Forslagene lages i appen. Teksten sendes ikke ut.», og «Få forslag» ga mock-forslag. Produksjonen bruker altså mock, ikke OpenRouter som README og Heidis beslutning 4. desember sier. Årsaken er ikke undersøkt. Appen logger valget ved oppstart (PR #50), så Vercel-loggen bør vise om nøkkelen eller modellnavnet mangler eller har feil format. |

Gjenstår for Heidi, som har tilgang til Vercel og Supabase: rette eller avklare KI-avviket (og da enten rette `OPENROUTER_API_KEY` og `OPENROUTER_MODEL` i Vercel eller endre README), sjekke byggloggen for T-7, og slette testkontoen i produksjon (AR-10). Deretter lukkes #37. KI-avviket og T-7 er fulgt opp i sluttkontrollen 13. desember under.

### Sluttkontroll 13. desember 2026 (#37)

Heidi tok de delene som krever tilgang til Vercel, med Claude. Kontrollen gjelder `main` etter at PR #64, #67, #65 og #66 ble flettet i den rekkefølgen.

| Sjekk | Resultat |
|---|---|
| KI-avviket fra 12. desember | **Rettet.** Etter at `OPENROUTER_API_KEY` ble lagt inn i Vercel, svarte OpenRouter med HTTP 404: gratisvarianten `baidu/ernie-5.5-flash-preview:free` hadde ingen leverandører igjen. PR #67 byttet til `meta/muse-ember-1.1:free` etter en ny modellprøve ([FR-24-protokollen](FR-24-openrouter-modellprove.md)), og krever leverandører som ikke lagrer eller trener på teksten (`provider.data_collection: "deny"`). Heidi satte `OPENROUTER_MODEL` i Vercel og godkjente vurderingen av KI-svarene. |
| KI-forslag i produksjon | **Bestått.** Heidi prøvde «Få forslag» manuelt i produksjon etter publiseringen av #67, og det virket. Klikktesten etter #65 viste også teksten om ekstern KI-tjeneste og et forslag fra modellen. |
| Fletting og CI | #64 (`58773c5`), #67 (`ee1cc1f`), #65 (`4bf66e4`) og #66 (`98c5f82`), flettet med squash. CI på `main` var grønn etter hver av dem, med alle fem jobbene. |
| Publisering | Deploy for #67 (kjøring 49122804811) og #65 (kjøring 49127535723) var grønn: migrering, «Ready» i Vercel og «Røyktest OK». #64 og #66 endret bare dokumenter og ble ikke publisert. |
| Kjerneflyten etter #65 | **Bestått.** Kort klikktest i produksjon kl. 16.32 med to oppdiktede kontoer som ble slettet etterpå: registrere, få KI-forslag, legge ut, finne i oversikten, melde interesse, velge hjelper, avbryte og slette konto. Se [protokollen](kjerneflyt-produksjon.md#kort-klikktest-etter-65-13-desember-2026-kl-1632). |
| T-7: dev-gruppen i funksjonen | **Indirekte verifisert, ikke kontrollert direkte i byggloggen.** Byggloggen viser bare «Installing required dependencies from uv.lock» og lister ikke hvilke pakker som ble installert. Kontrollen bygger derfor på størrelsen: `vercel inspect` for produksjonsdeployen fra #67 viser at funksjonen er 33,59 MB. Playwright alene, som er i dev-gruppen, er 116 MB installert lokalt, og hjulet for Linux (`playwright-1.65.2-py3-none-manylinux1_x86_64.whl`) er 53,5 MB på PyPI. Funksjonen er altså mindre enn Playwright alene, så dev-gruppen (pytest, Playwright, axe, ruff) kan ikke være med. Innholdet i funksjonen er ikke listet opp. |
| Keepalive | Siste kjøring 10. desember var grønn. Workflowen er satt til kl. 05.17 UTC hver tredje dag, men GitHub har startet de planlagte kjøringene mange timer senere (de fire siste mellom kl. 14.01 og 23.55 UTC). Kjøringen for 13. desember hadde ikke startet da kontrollen ble skrevet. Produksjonen og databasen svarte under hele kontrollen, så Supabase var ikke satt på pause. |

Gjenstod etter 13. desember: slette testkontoen «Test Testesen» og testoppdragene fra klikktestene i Supabase (AR-10), bekrefte at keepalive-kjøringen for 13. desember blir grønn, sette sluttretroen fra «foreløpig» til ferdig, og registrere leveransens fulle Git-hash når `main` fryses 14. desember (taggen `innlevering-2026-12-15`). De to første er gjort, se under.

### Opprydding i produksjon 14. desember 2026 (AR-10, #37)

Heidi godkjente oppryddingen, og Claude utførte den med et skript som stoppet ved første avvik. Tilkoblingsadressen (Supabase session pooler, port 5432) lå bare i en git-ignorert lokal fil under oppryddingen og ble slettet etterpå. Den ble aldri skrevet ut. Ingenting ble endret i Vercel.

| Steg | Resultat |
|---|---|
| Kontroll før | Databaseversjon `0010`, 13 oppdrag, 5 aktive og 4 slettede brukere. Bruker 5 var den aktive testkontoen «Test Testesen» og hadde ingen interesser, samtaler eller tilbakemeldinger på andres oppdrag. Testoppdragene var 11 «Testoppdrag: bære kommode» (avbrutt, eier 5, 1 bilde), 12 «Testoppdrag: vanne planter» fra klikktesten 12. desember (utført, eier og hjelper allerede slettet, ingen tilknyttede rader) og 13 «NVDA-test: vanne planter» (avbrutt, eier 5). |
| Slette «Test Testesen» | `app.admin slett-konto`, som bruker samme sletting som «Slett konto» i appen (FR-4). Kontoen ble en rad uten navn, e-post, passord, telefon og fødselsdato, og innloggingene ble slettet. Oppdrag 11 og 13 ble slettet med bildet, fordi FR-4 sletter egne oppdrag som er Avbrutte. |
| Slette oppdrag 12 | Én `DELETE` i en transaksjon, begrenset til id 12 med status utført og eier 6. Den berørte nøyaktig én rad. |
| Kontroll etter | 10 oppdrag og 4 aktive brukere. Ingen sesjoner, oppdrag, interesser, samtaler, meldinger eller tilbakemeldinger er igjen for bruker 5, og ingen oppdrag har «test», «klikktest» eller «NVDA» i tittelen. Produksjonen svarte etterpå. |
| Keepalive | Kjøringen for 13. desember startet kl. 19.58 UTC og var grønn. |

**Kontoer og oppdrag som er beholdt:** 4 aktive kontoer og 10 oppdrag er igjen. Tre av kontoene er oppdiktede demokontoer som Heidi la inn for hånd, med eksempeloppdrag, så appen viser realistiske oppdrag. Den fjerde er Jennys, og Jenny avklarer om den skal beholdes. Ingen av dem er laget med seed, som ikke kan kjøres i produksjon, og ingen passord står i repoet.

Sluttretroen ble satt til ferdig 14. desember 2026 (PR #72), og #37 ble lukket samme dag. Samme kveld ga `uv run pytest` på `main` 2 121 bestått og 1 hoppet over (testen for låsing av rader, som bare kjører mot PostgreSQL), lokalt på Windows. Leveransens Git-hash er registrert som taggen `innlevering-2026-12-15`, se under.

### Innlevering 15. desember 2026

Jenny og Heidi avtalte 15. desember å fryse `main` etter PR #74. Taggen `innlevering-2026-12-15` ble først satt på `d47b219`, der PR #74 ble flettet. Etterpå krysset Jenny av de to siste punktene i `.logs/jenny/issues.md` direkte på `main` (`bfe9a7b`), og tallene i refleksjonsrapporten ble oppdatert mot den versjonen. For at taggen skal vise den samme versjonen som rapporten beskriver, ble den flyttet til den siste commiten på `main`, som er commiten med denne teksten. Endringene etter PR #74 gjelder bare logger og dokumentasjon, ikke kode. En commit kan ikke inneholde sin egen hash, så hashen står ikke her. Den fulle hashen vises med `git rev-parse "innlevering-2026-12-15^{commit}"`, og på GitHub under «Tags». CI, med gitleaks over hele historikken, kjører på innleveringscommiten.

Refleksjonsrapporten leveres i Wiseflow og ligger ikke i repoet, fordi repoet er offentlig og rapporten har studentnumre og e-postadresser.