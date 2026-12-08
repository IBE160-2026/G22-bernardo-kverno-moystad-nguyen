# README-test med person utenfor gruppen

**Dato** 8. desember 2026. **Krav** SM-3, NFR-1 og NFR-2. **Issue** [#36](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/issues/36), oppfølging i [#52](https://github.com/IBE160-2026/G22-bernardo-kverno-moystad-nguyen/issues/52).

**Miljø** README på `main` før rettingene i #52. Testpersonen fikk en skriftlig testinstruks og et skjema på e-post og fulgte README fra «Forutsetninger» til «Start appen» på egen maskin, uten hjelp fra gruppen. Akseptansekriteriet er innlogget som Ola med oversikten over oppdrag innen 15 minutter, uten hjelp.

## Testperson og resultat

| | |
| --- | --- |
| Testperson | Andreia, testperson utenfor prosjektet, uten IT-bakgrunn. Hun har sagt ja til at fornavnet brukes. |
| Maskin | PC med Windows |
| Installert fra før | Verken Git, uv eller Python |
| Start | ca. 20:57 |
| Git og uv på plass | ca. 21:01 |
| Innlogget som Ola | ca. 21:04 |
| Total tid | ca. 7 minutter |
| Kom fram til oversikten som Ola | Ja, med 4 oppdrag i 0571 Oslo, som README sier |
| Bare README | Nei. Hun brukte ChatGPT til å installere Git og uv og til å kjøre kommandoene i PowerShell. |

## Hindringer

| # | Hvor i README | Hva skjedde | Hvordan hun kom videre |
| --- | --- | --- | --- |
| 1 | Forutsetninger, `uv --version` | Feilmelding fordi uv ikke var installert. Lenken til installasjonssiden var ikke nok. | ChatGPT hjalp med å installere uv. |
| 2 | Forutsetninger, `git --version` | Feilmelding fordi Git ikke var installert. | ChatGPT hjalp med å installere Git. |
| 3 | Start appen | Usikker på hvordan kommandoene skulle kjøres i PowerShell, og i hvilken rekkefølge. | ChatGPT hjalp med rekkefølgen. Ingen flere feilmeldinger. |

Testpersonen skrev at hun var usikker på hvordan Git og uv skulle installeres, selv om README lenket til installasjonsveiledningene, og at hun har lite erfaring med slike programmer og PowerShell. Etter at Git og uv var installert, gikk resten uten feil.

## Konklusjon

**Funn** Oppstarten fra README virker på en ren Windows-maskin, og tiden var godt under 15 minutter. Forutsetningene var likevel for vanskelige for en person uten IT-bakgrunn: README hadde bare lenker til installasjonssidene og forklarte ikke hvordan terminalen åpnes eller hva kommandoene skal gi.

**Vurdering** SM-3 er ikke bekreftet, fordi testpersonen trengte hjelp utenfor README.

**Retting** I #52 har «Forutsetninger» fått installasjonskommandoer for Git og uv på Windows og Mac, en forklaring på hvordan terminalen åpnes, beskjed om å starte terminalen på nytt etter installasjonen og hva sjekkene skal vise. «Start appen» har fått nummererte steg med forventet resultat for hvert steg.

**Neste steg** Testen gjentas etter rettingene, helst på en Windows-maskin uten Git og uv. Resultatet føres inn her.

**Begrensning i metoden** Tidene er omtrentlige og notert av testpersonen selv. Det ble ikke tatt skjermbilder. Den utfylte e-posten fra testpersonen er hos Jenny.
