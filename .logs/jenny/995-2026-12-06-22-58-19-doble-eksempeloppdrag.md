# Doble eksempeloppdrag etter slettet testkonto (#40)

## 2026-12-06 kl. 22:58 — Jenny

### Oppgave
Rette #40: når en testkonto som eier utførte eksempeloppdrag (for eksempel Kari) slettes og seed kjøres på nytt, ble oppdragene doble. Nora fikk «Bytte lyspære i taket» to ganger (story 4.5, FR-4).

### Plan
- Claude fant årsaken, skrev rettingen og en test og kjørte testene i skyen før noe ble lagt inn på Jennys PC.
- Jenny ba om en sikkerhetskopi av repoet på PC-en før noe ble endret, slik at alt kan gjenopprettes.
- Jenny ville at Claude skulle kjøre git-stegene («jeg vil at du skal kjøre det, dette er programmering med KI som er faget»).

### Resultat
- Årsak: seed finner testbrukerne på e-post. En slettet konto blir en «gravstein» uten e-post, men de utførte oppdragene blir liggende (FR-4), så ny seed la inn kopier ved siden av.
- Sikkerhetskopi: `sikkerhetskopi\G22-2026-12-06-før-40.bundle` i repomappen på Jennys PC, kontrollert med git og holdt utenfor commits lokalt.
- 1a42e69 (Jennys git-identitet) på grenen `jenny/40-doble-eksempeloppdrag`, tre filer:
  - `app/seed.py`: `bytt_ut_eksempeloppdrag` sletter også oppdrag som en gravstein eier, men bare når tittelen er en av eksempeloppdragenes titler. Andre brukeres oppdrag røres ikke.
  - `tests/test_seed_og_admin.py`: `test_ny_seed_etter_slettet_testkonto_gir_ikke_doble_oppdrag`. Testen feiler uten rettingen (`assert 2 == 1`).
  - `deferred-work.md`: punktet er ført som løst.
- Testsuiten i skyen: 2080 bestått.
- Sikkerhetssjekken på PC-en krevde Jennys uttrykkelige godkjenning av pushen. Etter godkjenningen ble grenen pushet, og Claude opprettet PR #45 med `Closes #40`, kvehei som reviewer og Jenny som assignee. Alle fire CI-jobbene er grønne.

### Åpne punkter
Ingen.
