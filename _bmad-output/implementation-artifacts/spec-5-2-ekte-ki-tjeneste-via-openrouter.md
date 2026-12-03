---
title: 'Story 5.2 – Ekte KI-tjeneste via OpenRouter'
type: 'feature'
created: '2026-12-03'
status: 'done'
baseline_commit: '90a389df67c6005939872e66273bafcb62130a40'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-5-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

Mock gir regelbaserte forslag. Legg til OpenRouter bak det eksisterende KI-grensesnittet slik at oppdragsgiveren kan få omformuleringer på bokmål (FR-23–FR-25, AD-12, AR-22).

## Boundaries & Constraints

**Always:** Send bare beskrivelsen som brukertekst. Vis den eksisterende teksten for ekstern behandling fra `sender_eksternt()`. Gjenbruk kvoten, svarvalideringen og den samlede fristen på ti sekunder. Bruk en fast gratismodell eller verifiser kredittgrense via OpenRouters nøkkelendepunkt før betalt modell aktiveres.

**Never:** Logg beskrivelse, svar eller nøkkel. Testmiljø bruker mock eller en eksplisitt testdobbel. Ingen endring av produksjonskonfigurasjon i denne økten.

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|---|---|---|---|
| Oppstart | Produksjon, ekte nøkkel og gratis eller verifisert kostnadsbegrenset modell | OpenRouter-utgaven og teksten om ekstern behandling | Mock ved manglende konfigurasjon, plassholder eller ubekreftet kredittgrense |
| Forslag | Gyldig beskrivelse | Kvoten committes før nettverkskallet. Validert kategori, tittel, beskrivelse og eventuelt tips vises. | Eksisterende KI-feil ved avvist, ugyldig eller for sent svar |

</frozen-after-approval>

## Code Map

- `app/__init__.py` setter `app.state.ki_utgave` i `lag_app`. `app/core/config.py` har allerede nøkkel- og modellfeltene.
- `app/ki/service.py` har `KiUtgave`, svarvalideringen og ti sekunders frist. `app/oppdrag/routes.py` committer kvoten før `hent_forslag` og bruker `sender_eksternt()` i visningen.

## Tasks & Acceptance

- [x] `app/ki/openrouter.py` og `app/ki/prompt.txt` — bruk asynkron httpx. Prompten ber om JSON på bokmål, eksisterende kategorikoder og omformulering uten nye fakta. Manglende detaljer kan nevnes i tipset.
- [x] `app/__init__.py` og `app/ki/service.py` — velg utgave ett sted, med mock som standard.
- [x] `tests/` — verifiser valg av utgave, nyttelast, feilhåndtering og personverntekst uten ekte nettverkskall.
- [x] `docs/tester/`, `README.md` og `.env.example` — prøv fem faste eksempeltekster (inkludert Kari fra UJ-1) og dokumenter den valgte modellen uten nøkkel.
- Gitt de fem testtekstene, når den valgte modellen kjøres, så dokumenteres kategori, bokmål, eventuelle nye opplysninger og resultatet av FR-25-valideringen.

## Implementation Notes

- Utgavevalget bruker den faste gratismodellen baidu/ernie-5.5-flash-preview:free. Førstevalget Gemma svarte med HTTP 429, og ERNIE passerte språkprøven etter at prompten presiserte bokmål ved nynorsk kilde. Andre modeller velger mock. Automatisk modellvalg er testet uten nettverk.
- Fem fiktive tekster og kommando for modellprøven står i docs/tester/FR-24-openrouter-modellprove.md. Fem gyldige svar er vurdert og dokumentert. Ett eksempel trengte nytt forsøk.

## Spec Change Log

## Review Triage Log

| Kilde | Funn | Vurdering og tiltak |
|---|---|---|
| Blind / kanttilfeller | Fem forsøk med den virkelige modellen mangler | Middels. Løst ved modellprøve med testnøkkel. Resultater og leverandørfeil er dokumentert. |
| Blind / kanttilfeller | Prøven fanget bare tillagte fakta | Middels. Vurder om teksten bevarer meningen og vesentlige opplysninger også. |
| Blind / kanttilfeller / verifikasjon | Ruten testet ikke faktisk ekstern personverntekst | Middels. Dekk begge grenene i GET /oppdrag/ny. |
| Blind | En avvist nøkkel med korrekt format aktiverer utgaven | Lav. Plassholdere faller tilbake til mock, og den faste gratismodellen sikrer kostnadsgrensen. En avvist nøkkel håndteres som leverandørfeil ved bruk, uten nettverksavhengig oppstart. |
| Blind | Kvoten var ikke testet ved kalltidspunktet | Lav. Kontroller at kvotetransaksjonen er ferdig, uten å endre rutens transaksjonsgrenser. |
| Blind | Loggtest manglet lavere loggnivå og gyldig svar | Lav. Dekk begge svarveier på DEBUG-nivå. |
| Kanttilfeller | HTTPX kan avbryte etter fem sekunder med inaktivitet | Middels. Bruk tjenestens eksisterende samlede frist på ti sekunder. |
| Verifikasjon | Eksplisitt avvisning eller leverandørfeil kunne ha gyldig JSON | Lav. Test begge responsene med ellers gyldig innhold. |

## Verification

- `uv run --locked pytest -q` — 1 964 bestått, én PostgreSQL-test hoppet over.
- `uv run --locked pytest -m e2e tests/e2e/test_ki.py -q` — 5 bestått.
- `uv lock --check` og import av OpenRouter med bare produksjonsavhengigheter bestod.
- Live modellprøve med fem eksempeltekster fullført. Alle vurderte svar bestod FR-24 og FR-25.
- Etter modell- og promptendring bestod 53 KI-tester. Én PostgreSQL-test ble hoppet over.
