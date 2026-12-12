# Testinstruks for README-testen med ekstern tester (#36)

## 2026-12-08 kl. 18:00 — Jenny

### Oppgave
Jenny ba om å få «generert» issue #36 slik at hun kan sende det til en person utenfor gruppa: en ferdig testinstruks for README-testen på en ren maskin (story 6.3, SM-3, NFR-1).

### Hva KI-en foreslo
- Claude leste issue #36, README på `main` (23c9077) og den eksisterende protokollen fra prøvekjøringen (PR #42), og skrev en testinstruks som Claude-dokument som kan eksporteres til PDF eller Word, pluss et kort følgebrev.
- Instruksen gjengir ikke kommandoene fra README. Den peker til delene «Forutsetninger», «Start appen» og «Testbrukere». Begrunnelse fra KI-en: kopierte kommandoer ville testet instruksen i stedet for README.
- To tidsmerker (når Git og uv er på plass, og når Ola er logget inn), så installasjonstid kan skilles fra selve oppstarten. Målet på 15 minutter er hentet fra protokollen.
- Testeren kan avslutte etter 10 minutter fast, siden det også er et resultat.
- Personvern: Jennys e-post står ikke i dokumentet, testeren bes klippe bort brukernavn i skjermbilder, og navnet brukes bare med samtykke.
- Feltet «commit som ble testet» er ikke med i testerens skjema. Gruppa fyller det ut fra datoen i protokollen.

- Da Jenny ba om push, la Claude også instruksen i repoet, slik at testplanen bak protokollen er dokumentert. Det var Claudes valg, ikke Jennys.

### Jennys vurderinger
- Hun godtok oppsettet av instruksen («ellers enig i hvordan oppsettet er laget»).
- Hun rettet nivået: instruksen hadde for mange detaljer for en tester som ikke nødvendigvis kan mye IT. Hun fjernet setningen om at Windows, macOS og Linux går bra, fordi den sier lite for slike personer.
- Hun fjernet setningen om at maskinen helst ikke skal ha vært brukt til prosjektet før, fordi det er en selvfølge for den som kjører testen.
- Claude fulgte opp samme retting i skjemaet: «Operativsystem og versjon» ble «Hvilken maskin brukte du? (PC eller Mac)». Snarveiene for skjermbilder på Windows og Mac står igjen.
- Hun leste instruksen og loggen før hun ba om push.

### Resultat
- Testinstruksen ble skrevet som Claude-dokument, og Jenny sendte den på e-post til testpersonen. Testen ble gjennomført i to runder 8.12.2026. #36 ble lukket via PR #53 og #54, og resultatet står i `docs/tester/readme-test-ekstern.md` og logg 999.
- Instruksen og skjemaet slik de ble sendt, ligger nå i `docs/tester/readme-testinstruks.md`, med lenke fra protokollen.

### Åpne punkter
- Ingen for selve instruksen. Verifisering av Git- og uv-installasjonen på en helt ren maskin og sluttkontrollen (#37) følges opp i logg 999.
