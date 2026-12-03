---
title: 'Story 5.1 – Få forslag i mock-modus'
type: 'feature'
created: '2026-12-03'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '3aa278f3a3fcc99a0d37fc5fdee07a51243558a0'
context: ['{project-root}/_bmad-output/implementation-artifacts/epic-5-context.md']
---

<frozen-after-approval reason="human-owned intent">

## Intent

**Problem:** Oppdragsgivere må formulere alt selv i «Nytt oppdrag».
**Approach:** «Få forslag» gir lokale forslag til tittel, kategori og beskrivelse. Brukeren velger per felt og publiserer som før (FR-23–FR-26).

## Boundaries & Constraints

**Always:** Kun i opprettingsskjemaet, med JavaScript. Bruk eksisterende sesjon, CSRF og serverrendret HTML. Bare beskrivelsen går til leverandøren. Valider alle svar, og behold skjemaet ved feil. Mock er standard i alle miljøer i 5.1.
**Never:** Ekte KI-kall (5.2), automatisk utfylling eller lagring av KI-tekst på serveren.

## I/O & Edge-Case Matrix

| Scenario | Gitt | Når | Så |
|---|---|---|---|
| Mock | Trimmet beskrivelse | Mock gir svar | FR-26 velger første kategori med ordprefiks, ellers Annet. Første setning uten slutttegn blir tittel, maks 80 tegn. Linjeskift eller tegnsetting før mellomrom og stor bokstav avslutter setningen. Under 3 tegn brukes kategorinavnet. Stor forbokstav og eventuelt punktum i beskrivelsen innenfor 1000 tegn. Ingen tips. |
| Validering | JSON fra én utgave | Svaret behandles | Godta bare kategorikode, tittel 3–80, beskrivelse 10–1000 og valgfritt tips maks 200 tegn, etter trim og NFC. Ugyldig JSON, kode eller lengde, unntak og svar etter 10 s gir samme 200-feilfragment med `role="alert"`. |
| Kvote | Bruker med 20 forespørsler siste 60 min | Ny forespørsel | Vis kvotemelding. Slett eldre rader ved telling og commit før leverandørkallet (AD-12). |
| Sesjon | Sesjonen har utløpt | Fragmentkall | Vis eksisterende 401-fragment «Du må logge inn igjen.». |

</frozen-after-approval>

## Code Map

- `app/__init__.py`, `app/core/testtilstand.py` bruker `app.state.ki_utgave` for mock og E2E-feil. Sett standard i `lag_app()` for alle miljøer (retro T4).
- `app/core/domene.py` har kategorikoder og normalisering. `app/core/db.py` har sesjonsfabrikk og UTC-type. `app/core/render.py` har `render_fragment` uten menykrok.
- `app/oppdrag/routes.py` har `_vis_skjema` og `send_ny`. `skjema.html` har felter og beholdere for to steg. `skjema.js` oppdaterer teller og forhåndsvisning ved input/change. Ved kategorivalg brukes radiofeltet som fokusmål.
- `tests/conftest.py` har migrert database, app og autentisert klient. `tests/e2e/test_t1.py` og `test_klientatferd.py` har axe og to-stegs flyt. Bruk `tilstand(ki='feil')` for feilscenariet.

## Tasks & Acceptance

**Execution**

- [x] `app/ki/service.py`, `app/ki/mock.py` etablerer ett grensesnitt med `sender_eksternt()`, FR-26-regler, tidsfrist og felles svarvalidering. Gjør leverandøren utskiftbar i tester.
- [x] `app/ki/models.py`, `migrations/versions/0009_ki_bruk.py` og `migrations/env.py` innfører kvotetabell og registrerer modellen. Bruk eget kort transaksjonsomfang i rutas kvotesteg. Behold ett Alembic-hode.
- [x] `app/__init__.py`, `app/oppdrag/routes.py` og `app/oppdrag/templates/oppdrag/forslag_fragment.html` kobler utgave, POST-rute og autoescapede fragmenter. Valider inngangen før kvoten registreres.
- [x] `app/oppdrag/templates/oppdrag/skjema.html`, `app/core/static/js/ki.js` og skjemaets eksisterende stilark kobler knappen, tre stiplede bokser og statusmeldinger til feltene.
- [x] `tests/ki/`, `tests/oppdrag/test_forslag.py` og `tests/e2e/` dekker matrisen og brukerflyten. `README.md` beskriver mock som standard.

**Acceptance Criteria**

