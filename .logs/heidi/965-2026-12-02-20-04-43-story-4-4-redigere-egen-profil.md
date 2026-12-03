# Story 4.4 – Redigere egen profil

## 2026-12-02 kl. 20:04 — Heidi

### Oppgave
Heidi ba om `bmad-build` for story 4.4 «Redigere egen profil» (FR-22, Bør) i worktreen `g22-4-4` på branchen `story/4-4-redigere-egen-profil`. Epic 4 kjøres autonomt: anbefalte valg tas uten godkjenning, og hver story går til merge og deploy når CI er grønn.

### Plan
- Spec: [spec-4-4-redigere-egen-profil.md](../../_bmad-output/implementation-artifacts/spec-4-4-redigere-egen-profil.md). Epic-konteksten og spec 4.3 ble lest som grunnlag.
- Delegerte beslutninger står i specen: telefonnummeret trenger ikke være unikt, ved samtidige lagringer vinner siste skriving, og specen beholdes hel selv om den er over 1 600 tokens.
- En underagent implementerte. Tre reviewere (Blind Hunter, Edge Case Hunter og Verification Gap) kjørte parallelt. Funnene ble vurdert, og 8 rettinger ble gjort.

### Resultat
- `/profil/rediger` (GET/POST) i `app/profil/routes.py` med `rediger.html`. Den endrer bare innlogget brukers «om meg», postnummer og telefon.
- Valideringen gjenbruker reglene fra registreringen (`_sjekk_telefon`, `_sjekk_postnummer`). Tom «om meg» lagres som NULL.
- `EgneOpplysninger` og `oppdater_profil` i `app/identity/service.py`. Kvitteringen er `profil_oppdatert`, og teksten for 500 tegn ligger i `domene.fritekst_for_lang`.
- «Rediger profil» på egen profil er nå en lenke. Ingen migrering, fordi `bruker.om_meg` kom med 0008.
- Testene:
  - Ny `tests/profil/test_rediger_profil.py` dekker hver rad i matrisen, telefonen ved Hjelper valgt og Utført, NUL, `aria-describedby` og `data-*`.
  - AR-24- og FR-16-testene har «Rediger profil» som eneste unntak.
  - T1 har tre nye sider.
- README har en gjennomgang med Jonas, med de opprinnelige verdiene, fordi seed ikke tilbakestiller profiler.
- Commits `b92b5dd` (story) og `CI: start sjekkene for PR #23` (tom commit, fordi CI ikke startet av seg selv).
- Lokalt besto 1 863 tester på SQLite og 335 i T1.
- CI på PR #23 ble grønn: SQLite, Postgres, T1 og gitleaks. Gitleaks feilet først fordi Docker ikke fikk hentet imaget fra ghcr.io (`EOF`, ingen funn), og den besto da jobben ble kjørt på nytt.
- Sprintstatus er `review`, og specen er `done`.
- `gh pr merge 23` ble avvist av tillatelsessystemet i Claude Code (auto mode). PR #23 er derfor ikke merget, deployen er ikke fulgt, og sprintstatus er ikke satt til `done`.

### Åpne punkter
- Merge PR #23, følg deployen og sett `4-4-redigere-egen-profil-bør` til `done` i sprintstatus. Merge ble avvist av tillatelsessystemet.
- Manuell tastatursjekk av «Rediger profil» (feltene, telleren, poststedet og feiloppsummeringen), utsatt til 6.1.

## 2026-12-03 kl. 12:18 — Heidi

### Oppgave
Heidi ba om å merge PR #23 og følge deployen.

### Plan
- Merge PR #23, vente på Deploy og CI på main, og sette story 4.4 til `done` i sprintstatus.

### Resultat
- PR #23 ble merget som `c67be53`.
- Deploy (5 min 15 s) og CI (4 min 7 s) på main ble grønne.
- Sprintstatus `4-4-redigere-egen-profil-bør: done` i `03dec97`.
- Loggcommitene fra 4.3 og 4.4 lå bare lokalt. De er rebaset oppå origin/main og pushet sammen med sprintstatus.
- Punktet om merge, deploy og sprintstatus i `issues.md` er lukket.

### Åpne punkter
- Manuell tastatursjekk av «Rediger profil», utsatt til 6.1. Den står allerede i `issues.md`.
