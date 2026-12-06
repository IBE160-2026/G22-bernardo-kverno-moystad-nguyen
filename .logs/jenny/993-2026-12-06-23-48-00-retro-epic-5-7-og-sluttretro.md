# Retroer for Epic 5–7 og sluttretro

## 2026-12-06 kl. 23:48 — Jenny

### Oppgave
Jenny ba om retroer for Epic 5–7 og en sluttretro for prosjektet. De manglet, og hun vil bruke dem i refleksjonsrapporten (del 2).

### Plan
- Jenny bestemte oppgaven og at Claude skulle gjøre den. Claude valgte å samle Epic 5, 6 og 7 i én retro, slik gruppen gjorde med Epic 2–4, og å følge `bmad-retrospective` uten teamdiskusjon (som `-H`), fordi Heidi og resten av gruppen ikke var med i økta.
- Claude leste specene, epic-kontekstene, endringsforslaget for Meldinger, testprotokollene, Heidis logger 955–962, sprint-status og PR-ene og issuene på GitHub, og kjørte `git_evidence.py` på området `40287d7..23c9077`.
- `bmad-review` ble ikke kjørt på hele diffen. Retroen bygger på reviewene i hver spec og en manuell kryssjekk av grensene mellom storyene. Avgrensningen står i retroen.
- Det gruppen selv opplevde, står som spørsmål og er ikke gjettet.

### Resultat
- [Retro for Epic 5–7](../../_bmad-output/implementation-artifacts/epic-5-6-7-retro-2026-12-06.md): Epic 5 og 7 `accepted-with-open-items`. Epic 6 `rejected` som maskinvurdering, fordi 6.3 står i `review` til README-testen (#36) og sluttkontrollen (#37) er gjort. Nye tiltak T-14 (flett PR #43–#45) og T-15 (fullfør 6.3).
- [Sluttretro](../../_bmad-output/implementation-artifacts/prosjekt-retro-2026-12-06.md) (foreløpig): tidslinje, status mot SM-1–SM-5 og sensorveiledningens sju kriterier, hva som fungerte og ikke, seks lærdommer og spørsmål til gruppen.
- Funn Claude vil fremheve: PR #1–#42 ble flettet uten review eller kommentar på GitHub, nesten alle commits på `main` er under ett navn, og SM-3 er ikke nådd selv om Meldinger ble lagt til foran den. Linter (ruff, `jenny/ruff-ci`) og synlig review (Jennys kommentarer på #24, #33 og #34, og review av #43–#47) var under arbeid 6.12. og er skrevet inn slik i retroene.
- `sprint-status.yaml`: `epic-5-retrospective` og `epic-7-retrospective` er `done`. `epic-6-retrospective` står som `optional` med en kommentar. T-14 og T-15 er lagt til. Foreslåtte overganger for eldre tiltak (T-5 og T-10 til `done`, T-6, T-11, T-12 og T-13 til `in-progress`) er **ikke** skrevet, fordi Heidi bør bekrefte dem.
- README lenker til de nye retroene.
- `uv run pytest -q` på `main` i skyen: 2079 bestått, 1 hoppet over.

### Åpne punkter
- Gruppen svarer på spørsmålene i begge retroene og bekrefter vurderingene og de foreslåtte overgangene for tiltakene.
- Oppdater sluttretroen og vurderingen av Epic 6 når 6.3 er `done` (T-15).
