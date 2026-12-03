# Epic 5 Context: KI-forslag (Bør)

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Oppdragsgivere kan få forslag til kategori, tittel og en tydeligere beskrivelse når de skriver et nytt oppdrag. Brukeren velger selv hvilke forslag som skal brukes og når oppdraget publiseres. Mock er standard uten API-nøkkel, og manuell utfylling og publisering fungerer uavhengig av KI.

## Stories

- Story 5.1: Få forslag i mock-modus
- Story 5.2: Ekte KI-tjeneste via OpenRouter

## Requirements & Constraints

- FR-23, R12 og SK10 avgrenser forespørselen til «Nytt oppdrag» og en beskrivelse på minst 10 tegn. Brukeren får vite om teksten sendes ut før forespørselen. Bare beskrivelsen går til KI-tjenesten. Profilopplysninger legges aldri til.
- FR-24 krever separat valg per felt og full redigerbarhet etterpå. Beskrivelsesforslag fra språkmodellen omformulerer innholdet på bokmål uten å legge til opplysninger. Et tips kan foreslå en opplysning brukeren selv kan fylle inn. Fem faste eksempeltekster dokumenterer kategori, innhold, språk og validering.
- FR-25 validerer JSON fra alle utgaver. Kategori må være på den faste listen, tittel må ha 3–80 tegn, beskrivelse 10–1000 tegn og eventuelt tips høyst 200 tegn. Bruk trim og NFC før lengdesjekk. Ugyldighet, feil og tidsavbrudd beholder skjemaet og lar brukeren publisere manuelt. Testdobler dekker ugyldig JSON, ukjent kategori, lengdebrudd, tjenestefeil og for sent svar.
- FR-26 bruker deterministiske regler. Velg første kategori i prioritert rekkefølge som har et ordprefikstreff uten hensyn til store og små bokstaver. Annet er standard. Tittelen kommer fra første setning eller kategorinavnet ved for kort setning. Beskrivelsen får stor forbokstav og sluttpunktum innenfor tegnbudsjettet. Mock gir ingen tips.
- NFR-1 krever kjøring uten eksterne kontoer, tjenester og nøkler. NFR-7 bevarer kjerneflyten uten JavaScript. NFR-9 og NFR-12 begrenser datadeling og krever at forslag og tips vises som ren tekst. T1 dekker både viste forslag og KI-feil uten alvorlige eller kritiske axe-funn.

## Technical Decisions

- AD-12 og AR-22 samler mock, OpenRouter og testdobbel bak ett grensesnitt, velger utgave ett sted og lar `sender_eksternt()` styre teksten i malen. Tom nøkkel og plassholder velger mock. Testmiljø velger alltid mock, med eksplisitt overstyring for testdobler. OpenRouter bruker en separat promptfil, en samlet frist på 10 sekunder og en nøkkel med kredittgrense eller en gratismodell. Nøkkel, beskrivelse og svar holdes utenfor logger.
- Samme svarvalidering gjelder for alle utgaver. Bruk kategorikodene fra `core/domene.py`. Kvoten lagres i `ki_bruk` og er 20 per bruker i glidende 60 minutter. Rydd eldre rader ved telling. Sjekk og registrer i en kort transaksjon som committes før kallet. Under leverandørkallet er ingen transaksjon åpen. AD-13 krever felles migreringer for SQLite og Postgres og ett Alembic-hode.
- AD-15, AR-23 og AR-28 bruker `POST /oppdrag/forslag`, `FormData`, CSRF og `X-Fragment: 1`. Jinja rendrer fragmentet, og `ki.js` plasserer det i faste beholdere. KI-feil og kvote returnerer feilfragment med 200. Utløpt sesjon gir 401.

## UX & Interaction Patterns

- UX-DR19 plasserer sekundærknappen etter beskrivelsesfeltet og telleren. Informasjonen om KI står under knappen, og under 10 tegn vises terskelhjelp. Vis ventestatus og les den opp uten å flytte fokus. Skjul funksjonen når JavaScript mangler.
- Vis stiplet forslagsboks ved hvert felt. Eventuelt tips med lyspære står under tekstforslaget i beskrivelsesboksen og følger ikke med når forslaget brukes. «Bruk» og «Ikke bruk» fjerner boksen og gir fokus til feltet. Brukte verdier kan endres, og et nytt kall erstatter alle tidligere bokser.
- UX-DR27 bruker opplesning for dynamisk ventestatus og ferdigstatus. Feil vises som varsel der beskrivelsesforslaget ellers ville stått.

## Cross-Story Dependencies

5.1 bygger på skjemaet for «Nytt oppdrag» og eksisterende sesjon, CSRF og fragmenthåndtering. 5.2 bygger videre på grensesnittet, valideringen og forslagene fra 5.1. Epic 6 kan gjennomføres uavhengig av denne epicen.
