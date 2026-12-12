# T2 – Tastatur

**Dato** 3. desember 2026. **Krav** NFR-7, NFR-8, NFR-11, FR-27, UX-DR32 og UX-DR33.

**Miljø** Windows med Chromium 159.0.8154.6 via Playwright, norsk språk. Lokal app med oppdiktede seeddata i en separat midlertidig SQLite-fil. Tastetrykk ble sendt til nettleseren. Eksisterende klienttester dekker flere fokusforløp.

| Kontroll | Observasjon |
| --- | --- |
| Innlogging og «Hopp til innholdet» | Innlogging starter med fokus på e-postfeltet. Shift+Tab nådde hoppelenken, Enter flyttet fokus til hovedinnholdet. Tab gikk til e-postfeltet og videre til passord. Enter logget inn uten pekeenhet. |
| Synlig fokus og mål | Beregnet stil på fokusert e-postfelt viste en 3 px heltrukket ring i #2F302D. Brødtekst var 18 px. E-postfelt, valgt kategorifilter og «Legg ut oppdrag» målte 48 px i høyden ved 700 px bredde. Den manuelle gjennomgangen bekreftet synlig fokus visuelt i hele flyten (se under). |
| Kategori, dato og klokkeslett | UJ-1 og UJ-2 ble kjørt til publisering og interesse i T4. Den manuelle gjennomgangen gikk gjennom skjemaet, filtreringen og kategorivalget med tastaturet alene, uten hindringer. |
| Dialoger og stjerner | Klienttestene dekker fokus inn i og ut av «Avbryt oppdrag», «Velg hjelper», «Fjern hjelper», «Trekk meg fra oppdraget» og «Marker som utført», samt tastaturbetjening av stjerner. Den manuelle gjennomgangen brukte dialogene og stjernevurderingen med tastaturet, uten feil. |
| Registrering, profil og sletting | En tom registrering ga seks feil med fokus i feiloppsummeringen. Enter på første feillenke flyttet fokus til «Navn». Kontofunksjonene ble gjennomført med tastaturet i den manuelle gjennomgangen, uten feil. |
| FR-27 | T4 bekreftet filfeltet «Bilde (valgfritt)», «Hva viser bildet?» og den publiserte alt-teksten. Bildeopplastingen ble gjennomført med tastaturet i den manuelle gjennomgangen. |
| PRD §3 | «Mine oppdrag», «Oppdrag jeg hjelper med», «Meld interesse» og statusnavnene samsvarte med ordlisten på de kontrollerte sidene. |

Felttypene i malene ble sammenlignet med tabellen «Felttyper og formål (WCAG 1.3.5)» i EXPERIENCE. Alle felt samsvarte, uten avvik.

| Felt | Type, inndatamodus og autocomplete |
| --- | --- |
| Navn, e-post, telefon, fødselsdato | text/name, email/email, tel/tel, text/bday |
| Postnummer i registrering, filter, oppdrag og profil | text, numeric, postal-code |
| Passord | password/new-password ved registrering, password/current-password ved innlogging og sletting |
| Dato og klokkeslett | text/off, vanlig teksttastatur |
| Beløp i kr | text, numeric, off |
| Tittel, beskrivelse, alt-tekst, melding, kommentar og om meg | autocomplete off, tekstfelt eller tekstområde |

## Manuell gjennomgang

**Dato** 3. desember 2026. **Utført av** Heidi. **Miljø** Windows-laptop med Chrome og lokal app med oppdiktede data. Chrome-versjonen ble ikke notert.

Heidi gikk gjennom hele oppdragsflyten med bare tastaturet. Hun brukte ikke mus.

| Kontrollpunkt | Resultat |
| --- | --- |
| Navigasjon og synlig fokusmarkering | Bestått |
| Filtrering og kategorivalg | Bestått |
| Skjemaer, også dato og klokkeslett | Bestått |
| Bildeopplasting med «Bilde (valgfritt)» og «Hva viser bildet?» (FR-27) | Bestått |
| Dialoger med fokusretur | Bestått |
| Stjernevurdering | Bestått |
| Kontofunksjoner (registrering, innlogging, rediger profil og slett konto) | Bestått |

**Funn** Ingen feil eller hindringer. **Retting** Ikke nødvendig.

**Konklusjon** T2 er bestått.

## Tilleggsrunde Epic 7 (Meldinger og samtale)

**Dato** 3. desember 2026. **Utført av** Heidi. **Krav** FR-28, FR-29, NFR-7, NFR-11, UX-DR34 og UX-DR35. **Miljø** Lokal app med oppdiktede seeddata. Nettleser og versjon ble ikke notert.

Kontrollpunktene er hentet fra EXPERIENCE.md (T2, tilleggsrunde Epic 7). Heidi gikk gjennom dem med bare tastaturet:

- åpne en samtale fra «Meldinger»
- «Skriv en melding», som flytter fokus til feltet
- sende en melding, slik at den nye meldingen får fokus
- «Se etter nye meldinger»

**Resultat** Heidi rapporterte at alt fungerte. Hun fant ingen feil eller hindringer. **Retting** Ikke nødvendig.

**Konklusjon** Tilleggsrunden for T2 er bestått.

## Tilleggsrunde Varm glød (8. desember 2026)

**Dato** 8. desember 2026. **Utført av** Claude (KI-assistent) for Jenny. **Miljø** `main` etter #51 (Varm glød), #55 (eksempelbilder), #59 og #61. Lokal app med oppdiktede seeddata i en egen midlertidig SQLite-fil, Google Chrome for Testing 158.0.8127.107 via Playwright på Linux. T1 (Playwright og axe) var grønn i CI på `main` (`f7a7efa`). **Krav** NFR-7, NFR-8, NFR-11, UX-DR32 og UX-DR33.

Tastetrykk ble sendt til nettleseren. Fra toppen av oversikten som Ola, ved 1280 px, ga Tab denne rekkefølgen: «Hopp til innholdet», logoen, «Oppdrag», «Mine oppdrag», «Meldinger», «Profil», «+ Legg ut oppdrag», de sju kategorifiltrene, postnummerfeltet, «Vis» og de fire kortene. Deretter startet rekkefølgen på nytt.

| Kontroll | Observasjon |
| --- | --- |
| Synlig fokus | Alle elementene fikk en heltrukket fokusring på 3 px: #EBC7BC i menyen og #2F302D ellers. Kortene viser fokus som en ring rundt hele kortet. Kontrasten mot de nye flatene står i T5. |
| Målstørrelse | Hoppelenken var 56 px høy. Menyvalg, «Legg ut oppdrag», filterpillene, postnummerfeltet og «Vis» var 48 px høye. |
| Bunnmenyen i to rader (#59) | Ved 320 px og 200 % tekst står menyen i to rader med to valg. Rekkefølgen for Tab og skjermleser er den samme som før: «Oppdrag», «Mine oppdrag», «Meldinger», «Profil», lest fra venstre mot høyre og ovenfra og ned. |

**Funn** Ingen. **Retting** Ikke nødvendig.

**Begrensning** Runden er automatisert i Chromium. Dialoger, skjemaer og stjernevurdering er ikke kjørt manuelt på nytt, fordi #51 bare endret stilarket og #55 bare endret eksempeldataene. De dekkes av klienttestene i T1, som var grønne.

**Konklusjon** Tilleggsrunden for T2 er bestått.
