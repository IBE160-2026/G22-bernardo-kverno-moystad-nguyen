# Doble eksempeloppdrag etter slettet testkonto (#40)

## 2026-12-06 kl. 22:58 — Jenny

### Oppgave
Jenny spurte hvordan hun kunne bidra mer, slik at det ikke blir så stor forskjell mellom hennes og Heidis bidrag. Av forslagene valgte hun å fullføre flere issues med egne PR-er, og startet med #40. Når en testkonto som eier utførte eksempeloppdrag slettes og seed kjøres på nytt, blir oppdragene doble (story 4.5, FR-4).

### Hva KI-en foreslo
- Claude sa ærlig at 425 commits ikke tas igjen på en uke, og at mange små commits for å fylle tall vil bli gjennomskuet. Forslaget var tydelige bidrag som viser forståelse og prosess.
- Årsaken til feilen: seed finner testbrukerne på e-post. En slettet konto blir en «gravstein» uten e-post, men de utførte oppdragene blir liggende (FR-4), så ny seed la inn kopier ved siden av.
- Rettingen: `bytt_ut_eksempeloppdrag` sletter også oppdrag som en gravstein eier, men bare når tittelen er en av eksempeloppdragenes titler. I tillegg kom en test som feiler uten rettingen. Alt ble kjørt i skyen før noe ble lagt inn på Jennys PC.
- Claude foreslo at Jenny selv committet og pushet, så det ble hennes bidrag.

### Jennys vurderinger
- Før noe ble endret, ba Jenny om en kopi på PC-en, slik at alt kunne gjenopprettes.
- Hun avviste forslaget om å committe og pushe selv, og ba KI-en kjøre stegene. Som i #38 styrte og godkjente hun hvert steg, og lot KI-en utføre de mekaniske stegene.
- Hun godkjente pushen eksplisitt da sikkerhetssjekken på PC-en krevde det.

### Resultat
- Sikkerhetskopi: `sikkerhetskopi\G22-2026-12-06-før-40.bundle` i repomappen på Jennys PC, kontrollert med git og holdt utenfor commits.
- 1a42e69 (Jennys git-identitet) på grenen `jenny/40-doble-eksempeloppdrag`, tre filer:
  - `app/seed.py`: rettingen i `bytt_ut_eksempeloppdrag`.
  - `tests/test_seed_og_admin.py`: `test_ny_seed_etter_slettet_testkonto_gir_ikke_doble_oppdrag`, som feiler uten rettingen (`assert 2 == 1`).
  - `deferred-work.md`: punktet er ført som løst.
- Testsuiten i skyen: 2080 bestått.
- PR #45 med `Closes #40`, kvehei som reviewer og Jenny som assignee. Alle fire CI-jobbene er grønne.

### Åpne punkter
Ingen.
