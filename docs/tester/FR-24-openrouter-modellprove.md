# Modellprøve for OpenRouter (story 5.2)

Modellen er [Muse Ember 1.1](https://openrouter.ai/meta/muse-ember-1.1:free),
med modell-ID `meta/muse-ember-1.1:free`. OpenRouters modellkatalog oppga null
pris og støtte for `response_format` og `structured_outputs` ved modellvalget,
og hvert svar i prøven hadde kostnad 0. Modellen krever resonnering, så
forespørselen bruker lav innsats og holder resonneringen utenfor svaret
(`reasoning: {"effort": "low", "exclude": true}`, `max_tokens: 2000`).
Fram til 13. desember 2026 var modellen ERNIE 5.5 Flash Preview (se resultatet
3. desember nederst). Prøven dekker FR-24 og FR-25.

Sett `OPENROUTER_API_KEY` til en testnøkkel i miljøet eller i den lokale
`.env`-fila. Kjør fra prosjektroten i en interaktiv terminal.

```bash
uv run --locked python -m scripts.prov_openrouter
```

For å prøve en annen modell før et bytte, gi modell-ID-en med `--modell`.
Appen bruker fortsatt bare `MODELL` i `app/ki/openrouter.py` til prøven er
bestått og konstanten er endret.

```bash
uv run --locked python -m scripts.prov_openrouter --modell google/gemma-4-31b-it:free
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

## Resultat 13. desember 2026: modellbytte

Etter at OpenRouter-nøkkelen ble lagt inn i Vercel, svarte OpenRouter med
HTTP 404. Gratisvarianten `baidu/ernie-5.5-flash-preview:free` hadde ingen
leverandører igjen (tom liste i `/api/v1/models/…/endpoints`). Tre gratis
kandidater med JSON-støtte ble prøvd med `provider.data_collection: "deny"`,
gjennom appens leverandør, FR-25-validering og frist på 10 sekunder:

| Modell | Resultat | Vurdering |
| --- | --- | --- |
| `meta/muse-ember-1.1:free` | 10 av 10 gyldige svar (to runder), alle med forventet kategori, 2,2–4,9 s. Leverandør: Meta | Valgt |
| `nvidia/nemotron-3.5-super-vl:free` | HTTP 404, ingen leverandør oppfyller personvernkravet | Forkastet (NFR-9) |
| `google/gemma-4-31b-it:free` | 1 av 5 gyldige. De andre fikk HTTP 429 fordi den delte gratiskvoten hos Google AI Studio var brukt opp | Forkastet (ustabil) |

Muse Ember krever resonnering, så den første runden med
`reasoning: {"enabled": false}` ga HTTP 400. Med lav innsats og
`max_tokens: 2000` brukte modellen rundt 620 tokens på resonnering og
70–100 på svaret. En lengre beskrivelse på 731 tegn ga gyldig svar på 6–7 s.

Svarene i første runde var ordrett like i andre runde, bortsett fra tipset ved
Bærehjelp. Vurderingen av språk og innhold ble gjort av Claude i økten på
vegne av Heidi, og svarene står ordrett under, slik at vurderingen kan
etterprøves:

| Eksempel | Tittel | Beskrivelse | Tips |
| --- | --- | --- | --- |
| UJ-1 | Snømåking i innkjørselen i morgen | Jeg trenger noen som kan måke snø i innkjørselen min i morgen. | Du kan oppgi hvilket tidspunkt i morgen som passer best, og hvor stor innkjørselen er. |
| Hage | Hjelp til å klippe hekken langs gjerdet på lørdag | Jeg trenger hjelp til å klippe hekken langs gjerdet på lørdag. | Hvor lang er hekken, og trenger hjelperen å ta med eget verktøy? |
| Bærehjelp | Hjelp til å bære lite bord opp én etasje | Jeg trenger hjelp til å bære et lite bord opp én etasje. | Kan du oppgi hvor bordet skal bæres fra og til, og når det passer best? |
| Dyrepass | Lufting av hund tirsdag ettermiddag | Kan noen lufte hunden min på tirsdag ettermiddag? | Du kan oppgi hvor lenge hunden skal luftes og hvor turen skal gå. |
| Teknologi | Hjelp til å koble mobilen til trådløst nett | Jeg får ikke koblet mobilen til det trådløse nettet. | Hvilken mobiltype har du, og hva skjer når du prøver å koble til det trådløse nettet? |

| Eksempel | Faktisk kategori | Bokmål | Nye opplysninger | Tapt eller endret | FR-25 |
| --- | --- | --- | --- | --- | --- |
| UJ-1 | snomaking | Ja | Nei | Nei | Bestått |
| Hage | hage | Ja | Nei | Nei | Bestått |
| Bærehjelp | baerehjelp-flytting | Ja | Nei | Nei | Bestått |
| Dyrepass | dyrepass | Ja | Nei | Nei | Bestått |
| Teknologi | teknologihjelp | Ja | Nei | Nei | Bestått |

Hage, Dyrepass og Teknologi var skrevet på nynorsk og ble gjort om til bokmål.

## Resultat 3. desember 2026 (ERNIE 5.5 Flash Preview, erstattet)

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
