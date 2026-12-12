# Retroer for Epic 5–7 og sluttretro

## 2026-12-06 kl. 23:48 — Jenny

### Oppgave
Jenny valgte punktet «Retroer for epic 5–7 og en sluttretro» fra lista over måter å bidra mer på. Retroene manglet, og hun vil bruke dem i refleksjonsrapporten (del 2).

### Hva KI-en foreslo
- Claude foreslo å samle Epic 5, 6 og 7 i én retro, slik gruppen gjorde med Epic 2–4, og å følge `bmad-retrospective` uten teamdiskusjon, fordi Heidi og resten av gruppen ikke var med i økta.
- Claude leste specene, epic-kontekstene, endringsforslaget for Meldinger, testprotokollene, Heidis logger 955–962, sprint-status og PR-ene og issuene på GitHub, og kjørte `git_evidence.py` på området `40287d7..23c9077`.
- `bmad-review` ble ikke kjørt på hele diffen. Retroen bygger på reviewene i hver spec og en manuell kryssjekk av grensene mellom storyene. Avgrensningen står i retroen.
- Det gruppen selv opplevde, står som spørsmål og er ikke gjettet.
- Foreslåtte overganger for eldre tiltak er ikke skrevet inn, fordi Heidi bør bekrefte dem.

### Jennys vurderinger
- Hun valgte oppgaven og lot KI-en skrive utkastene.
- Hun har ikke gjort endringer i retroene ennå. Vurderingene og spørsmålene skal gjennom gruppen før de regnes som endelige.
- Hun stoppet pushen («vent») og spurte om den burde gjøres nå eller vente. Claude anbefalte å vente til ruff-PR-en og review-kommentarene hennes er klare, så retroene kan oppdateres én gang med lenker. Pushen er utsatt til hun sier fra.

### Resultat
- [Retro for Epic 5–7](../../_bmad-output/implementation-artifacts/epic-5-6-7-retro-2026-12-06.md): Epic 5 og 7 `accepted-with-open-items`. Epic 6 `rejected` som maskinvurdering, fordi 6.3 står i `review` til README-testen (#36) og sluttkontrollen (#37) er gjort. Nye tiltak T-14 (flett PR #43–#45) og T-15 (fullfør 6.3).
- [Sluttretro](../../_bmad-output/implementation-artifacts/prosjekt-retro-2026-12-06.md) (foreløpig): tidslinje, status mot SM-1–SM-5 og sensorveiledningens sju kriterier, hva som fungerte og ikke, seks lærdommer og spørsmål til gruppen.
- Viktige funn: PR #1–#42 ble flettet uten review eller kommentar på GitHub, nesten alle commits på `main` er under ett navn, og SM-3 er ikke nådd. Linter (ruff, PR #48) og synlig review (Jennys kommentarer på #24, #33 og #34) var under arbeid 6.12. og er skrevet inn slik.
- `sprint-status.yaml`: `epic-5-retrospective` og `epic-7-retrospective` er `done`. `epic-6-retrospective` står som `optional` med en kommentar. T-14 og T-15 er lagt til.
- README lenker til de nye retroene.
- `uv run pytest -q` på `main` i skyen: 2079 bestått, 1 hoppet over.

### Åpne punkter
- Gruppen svarer på spørsmålene i begge retroene og bekrefter vurderingene og de foreslåtte overgangene for tiltakene.
- Oppdater sluttretroen og vurderingen av Epic 6 når 6.3 er `done` (T-15). Gjort 8.12., se under.

## 2026-12-08 kl. 23:22 — Jenny

### Oppgave
Pushe retroene og åpne PR-en med Heidi som reviewer. Før det skulle retroene oppdateres med lenker til ruff-PR-en og review-kommentarene, slik Claude foreslo 6.12.

### Hva KI-en foreslo
- `main` hadde fått README-testen, 6.3 og Epic 6 satt til `done` og det nye utseendet (PR #51–#57). Claude flyttet grenen over på oppdatert `main` og løste én konflikt i `sprint-status.yaml` ved å beholde gruppens nye linjer for 6.3.
- Claude oppdaterte retroene til dagens tilstand: Epic 6 vurdert på nytt til `accepted-with-open-items`, SM-3 oppfylt for oppstarten, T-13 foreslått `done`, T-15 `in-progress` med bare #37 igjen, og `epic-6-retrospective` satt til `done`.
- Lenker til Jennys review-kommentarer på #24, #33 og #34 og til ruff-PR-en #48 er lagt inn.
- Nytt punkt under «Hva fungerte» i sluttretroen: README-testen med en ekte nybegynner fant hindringer som prøvekjøringen med KI ikke fant.

### Jennys vurderinger
- Hun sa «vent» 6.12. og ba om en vurdering av om pushen burde vente. Hun godtok å vente.
- 8.12. svarte hun «ja» på å pushe retroene nå og åpne PR-en.

### Resultat
- Retroene, `sprint-status.yaml` og denne loggen er oppdatert på grenen `jenny/retro-epic-5-7`.

### Åpne punkter
- Gruppen svarer på spørsmålene i retroene og bekrefter vurderingene og de foreslåtte overgangene for tiltakene.
- Oppdater sluttretroen etter sluttkontrollen (#37).
