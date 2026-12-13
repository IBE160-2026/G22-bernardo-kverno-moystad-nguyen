# Modellprøve for OpenRouter (story 5.2)

Modellen er [ERNIE 5.5 Flash Preview](https://openrouter.ai/baidu/ernie-5.5-flash-preview:free),
med modell-ID `baidu/ernie-5.5-flash-preview:free`. OpenRouters modellkatalog
oppga null pris for inn- og utdata samt støtte for JSON-format ved modellvalget.
Prøven dekker FR-24 og FR-25.

Sett `OPENROUTER_API_KEY` til en testnøkkel i miljøet eller i den lokale
`.env`-fila. Kjør fra prosjektroten i en interaktiv terminal.

```bash
uv run --locked python -m scripts.prov_openrouter
```

For å prøve en annen modell før et bytte, gi modell-ID-en med `--modell`.
Appen bruker fortsatt bare `MODELL` i `app/ki/openrouter.py` til prøven er
bestått og konstanten er endret.

```bash
uv run --locked python -m scripts.prov_openrouter --modell meta/muse-ember-1.1:free
```

Feiler et kall, skriver skriptet HTTP-status og en fast årsak, for eksempel
«modellen har ingen leverandør» eller «ingen leverandør oppfyller
personvernkravet». Forespørselen krever leverandører som ikke lagrer eller
trener på teksten (`provider.data_collection: "deny"`).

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

## Resultat 3. desember 2026

Gemma 4 26B A4B IT svarte med HTTP 429. ERNIE 5.5 Flash Preview ga først et
hundeluftingsforslag på nynorsk. Etter at prompten presiserte bokmål også ved
nynorsk kildetekst, ble følgende gyldige svar vurdert gjennom appens
leverandør og FR-25-validering:

| Eksempel | Faktisk kategori | Bokmål | Nye opplysninger | Tapt eller endret | FR-25 |
| --- | --- | --- | --- | --- | --- |
| UJ-1 | snomaking | Ja | Nei | Nei | Bestått |
| Hage | hage | Ja | Nei | Nei | Bestått |
| Bærehjelp | baerehjelp-flytting | Ja | Nei | Nei | Bestått |
| Dyrepass | dyrepass | Ja | Nei | Nei | Bestått |
| Teknologi | teknologihjelp | Ja | Nei | Nei | Bestått |

### Forsøk per tekst

Tabellen teller separate kall gjennom appens leverandør med den endelige
prompten. Kall brukt til å diagnostisere HTTP-status holdes utenfor.
Den siste runden kjørt etter innføring av svargrensen hadde ett forsøk
og ett gyldig svar per tekst. Alle fem svar i den runden bestod også den
manuelle vurderingen av kategori, bokmål og kildeopplysninger ovenfor.

| Eksempel | Første runde | Kontrollrunde | Ekstra forsøk | Siste runde | Sum gyldige / forsøk |
| --- | --- | --- | --- | --- | --- |
| UJ-1 | Gyldig | Gyldig | — | Gyldig | 3 / 3 |
| Hage | Gyldig | Ingen gyldig respons | — | Gyldig | 2 / 3 |
| Bærehjelp | Ingen gyldig respons | Ingen gyldig respons | Gyldig | Gyldig | 2 / 4 |
| Dyrepass | Gyldig | Ingen gyldig respons | — | Gyldig | 2 / 3 |
| Teknologi | Gyldig | Ingen gyldig respons | — | Gyldig | 2 / 3 |

Ved leverandørfeil eller bruk av mer enn ti sekunder viser appen
KI-feilmeldingen, og brukeren kan fylle ut selv.
