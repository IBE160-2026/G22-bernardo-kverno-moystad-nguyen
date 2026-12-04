# SM-3 – README-test med en person utenfor gruppen

**Dato** _fylles ut_. **Krav** SM-3, NFR-1 og NFR-2.

**Mål** En person utenfor gruppen følger README fra `main` på en maskin som aldri har hatt prosjektet, uten hjelp. Personen har appen i gang med eksempeldata innen 15 minutter (PRD NFR-1, SM-3). Protokollen viser miljø, tid og problemer som er rettet (spec 6.3).

**Status** Mal. Testen er ikke kjørt.

## Før testen

- [ ] Alt som skal være med, er flettet inn i `main`. Noter commit-hashen til `main` under «Miljø».
- [ ] Testpersonen er ikke med i gruppen og har ikke hatt repoet på maskinen.
- [ ] Testpersonen får bare lenken til repoet: <https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen>.
- [ ] Observatøren har klokke og denne protokollen åpen, men ikke på testmaskinen.

**Hva testpersonen får høre (les opp):**

> Følg README på GitHub-siden og få appen til å kjøre på maskinen din, til du er logget inn som Kari Nordmann. Si fra høyt når du stopper opp eller er usikker. Jeg kan ikke hjelpe deg underveis. Står du helt fast, sier du at du gir opp det steget.

**Regler for observatøren**

- Ikke hjelp, pek eller forklar. Noter heller hvor personen stopper og hva hen gjør.
- Må du hjelpe for at testen skal komme videre, noter nøyaktig hva du sa. Steget teller da som et funn.
- Ingen ekte personopplysninger om testpersonen i protokollen. Bruk «TP-R».

## Miljø

| Felt | Verdi |
| --- | --- |
| Testperson | TP-R, _erfaring med terminal: ingen / litt / vant_ |
| Commit på `main` som ble testet | _hash_ |
| Operativsystem og versjon | _f.eks. Windows 11 Home 24H2, macOS 15_ |
| Terminal | _f.eks. PowerShell 5.1, Windows Terminal, Terminal på Mac_ |
| Nettleser | _navn og versjon_ |
| Git før testen | _ikke installert / versjon_ |
| uv før testen | _ikke installert / versjon_ |
| Python før testen | _ikke installert / versjon_ |
| Git etter testen (`git --version`) | |
| uv etter testen (`uv --version`) | |

## Tidsmåling

Klokka startes når testpersonen åpner README, og stoppes når testpersonen er logget inn som Kari. Installasjonen av Git og uv er med i tiden, fordi den står i README.

| Steg | Klokkeslett | Merknad |
| --- | --- | --- |
| 1. Åpner README på GitHub (start) | | |
| 2. Git og uv er installert og svarer på `--version` | | |
| 3. `git clone` og `cd` ferdig | | |
| 4. `uv sync` ferdig | | |
| 5. `uv run python -m app.seed` ferdig | | |
| 6. `uv run uvicorn main:app --reload` kjører | | |
| 7. Åpner <http://127.0.0.1:8000/> | | |
| 8. Logget inn som Kari (stopp) | | |

**Total tid:** _mm:ss_. **Under 15 minutter:** _ja / nei_.

## Kontroll av at appen virker

Testpersonen gjør dette etter stoppet. Det teller ikke med i tiden.

- [ ] Kari ser tallet 3 ved «Mine oppdrag» og 2 uleste under «Meldinger» (README § Testbrukere).
- [ ] Under «Mine oppdrag» ser Kari seks oppdrag i gruppene «Trenger handling», «Pågår» og «Ferdige».
- [ ] «Måke snø i innkjørselen» viser bildet og «2 har meldt interesse».
- [ ] «+ Legg ut oppdrag» → «Få forslag» gir forslag i mock-modus, uten nøkkel.
- [ ] Ctrl+C stopper appen.

## Funn

Ta med alt testpersonen stoppet opp ved, misforsto eller trengte hjelp til, også småting.

| Nr. | Steg | Hva skjedde | Hjalp observatøren? | Alvor (stopper / forsinker / kosmetisk) | Retting i README (commit) |
| --- | --- | --- | --- | --- | --- |
| 1 | | | | | |

## Konklusjon

**Resultat** _Bestått / ikke bestått_. _Én til to setninger: kom appen i gang uten hjelp innen 15 minutter?_

**Rettinger** _Hva ble endret i README etter testen, med lenke til commit eller PR. «Ingen» hvis ingen._

**Begrensninger i metoden** _F.eks. bare én testperson eller ett operativsystem, eller at testpersonen hadde Git eller Python fra før._

**Vurdering** _Hvem godtok resultatet, og når. Story 6.3 og Epic 6 settes til `done` etter dette._
