# BMAD-integrasjon for Codex

## 2026-12-02 kl. 16:58 — Heidi

### Oppgave

Legg til offisiell Codex-støtte i prosjektets BMAD 6.12.4, slik at gruppen kan veksle mellom Codex og Claude Code.

### Plan

- Ta en lokal sikkerhetskopi og kjør den versjonslåste installatøren i en midlertidig kopi.
- Overfør Codex-skillene og nødvendig manifestmetadata. Forankre prosjektreglene i AGENTS.md.
- Kontroller skill-oppdagelse og sammenlign arbeidskopien med sikkerhetskopien.

### Resultat

Installatøren genererte 29 offisielle Codex-skills. Codex CLI finner bmad-help og laster prosjektreglene fra AGENTS.md. Eksisterende Claude Code-skills er bevart og samsvarer med installatørens resultat. Begge oppsettene bruker samme BMAD-konfigurasjon og sprintstatus. De lokale endringene til story 4.2 samsvarer med sikkerhetskopien. Arbeidet ligger ukommittert til godkjenning.

### Åpne punkter

Ingen.
