# Manuelle sjekker for story 1.2 og 1.4: nytt passord i terminal og registrering uten JavaScript

## 2026-12-15 kl. 12:15 — Jenny

### Oppgave
I `issues.md` sto et åpent punkt fra 6. desember ([rydde-apne-punkter](993-2026-12-06-23-31-40-rydde-apne-punkter.md)): kjør `uv run python -m app.admin nytt-passord <e-post>` i en ekte terminal, og registrer en konto med JavaScript slått av (story 1.2 og 1.4). Jenny ba Claude utføre sjekkene for å lukke punktet.

### Hva KI-en foreslo
- Claude foreslo å kjøre sjekkene på en lokal kopi av appen i skyen, fra `main` på `0e6487f`, med SQLite og testbrukerne fra seed, ikke i produksjon.
- Kommandoen leser passordet med `getpass`, som krever en terminal. Testene erstatter `getpass` med en funksjon, så de prøver ikke dette. Claude kjørte derfor kommandoen i en pseudoterminal (pty), slik den kjører i et vanlig terminalvindu.
- Registreringen ble kjørt i Chromium med Playwright og JavaScript slått av for hele nettleseren.

### Jennys vurderinger
- Hun bestemte at punktet skulle utføres og lukkes før innleveringen.

### Resultat
**`app.admin nytt-passord` i terminal (story 1.2, AR-9):** Alle fem tilfeller oppførte seg som beskrevet i `app/admin.py`. Passordet ble ikke vist på skjermen noen gang.

| Svar | Utskrift | Kode |
|---|---|---|
| For kort passord | «Passordet må ha 8–64 tegn. Ingenting er endret.» | 1 |
| To ulike passord | «Passordene er ikke like. Ingenting er endret.» | 1 |
| Like passord, svarer «nei» | «Avbrutt. Ingenting er endret.» | 1 |
| Like passord, svarer «ja» | «Passordet er byttet. Brukerens gamle innlogginger er slettet.» | 0 |
| Ukjent e-post | «Fant ingen aktiv bruker med den e-postadressen. Ingenting er endret.» | 1 |

Kommandoen viste først hvilken database den var koblet til (`sqlite:///./nabolagshelten.db`). Etter byttet ble Kari avvist med det gamle passordet («Feil e-post eller passord.») og kom inn på oversikten med det nye.

**Registrering uten JavaScript (story 1.4, NFR-7):**
- «Vis passord»-knappen forble skjult, slik den skal uten JavaScript.
- Et tomt skjema ble stoppet av nettleseren (`required`) uten å sendes.
- For kort passord ga feiloppsummeringen «Skjemaet har 1 feil» og feilen ved feltet. Navn og postnummer ble beholdt, og poststedet «Molde» ble vist fra serveren.
- Med gyldig passord ble kontoen opprettet, og brukeren kom rett inn på «Ledige oppdrag i 6413 Molde». Utlogging og ny innlogging med den nye kontoen virket.

### Åpne punkter
- Sjekkene ble kjørt på Linux i skyen, ikke i PowerShell på Windows. `getpass` virker likt i begge, men det er ikke prøvd på Windows.