- Gitt «Nytt oppdrag», når JavaScript er aktivt, vises «Få forslag» under telleren med lokal KI-tekst og terskelhjelp under 10 tegn. Ved redigering eller uten JavaScript vises knappen ikke.
- Gitt gyldig tekst, når knappen aktiveres, sendes FormData med CSRF og `X-Fragment: 1`. Fokus blir på knappen, og «Lager forslag …» leses opp.
- Gitt et gyldig fragment, når det vises, leses «Forslagene er klare.» opp. «Bruk» endrer kun det valgte feltet, «Ikke bruk» lar verdien stå, og begge gir feltet fokus. Et tips står i beskrivelsesboksen og kopieres aldri. Nye svar erstatter gamle bokser. Ingenting publiseres før «Publiser».
- Gitt ugyldig svar eller tekst med HTML, når resultatet vises, beholdes skjemaet og eventuelt HTML-innhold vises som ren tekst. T1 har ingen serious/critical-funn i forslag og feil.

## Implementation Notes

- Mock, svarvalidering, KI-kvote og serverrendret skjema er implementert (FR-23–FR-26). Migrering 0009 har ett Alembic-hode.
- Endelig verifisering: 1 896 bestått på SQLite (ett PostgreSQL-spesifikt hopp), 1 895 på PostgreSQL 17 (to SQLite-spesifikke hopp), og 346 Chromium/axe-tester bestått.

## Spec Change Log

## Review Triage Log

| Gjennomgang | Funn | Vurdering | Begrunnelse |
|---|---|---|---|
| Blind | Returadresse ved utløpt sesjon | medium, patch | GET etter innlogging traff en POST-rute. |
| Blind | Tabelltilgang fra oppdrag | medium, patch | AD-1 legger kvoteregistrering i KI-slicen. |
| Blind | Ventetekst på knappen | medium, patch | FR-23 krever synlig ventetekst og bevart fokus. |
| Blind | Forslagsboksenes utforming | low, patch | DESIGN angir synlig overskrift, sandflate og stiplet kant. |
| Blind | Avkorting ved ekspanderende forbokstav | low, patch | En full beskrivelse kan miste siste tegn. |
| Blind | Tips og bruk i nettleser | medium, patch | Mock har ingen tips, så dagens nettlesertest fanger ikke kopiering av tipset. |
| Blind | Feil etter vellykket kall | medium, patch | Axe-feiltesten starter uten gamle forslag og prøver ikke publisering. |
| Blind | FR-25 gjennom HTTP | medium, patch | Rutetesten dekket ugyldig JSON og unntak, men manglet øvrige testdobler. |
| Blind | Sprintstatus | false | Presentasjonssteget oppdaterer sprintstatus etter gjennomgangen. |
| Kanttilfeller | Returlenke for 401 | medium, patch | Innlogging etter forslag må bruke GET-ruta for nytt oppdrag. |
| Kanttilfeller | Hengende nettleserforespørsel | medium, patch | Fristen på server gjelder leverandørkallet. Nettleseren trenger en frist for hele henting og lesing. |
| Kanttilfeller | Avvik i trim av Unicode | low | Gjeldende skjemateller bruker klientens trim. Liten forskjell for sjeldne kanttegn, og servervalideringen består. |
| Kanttilfeller | Kort setning med Unicode-ekspansjon | low, patch | Lengden må vurderes før forbokstaven gjøres stor (FR-26). |
| Kanttilfeller | Linjeskift i tittelforslag | medium, patch | Nettleseren fjerner linjeskift i tittelfeltet og kan ende under minimumslengden. |
| Kanttilfeller | Tidsavbrudd gjennom HTTP | medium, patch | En forsinket, gyldig respons må gi samme 200-varsel som andre tjenestefeil. |
| Verifisering | Fristtesten avviste ugyldig svar | medium, patch | Testdobbelens implisitte None ville feilet valideringen selv uten frist. |
| Verifisering | Samtidighet ved kvote | low, patch | AD-12 tillater ett eller to ekstra ved samtidighet. En PostgreSQL-test verifiserer i tillegg at brukerradlåsen fordeler den siste kvoteplassen. |
| Verifisering | Tips kopieres ikke | medium, patch | Bruk en respons med tips i nettlesertesten og sjekk eksakt feltverdi. |
| Verifisering | Personverntekst | medium, patch | Registreringen sa at teksten alltid sendes eksternt også i lokal mock. |

## Design Notes

Mock-eksempler i FR-26 dekker «hundre», «strømbrudd», «kl. 07:30», reservekategori, kort førstesetning og determinisme. 4.5s spesifikasjon bruker eksisterende databasefelter, så 5.1 kan migreres fra `0008` i sin egen branch.

## Verification

- `uv run pytest` mot SQLite og Postgres.
- `uv run pytest -m e2e` med Chromium og axe.
- `uv run alembic heads` gir ett hode.
