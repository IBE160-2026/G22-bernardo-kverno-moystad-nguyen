# Story 4.5 – Slette egen konto

## 2026-12-03 kl. 13:33 — Heidi

### Oppgave
«bmad - build story 4.5»: brukeren skal kunne slette sin egen konto med passord. Personopplysningene fjernes, men den andre partens dokumenterte erfaring blir stående (FR-4). Kjørt uten godkjenning underveis etter fullmakten for Epic 4, med fletting og deploy når CI er grønn.

### Plan
- bmad-build: epic-4-konteksten og continuity fra 4.4, kartlegging av identity, oppdrag, profil, admin og seed, og specen [spec-4-5-slette-egen-konto.md](../../_bmad-output/implementation-artifacts/spec-4-5-slette-egen-konto.md). Specen er på omtrent 3 000 tokens og beholdt hel (beslutning ført i specen).
- Beslutninger (anbefalt, delegert):
  - Feil passord teller i sperren fra FR-2.
  - En `Konflikt` under slettingen ruller alt tilbake og gir egen feilmelding.
  - Profilen til en slettet bruker gir 410.
  - To samtidige innsendinger gir samme svar som en vellykket sletting.
- Implementert av en subagent. Så review i tre lag (blind, kanttilfeller, verifisering), 8 patcher, og full verifisering.
- PR #24 → grønn CI → fletting → grønn deploy → sprintstatus `done`.

### Resultat
- **`/profil/slett`:** siden følger mockupen `key-slett-konto.html`. Gravsteinen beholder id-en, personfeltene settes til NULL, og alle sesjoner og innloggingsforsøk slettes.
- **`profil.service.slett_konto`:** én transaksjon. Først `identity.slett_personopplysninger`, så `oppdrag.behandle_slettet_konto` med tabellen i FR-4. `hjelperen_gar` kalles med `arsak="slettet"`, og en sluttsjekk mot samtidige endringer gir `Konflikt`.
- **Slettet profil:** gir 410 med «Denne brukeren har slettet kontoen sin.».
- **Admin:** `app.admin slett-konto <e-post>` bruker den samme funksjonen.
- **Utsatte punkter løst:** to punkter fra 3.1 og 3.4 i `deferred-work.md`. Barneradene slettes før oppdragene, og hjelper-fanen filtrerer bort `slettet`.
- **Tester:**
  - Ny fil `tests/profil/test_slette_konto.py`, med hele FR-4-tabellen via siden og via admin, rollback, samtidighet og sperre.
  - Admin-tester og fire nye T1-sider.
  - Resultat: 1 894 tester grønne på SQLite og 347 i Chromium. CI er grønn, også Postgres 17.
- **Review:** 14 funn. 8 rettet, 5 avvist med begrunnelse og 1 falskt. Alt står i triage-loggen i specen.
- **Commits:**
  - `4209eae`: storyen.
  - `d6740c3`: fletting av PR #24. CI og Deploy grønne, med røyktest.
  - `c2652b4`: sprintstatus `done` og `epic-4: done`. Alle stories i Epic 4 er ferdige.
- **Lukket i `issues.md`:** de to 4.5-punktene fra 3.1 og 3.4.

### Åpne punkter
- Manuell tastatursjekk av «Slett konto» (passordfelt, «Vis passord», feiloppsummering), utsatt til 6.1.
- Testkontoen i produksjon (AR-10) kan nå slettes med «Slett konto» eller `app.admin slett-konto` når den ikke trengs lenger. Det er ikke gjort, fordi det endrer produksjonsdata.
- Seed etter at en testkonto med utførte oppdrag er slettet, gir doble eksempeloppdrag (`deferred-work.md`, low).
- Epic 4 er ferdig: valgfri retrospektiv. Spør Heidi før Epic 5 bygges uten godkjenning.
