# Refleksjonsrapporten og innleveringstaggen

## 2026-12-15 kl. 11:45 — Jenny

### Oppgave
Jenny lastet opp den offisielle malen for refleksjonsrapporten 7. desember og ba Claude skrive et utkast etter malen, ut fra repoet, KI-loggene, retroene og PR-ene. Rapporten ble oppdatert fortløpende etter hvert som oppgavene ble ferdige, og ble gjort ferdig 15. desember. Til slutt ba Jenny om én siste PR og om taggen `innlevering-2026-12-15` på `main`, etter at hun og Heidi hadde avtalt at `main` fryses og at ingenting mer skal flettes.

### Hva KI-en foreslo
- Claude skrev utkastet i et Claude-dokument som gruppen kunne redigere og kommentere direkte. Der Claude ikke kunne vite svaret, satte Claude inn [FYLL INN] (gruppen skriver selv) og [GJETNING] (ubekreftet), i stedet for å dikte opp opplevelser eller bidrag.
- Claude oppdaterte fakta underveis mot repoet (antall commits, PR-er og review, PRD-versjon, service.py-oppdelingen, klikktesten og NVDA-runden i produksjon).
- Claude ble benyttet til strukturering og språklig bearbeiding av teksten. Dette omfattet forslag til å redusere ordomfanget gjennom målrettede forkortinger av enkeltavsnitt, med ordtelling etter hver gjennomgang. Verktøyet bidro også med forslag til å knytte refleksjonene til relevant pensumlitteratur og tydeliggjøre sammenhengen mellom hendelser, årsaker og egne vurderinger.
- Claude laget eksportene til slutt: markdown i malens format, Word og PDF.
- For innleveringen foreslo Claude å ikke legge rapport-PDF-en i repoet, fordi repoet er offentlig og PDF-en har studentnumre og e-postadresser. I leveransekontrollen foreslo Claude å skrive at taggen peker på innleveringscommiten, fordi en commit ikke kan inneholde sin egen hash.

### Jennys vurderinger
- Claude anbefalte å la teksten stå så nær fristen, men hun ba likevel om forslag som gjorde deler av 3.3 og 4.1 mer analyserende enn beskrivende, og vurderte hvert forslag selv.
- Et forslag i 3.3 der Claude tolket årsaken til noe som skjedde i gruppa, godtok hun ikke før Heidi hadde svart på om tolkningen stemte.
- Hun rettet faktaene om gruppen: Reika og Anders deltok bare i product briefen, briefen ble laget av alle fire sammen, Heidi oppdaterte den etter tilbakemelding fra sensor, og gruppen brukte bare Teams. Det skal stå nøytralt og uten skyld, og det er ikke skrevet refleksjon for dem.
- Hun rettet framstillingen av PR #42: hun flettet den selv som et bevisst valg, og sendte etter det PR-ene sine til review for å få mer samarbeid.
- Hun skrev selv avsnittet «Bruk av KI i refleksjonsnotatet» i 5.2, som erstattet Claudes setning om det samme.
- Hun ba om færre datoer, satte målet til 4 200–4 500 ord, og godtok eller avviste kuttene ett og ett. Hun lot blant annet foreslåtte kutt i 2.2 og 2.3 stå urørt, og ville beholde setningen i 5.2 om at KI-bruk skal være åpen og punkt 5 i 7.1.
- Hun la tilbake lærdommen «KI-ens påstander må derfor kontrolleres.» i 3.3 etter at et kutt hadde tatt den bort.
- Hun valgte bare fornavn i 7.4, fordi fullt navn står i gruppeinformasjonen øverst.
- Hun avklarte at referansestil ikke er et krav i emnet, så kapittelhenvisninger til pensumboka holder.
- Hun skrev sin egen del av 7.4 direkte i dokumentet. Claude endret ikke teksten hennes uten at hun ba om det.
- Hun bestemte at rapporten er ferdig 15. desember («vi ser oss ferdig»).
- Hun og Heidi avtalte å fryse `main` før taggen. Hun valgte å ikke legge rapport-PDF-en i repoet.

### Resultat
- Endelig rapport: 4 971 ord (kapittel 2–7: 4 854), innenfor 3 000–5 000. Ingen [FYLL INN], [GJETNING] eller åpne forslag står igjen. Den leveres i Wiseflow og ligger ikke i repoet.
- Leveransekontrollen (`docs/tester/leveransekontroll.md`) har et nytt avsnitt om innleveringen: `main` er frosset, og taggen `innlevering-2026-12-15` peker på innleveringscommiten.
- Taggen ble først pushet på `d47b219` (PR #74). Etter at Jenny krysset av de to siste punktene i `issues.md` direkte på `main` (`bfe9a7b`) og rapporten ble oppdatert mot den versjonen, valgte hun å flytte taggen til den siste commiten på `main`, med rettet tekst i leveransekontrollen. Den gamle plasseringen ligger i sikkerhetskopien `sikkerhetskopi/G22-2026-12-15-for-tagflytting.bundle` på PC-en hennes.
- `issues.md` er oppdatert: punktene om rapporten, OpenRouter i produksjon og sluttkontrollen (#37) er løst.

### Åpne punkter
- Heidi godkjenner og fletter denne PR-en. Deretter lages taggen `innlevering-2026-12-15` på den nye commiten på `main` og pushes.
- Rapporten lastes opp i Wiseflow (den endelige PDF-en, ikke v3).
