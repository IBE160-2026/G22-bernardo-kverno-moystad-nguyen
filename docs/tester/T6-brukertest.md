# T6 – Brukertest med personer utenfor gruppen

**Dato** 2. og 3. desember 2026. **Krav** SM-4, FR-5, NFR-6, NFR-7 og UX-DR32.

**Miljø** Produksjonsappen på Vercel. Heidi sendte lenken til tre testpersoner utenfor gruppen. Hver av dem registrerte en fiktiv bruker på egen mobil, la ut et oppdrag og tok et oppdrag. Det ble ikke lagret ekte personopplysninger om testpersonene i appen.

## Testpersoner og resultat

| | Alder og erfaring | Enhet og nettleser | Dato | Tid for hele runden | Ord eller steg de ikke forsto |
| --- | --- | --- | --- | --- | --- |
| TP1 | 57 år, lite vant med apper | iPhone, Safari | 2. desember | 2,5 min | Ingen |
| TP2 | 30-årene | Android, Chrome | 2. desember | 2 min | Ingen |
| TP3 | 30-årene | Android, Chrome | 3. desember | 2 min | Ingen |

Alle tre registrerte seg, la ut et oppdrag (UJ-1 steg 1–3) og tok et oppdrag uten hjelp. Ingen brukte nettbrett, så spørsmålet om to steg også på nettbrett (EXPERIENCE.md) er ikke besvart av denne testen.

## Tidsmåling

SM-4 måler tiden fra testpersonen trykker «Legg ut oppdrag» til oppdraget er publisert. Den tiden ble ikke målt for seg. Tidene i tabellen gjelder hele runden: registrering, utlegging av oppdraget og å ta et oppdrag.

- **TP2 og TP3:** Hele runden tok 2 minutter. Utleggingen var en del av runden og tok derfor kortere tid enn 2 minutter.
- **TP1:** Hele runden tok 2,5 minutter. Registreringen har seks felt, og runden omfattet også å ta et oppdrag, så utleggingen tok kortere tid enn 2,5 minutter. Testen viser ikke om den var under 2 minutter.

## Konklusjon

**Funn** Ingen av testpersonene stusset over ord eller steg. **Retting** Ikke nødvendig.

Kravet om minst to testpersoner utenfor gruppen, der minst én er over 60 år eller lite vant med apper, er oppfylt. Alle brukte mobil. SM-4 er påvist for TP2 og TP3. For TP1, som er testpersonen som er lite vant med apper, er utleggingen ikke målt for seg. Målet på under to minutter er derfor sannsynlig, men ikke påvist. **Begrensning i metoden** Tiden ble ikke tatt per steg, og versjonene av telefon og nettleser ble ikke notert.

**Vurdering** Gruppen godtok 4. desember 2026 resultatet med tiden for hele runden. Story 6.2 er satt til ferdig, og begrensningen over gjelder fortsatt.
