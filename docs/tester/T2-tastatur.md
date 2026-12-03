# T2 – Tastatur

**Dato** 3. desember 2026. **Krav** NFR-7, NFR-8, NFR-11, FR-27, UX-DR32 og UX-DR33.

**Miljø** Windows med Chromium 159.0.8154.6 via Playwright, norsk språk. Lokal app med oppdiktede seeddata i en separat midlertidig SQLite-fil. Tastetrykk ble sendt til nettleseren. Eksisterende klienttester dekker flere fokusforløp.

| Kontroll | Observasjon |
| --- | --- |
| Innlogging og «Hopp til innholdet» | Innlogging starter med fokus på e-postfeltet. Shift+Tab nådde hoppelenken, Enter flyttet fokus til hovedinnholdet. Tab gikk til e-postfeltet og videre til passord. Enter logget inn uten pekeenhet. |
| Synlig fokus og mål | Beregnet stil på fokusert e-postfelt viste en 3 px heltrukket ring i #2F302D. Brødtekst var 18 px. E-postfelt, valgt kategorifilter og «Legg ut oppdrag» målte 48 px i høyden ved 700 px bredde. Det gjenstår å sjekke synlig fokus og alle trykkflater visuelt. |
| Kategori, dato og klokkeslett | UJ-1 og UJ-2 ble kjørt til publisering og interesse i T4. Tastaturrekkefølgen gjennom skjemaet og piltaster i kategori- og betalingsgruppene gjenstår som sammenhengende tastaturkontroll. Test «Dato» med dd.mm.åååå og «Klokkeslett» med tt:mm. |
| Dialoger og stjerner | Klienttestene dekker fokus inn i og ut av «Avbryt oppdrag», «Velg hjelper», «Fjern hjelper», «Trekk meg fra oppdraget» og «Marker som utført», samt tastaturbetjening av stjerner. Gjenta manuelt med Tab, Shift+Tab og Escape, også fra «Mine oppdrag». Prøv bekreftelse og sjekk at kvitteringen får fokus når utløseren forsvinner. |
| Registrering, profil og sletting | En tom registrering ga seks feil med fokus i feiloppsummeringen. Enter på første feillenke flyttet fokus til «Navn». Fullfør deretter med en midlertidig konto. Rediger profil, prøv feil passord på «Slett konto», og slett med riktig passord. Kontroller at innloggingssiden får kvitteringen. |
| FR-27 | T4 bekreftet filfeltet «Bilde (valgfritt)», «Hva viser bildet?» og den publiserte alt-teksten. Gjenta med tastaturet gjennom nettleserens filvelger og sjekk at Tab når alt-tekstfeltet. |
| PRD §3 | «Mine oppdrag», «Oppdrag jeg hjelper med», «Meld interesse» og statusnavnene samsvarte med ordlisten på de kontrollerte sidene. |

Felttypene ble sammenlignet med EXPERIENCE i de rendrende malene.

| Felt | Type, inndatamodus og autocomplete |
| --- | --- |
| Navn, e-post, telefon, fødselsdato | text/name, email/email, tel/tel, text/bday |
| Postnummer i registrering, filter, oppdrag og profil | text, numeric, postal-code |
| Passord | password/new-password ved registrering, password/current-password ved innlogging og sletting |
| Dato og klokkeslett | text/off, vanlig teksttastatur |
| Beløp i kr | text, numeric, off |
| Tittel, beskrivelse, alt-tekst, melding, kommentar og om meg | autocomplete off, tekstfelt eller tekstområde |
