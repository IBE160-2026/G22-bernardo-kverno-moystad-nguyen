# T3 – Skjermleser

**Dato** 3. desember 2026. **Krav** NFR-7, NFR-8, NFR-11, FR-27, UX-DR32 og UX-DR33.

**Miljø** Windows og lokalt seedet testmiljø med egen midlertidig SQLite-fil. NVDA var ikke tilgjengelig i økten, og VoiceOver krever Apple-utstyr. Skjermleseropplesning står åpen. Chromium og T1 gir supplerende kontroller av navn, tilstand og fokus.

| Kontroll | Forventet signal og videre test |
| --- | --- |
| UJ-1 | Gå gjennom «Nytt oppdrag» og kvitteringen, «Mine oppdrag», interesserte, valg av hjelper, utført og stjerner. Skriv ned ordlyden og rekkefølgen ved fokusendringer. |
| UJ-2 steg 3–6 | Velg «Snømåking» i oversikten, åpne resultatet, meld interesse og åpne «Oppdrag jeg hjelper med». Med bare seeddata fikk valgt filter fokus og var knyttet til teksten «1 ledig oppdrag i Snømåking i 0571 Oslo» via aria-describedby. I T4 var treffteksten «2 ledige oppdrag i Snømåking i 0571 Oslo» etter ny publisering. Kontroller at skjermleseren sier treffantallet når filteret får fokus, og at den leser kvitteringen etter innlasting. |
| Feiloppsummering | Send inn et ufullstendig skjema. Chromium viste overskriften «Skjemaet har 6 feil» og seks lenker. Oppsummeringen fikk fokus, og Enter på «Skriv navnet ditt.» flyttet fokus til «Navn». Kontroller at oppsummeringen leses når den får fokus. Aktiver lenkene og kontroller at hvert felt, hjelpeteksten og feilen leses. |
| FR-27 | Aktiver «Bilde (valgfritt)», velg et bilde, kontroller at «Hva viser bildet?» kan finnes, og publiser. Sjekk at detaljbildet leses med den registrerte alt-teksten, og at miniatyrbildet på kortet hoppes over. T4 verifiserte det tilgjengelige bildenavnet i Chromium. |
| PRD §3 | Under opplesning kontrolleres blant annet «Mine oppdrag», «Hjelper valgt», «Utført» og «Gi tilbakemelding». Eventuelle avvik føres med nøyaktig ordlyd. |

Reell opplesning, tidspunkt for kunngjøring og leserekkefølge må verifiseres med NVDA eller VoiceOver før T3 kan signeres.
