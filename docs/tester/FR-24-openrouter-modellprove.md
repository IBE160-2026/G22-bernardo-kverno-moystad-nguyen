# Modellprøve for OpenRouter (story 5.2)

Modellen er [Gemma 4 26B A4B IT](https://openrouter.ai/google/gemma-4-26b-a4b-it:free),
med modell-ID `google/gemma-4-26b-a4b-it:free`. OpenRouters modellkatalog
oppga null pris for inn- og utdata samt støtte for JSON-format ved modellvalget.
Prøven dekker FR-24 og FR-25.

Sett `OPENROUTER_API_KEY` til en testnøkkel i miljøet eller i den lokale
`.env`-fila. Kjør fra prosjektroten i en interaktiv terminal.

```bash
uv run --locked python -m scripts.prov_openrouter
```

Skriptet sender de fem fiktive testtekstene gjennom samme leverandør,
svarvalidering og frist som appen. For hvert gyldig svar vurderer du om
alle tekstfelt er på bokmål. Vurder separat om tittel eller beskrivelse
legger til opplysninger, og om formuleringene endrer meningen eller
utelater vesentlige opplysninger fra kildeteksten. Et tips kan spørre om
en manglende detalj. Prøven består når alle fem svar har forventet
kategori, er på bokmål, bevarer meningen og vesentlige opplysninger,
og består FR-25-valideringen uten at nye opplysninger er lagt til.
Kopier vurderingen og kategorikoden fra resultattabellen. Ved manglende
gyldig respons føres de manuelle vurderingene som «Ikke vurdert».

| Eksempel | Fast beskrivelse | Forventet kategori |
| --- | --- | --- |
| UJ-1 | Trenger noen som kan måke snø i innkjørselen min i morgen. | `snomaking` |
| Hage | Treng hjelp til å klippe hekken langs gjerdet på laurdag. | `hage` |
| Bærehjelp | Jeg trenger hjelp til å bære et lite bord opp én etasje. | `baerehjelp-flytting` |
| Dyrepass | Kan nokon lufte hunden min på tysdag ettermiddag? | `dyrepass` |
| Teknologi | eg får ikkje kopla mobilen til det trådlause nettet | `teknologihjelp` |

Den ekte modellprøven avventer en testnøkkel.

| Eksempel | Faktisk kategori | Bokmål | Nye opplysninger | Tapt eller endret | FR-25 |
| --- | --- | --- | --- | --- | --- |
| UJ-1 | Avventer | Avventer | Avventer | Avventer | Avventer |
| Hage | Avventer | Avventer | Avventer | Avventer | Avventer |
| Bærehjelp | Avventer | Avventer | Avventer | Avventer | Avventer |
| Dyrepass | Avventer | Avventer | Avventer | Avventer | Avventer |
| Teknologi | Avventer | Avventer | Avventer | Avventer | Avventer |
