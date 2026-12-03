"""Regler for oppdrag (FR-5–FR-9, FR-12–FR-20, NFR-11, AD-2, AD-3, AD-16).

- `valider_oppdrag`: feltreglene for både utlegging og redigering. Alle
  feltfeil samles i én `RegelBrudd`, i feltrekkefølgen beskrivelse, bilde,
  bildetekst, tittel, kategori, postnummer, dato, klokkeslett, tilbud, beløp
  (NFR-10).
- `tolk_bildevalg` (FR-27, AD-18): ny fil, beholdt bilde (`bilde_beholdt`),
  «Fjern bildet» og en fil som gikk tapt ved utløpt innlogging (AD-7) blir et
  `Bildevalg`. Ruta kaller den før transaksjonen, så et
  stort bilde ikke dekodes mens databasen er låst. Den kaster aldri; en ugyldig
  fil blir `feil`, som `valider_oppdrag` legger inn ved `bilde`.
- `opprett_oppdrag`: innsettingen kjører i `begin_nested()`, også bildet, og en
  `skjema_id` som finnes fra før, gir `Duplikat` til oppdraget som finnes
  (AD-2, NFR-5).
- `rediger_oppdrag` (FR-6, FR-8): bare oppdragsgiveren og bare ved `apen`. Én
  betinget `UPDATE` lagrer endringen, øker `versjon` og setter
  `vesentlig_endret` når tidspunkt, beløp eller postnummer faktisk endres
  (AD-2, AD-3). Etter den lagres, byttes eller slettes bildet, eller
  bildeteksten oppdateres. Bildet setter aldri `vesentlig_endret` (FR-27).
  `hent_eget_oppdrag` og `skjemaverdier_for` gir skjemaet.
- `slett_bilde` sletter bildet til et oppdrag (fjerning ved redigering, og oppdrag
  som beholdes når en konto slettes, story 4.5). `hent_bilde` gir én av JPEG-ene etter tilgangsregelen i FR-9.
- `avbryt_oppdrag` (FR-7): `endre_status` fra `apen` eller `hjelper_valgt`.
- `behandle_slettet_konto` (FR-4, AD-8, story 4.5): tabellen i FR-4 for en konto som slettes.
  Samtalene der brukeren er part slettes først, med alle meldingene (story 7.1, AD-19).
  Egne Åpne og Avbrutte slettes med barna, egne med Hjelper valgt avbrytes, bildet slettes på
  egne som beholdes, `hjelperen_gar(slettet)` der brukeren er valgt hjelper, og meldte interesser
  og mottatte tilbakemeldinger slettes. `profil/service.slett_konto` kaller den.
- `endre_status`: eneste sted `oppdrag.status` endres (AD-2). Én betinget
  `UPDATE` som også øker `versjon`, og som setter `valgt_hjelper_id` når den er gitt.
  Med `valgt_hjelper` står hjelperen i `WHERE`, og med `nullstill_valgt_hjelper` settes
  kolonnen til `NULL` (story 3.4). Endres 0 rader, avgjør `_avvis` om det er `FinnesIkke`,
  «Tidspunktet er passert.» eller `Konflikt`.
- `velg_hjelper` (FR-15, AD-2, story 3.3): `endre_status(apen → hjelper_valgt)` med
  hjelperen, og etter den sjekken av at hjelperen har meldt interesse. `kan_velges`
  gir hjelperen til bekreftelsessiden, med de samme 404-reglene.
- `hjelperen_gar` (FR-17, AD-2, story 3.4): eneste overgang `hjelper_valgt → apen`. Den
  betingede `UPDATE`-en i `endre_status` nullstiller `valgt_hjelper_id`, og etter den skrives
  raden i `tidligere_hjelper`, og den valgte hjelperens interesse slettes, mens de andre står.
  `fjern_hjelper` (oppdragsgiveren, `fjernet`) og `trekk_seg` (valgt hjelper, `trakk_seg`)
  kaller den, og `behandle_slettet_konto` (FR-4, story 4.5) kaller den med `slettet`. `kan_fjerne` og `kan_trekke_seg` gir
  bekreftelsessidene med de samme 404-reglene. `er_fjernet` er eneste regel for «fjernet»
  (FR-12, AD-3), brukt av `meld_interesse` og av `interessevalg` gjennom ruta.
- `marker_utfort` (FR-19, AD-2, story 4.1): `endre_status(hjelper_valgt → utfort)` med hvem og
  når i `WHERE` (`ekstra_vilkar`): oppdragsgiveren når tidspunktet er passert (`utgatt`), og valgt
  hjelper fra kl. 00:00 norsk tid på datoen (`hjelper_kan_markere`, `tid.neste_midnatt`). Avvisninger
  går gjennom `_avvis` med `bruker_id`. `kan_markere_utfort` er den samme regelen for visningen,
  `utfort_fra` gir datoteksten, og `kan_markere` gir bekreftelsessiden med 404-reglene.
- `gi_tilbakemelding` (FR-20, AD-2, story 4.2): tilgang, status, motpart og tidligere innsending
  før feltvalidering, og så innsettingen i `begin_nested()`. Mottakeren er alltid den andre
  parten (`motpart_id`), aldri en verdi fra skjemaet. `gitt_tilbakemelding` gir den gitte
  tilbakemeldingen som `TilbakemeldingVisning`, og `skal_gi_tilbakemelding` er eneste regel for
  skjemaet i detaljene og merket «Gi tilbakemelding» (FR-18, AD-3).
- `telefon_for_motpart` (FR-16, AD-3, AD-16): eneste vei til et telefonnummer i en
  mal, som `Telefonkort`, bare for oppdragsgiveren og valgt hjelper ved Hjelper valgt
  og Utført. `telefon_visning` gir «410 00 003».
- `meld_interesse` og `trekk_interesse` (FR-12, FR-13, AD-2): en betinget `UPDATE`
  av `versjon` først, så sjekkes «fjernet» og interessen settes inn (SAVEPOINT), eller
  den slettes. `meld_interesse` finner eller lager samtalen og legger inn en ikke-tom melding som
  første melding i samme transaksjon (story 7.1, FR-28, AD-19). `trekk_interesse` sletter ikke
  samtalen. `har_interesse` og `interessevalg` gir det detaljene viser nederst.
- `meldt_for_endring` (FR-6, AD-3): eneste regel for «Meldt før endring» og for
  merket «Oppdraget er endret etter at du meldte interesse». `interesserte` (FR-14)
  gir lista til oppdragsgiveren, eldste først, med `Interessert` og et fast antall
  spørringer. `interessen_er_endret` gir merket i detaljene til den interesserte.
- `hjelper_med` (FR-18): radene i «Oppdrag jeg hjelper med», der brukeren har interesse,
  er valgt hjelper eller har en rad i `tidligere_hjelper` (story 3.4), med én situasjon per
  oppdrag fra `situasjon_hjelper` (den nyeste raden gjelder) og merket fra `merker_hjelper`.
  Situasjonene er ikke merker.
- `hent_for_visning`: det malene får vite om et oppdrag, etter tilgangsregelen
  i FR-9, med `BildeInfo` når oppdraget har bilde. Aldri telefon, e-post eller
  fødselsdato (AD-16), og aldri binærdata.
- `utgatt`: eneste definisjon av «tidspunktet er passert» (FR-8, AD-3). Brukes
  av `endre_status`, `meld_interesse`, `trekk_interesse`, `interessevalg`,
  `situasjon_hjelper`, `ledige_oppdrag`, `merker_lagt_ut`, `merker_hjelper` og
  `marker_utfort`.
- `lagt_ut_av`: radene i «Mine oppdrag» med merkene fra `merker_lagt_ut`, antallet
  interesserte på åpne oppdrag og navnet på hjelperen ved Hjelper valgt og Utført (FR-18).
  `merker_lagt_ut` gir «Hjelperen trakk seg» (regelen `hjelperen_trakk_seg`, nyeste rad i
  `tidligere_hjelper`), «Velg hjelper» og «Tidspunktet er passert», i den rekkefølgen
  (story 3.5), «Er jobben gjort?» ved Hjelper valgt når tidspunktet er passert (story 4.1), og
  «Gi tilbakemelding» ved Utført (story 4.2). `merker_hjelper` gir de to siste merkene til valgt
  hjelper («Du er valgt» og «Utført»).
- Gruppene (FR-18, story 3.5): `gruppe_lagt_ut` og `gruppe_hjelper` gir «Trenger handling»,
  «Pågår» eller «Ferdige» (radenes `gruppe`), `sorter_i_grupper` gir `Gruppe`-ene i den
  rekkefølgen uten tomme grupper, og `standardfane` velger fanen uten `?fane=`.
  `antall_trenger_handling` teller radene med minst ett merke i begge fanene (FR-8, FR-18,
  NFR-11, AR-13, AD-3). Ingenting av dette lagres. Menykroken `menytall` gir det tallet og
  antall uleste meldinger (`meldinger.antall_uleste`) som `Menytall` (FR-29, AD-19, story 7.2).
- `ledige_oppdrag`: kortene i oversikten (FR-10, FR-11), med `bildeversjon` når
  oppdraget har bilde, uten å lese binærkolonnene. `erfaring`: fullførte
  oppdrag som hjelper, til oppdragsgiverblokken, interessertlista og profilen
  (FR-9, FR-14, FR-21, AR-13).

Funksjonene her committer aldri. Ruta eier transaksjonen (AD-17).
"""

from __future__ import annotations

import secrets
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from sqlalchemy import ColumnElement, Exists, and_, case, delete, func, literal, not_, null, or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core import domene, klokke, tid
from app.core.db import UtcDateTime, laas_gir_konflikt
from app.core.feil import Duplikat, FinnesIkke, IngenTilgang, Konflikt, RegelBrudd
from app.core.postnummer import finnes as postnummer_finnes
from app.core.postnummer import normaliser_postnummer, poststed
from app.identity.service import (
    POSTNUMMER_UKJENT,
    SKRIV_POSTNUMMER,
    SLETTET_BRUKER,
    OffentligBruker,
    hent_aktivt_visningsnavn_med_laas,
    hent_offentlige_brukere,
    hent_telefon,
)
from app.oppdrag import bilde as bildebehandling
from app.oppdrag import meldinger
from app.oppdrag.bilde import (
    BILDETEKST_FOR_KORT,
    BILDETEKST_FOR_LANG,
    SKRIV_BILDETEKST,
    Bilde,
)
from app.oppdrag.models import ARSAKER, Interesse, Oppdrag, Oppdragsbilde, TidligereHjelper, Tilbakemelding

# Feiltekstene står ordrett i EXPERIENCE.md § Feiltekster ved felt (FR-5).
SKRIV_BESKRIVELSE = "Skriv hva du trenger hjelp til."
BESKRIVELSE_FOR_KORT = "Skriv minst 10 tegn."
SKRIV_TITTEL = "Skriv en tittel."
TITTEL_FOR_KORT = "Tittelen må ha minst 3 tegn."
TITTEL_FOR_LANG = "Tittelen kan ha høyst 80 tegn."
VELG_KATEGORI = "Velg en kategori."
VELG_TILBUD = "Velg beløp eller uten betaling."
BELOP_FEIL = "Skriv et beløp fra 1 til 10 000 kr, i hele kroner."
KONFLIKT = "Oppdraget er endret. Last siden på nytt."
# Ved bildet når en ny fil gikk tapt ved utløpt innlogging (AD-7, FR-27, EXPERIENCE.md § Feiltekster ved felt).
VELG_BILDET_PA_NYTT = "Velg bildet på nytt."
# Handlingsmerket på egne utgåtte oppdrag, ordrett fra FR-18 (EXPERIENCE.md § Merker).
TIDSPUNKTET_ER_PASSERT = "Tidspunktet er passert"
# Feilmeldingen når en handling krever at tidspunktet ikke er passert (FR-8, FR-13,
# FR-15, story 3.1). Uten «Last siden på nytt», fordi en ny lasting ikke hjelper.
PASSERT = "Tidspunktet er passert."
# Handlingsmerket hos den interesserte, ordrett fra FR-6 og FR-18 og aldri forkortet
# (EXPERIENCE.md § Ordrette tekster fra PRD).
ENDRET_ETTER_INTERESSE = "Oppdraget er endret etter at du meldte interesse"
# Feilteksten ved stjernene, ordrett fra EXPERIENCE.md § Feiltekster ved felt (FR-20).
VELG_STJERNER = "Velg antall stjerner."

TILBUD = frozenset({"belop", "uten"})

# Lovlige statusoverganger (AD-2, PRD §4.0). Andre gir `ValueError`.
OVERGANGER: frozenset[tuple[str, str]] = frozenset(
    {
        ("apen", "hjelper_valgt"),
        ("apen", "avbrutt"),
        ("hjelper_valgt", "apen"),
        ("hjelper_valgt", "utfort"),
        ("hjelper_valgt", "avbrutt"),
    }
)


def beskrivelse_for_lang(antall: int) -> str:
    return f"Beskrivelsen kan ha høyst {domene.BESKRIVELSE_MAKS} tegn. Nå har den {antall}."


def melding_for_lang(antall: int) -> str:
    """Feiltekst ved meldingen og kommentaren (FR-12, FR-20), fra `domene.fritekst_for_lang`."""
    return domene.fritekst_for_lang(antall)


def detaljer_url(oppdrag_id: int) -> str:
    """Stien til detaljene, lik `app.url_path_for("oppdrag.detaljer", id=...)`."""
    return f"/oppdrag/{oppdrag_id}"


def utgatt(tidspunkt: Any, *, na: datetime | None = None) -> Any:
    """Om tidspunktet er passert: `tidspunkt <= na` (FR-8, AD-3).

    Eneste definisjon av «utgått». Med en `datetime` gir den `bool`, og med
    kolonnen `Oppdrag.tidspunkt` et SQL-uttrykk, så spørringene og merket i
    «Mine oppdrag» (2.4) bruker samme grense. Uten `na` brukes `klokke.na()`.
    """
    return tidspunkt <= (klokke.na() if na is None else na)


def ikke_utgatt(na: datetime | None = None) -> ColumnElement[bool]:
    """SQL-vilkåret for oppdrag der tidspunktet ikke er passert (`NOT utgatt`)."""
    return not_(utgatt(Oppdrag.tidspunkt, na=na))


def ny_skjema_id() -> str:
    """Engangsnøkkelen i skjemaet «Nytt oppdrag» (AD-2). 22 tegn fra `[A-Za-z0-9_-]`."""
    return secrets.token_urlsafe(16)


# ---------- status (AD-2) ----------


def _avvis(
    db: Session,
    oppdrag_id: int,
    *,
    na: datetime,
    eier_id: int | None = None,
    bruker_id: int | None = None,
    hjelper_id: int | None = None,
    ikke_passert: bool = False,
) -> Exception:
    """Hvorfor en betinget `UPDATE` endret 0 rader: lesingen etter (AD-2).

    Gir unntaket, som kalleren kaster:
    - `FinnesIkke` når raden mangler, når `eier_id` er gitt og ikke er eieren, eller når
      status ikke er `apen` og `bruker_id` verken er eier eller valgt hjelper (FR-9). En
      303 til detaljer brukeren ikke kan se, ville gitt 404 og latt feilmeldingen ligge.
    - `FinnesIkke` når `hjelper_id` er gitt (handlingen krever at brukeren er valgt hjelper,
      story 3.4) og brukeren verken er valgt hjelper eller, ved Åpen, har gått fra oppdraget
      (en rad i `tidligere_hjelper`). Den som trakk seg eller ble fjernet i en annen fane, får
      altså `Konflikt`, og alle andre 404.
    - `Konflikt(PASSERT)` når `ikke_passert` er sann, status er `apen` og tidspunktet er
      passert regnet fra `na` (FR-8, FR-13).
    - Ellers `Konflikt(KONFLIKT)`: noen har endret raden, eller handlingen er avvist
      (eget oppdrag, interesse finnes fra før), «bare første teller» (UJ-1).
    """
    rad = db.execute(
        select(
            Oppdrag.oppdragsgiver_id, Oppdrag.valgt_hjelper_id, Oppdrag.status, Oppdrag.tidspunkt
        ).where(Oppdrag.id == oppdrag_id)
    ).first()
    if rad is None:
        return FinnesIkke()
    if eier_id is not None and rad.oppdragsgiver_id != eier_id:
        return FinnesIkke()
    if (
        bruker_id is not None
        and rad.status != "apen"
        and bruker_id not in (rad.oppdragsgiver_id, rad.valgt_hjelper_id)
    ):
        return FinnesIkke()
    if hjelper_id is not None and rad.valgt_hjelper_id != hjelper_id:
        if rad.status != "apen" or not _har_gatt(db, oppdrag_id, hjelper_id):
            return FinnesIkke()
    if ikke_passert and rad.status == "apen" and utgatt(rad.tidspunkt, na=na):
        return Konflikt(PASSERT, detaljer_url(oppdrag_id))
    return Konflikt(KONFLIKT, detaljer_url(oppdrag_id))


def endre_status(
    db: Session,
    oppdrag_id: int,
    *,
    fra: str | Iterable[str],
    til: str,
    oppdragsgiver_id: int | None = None,
    ikke_passert: bool = False,
    valgt_hjelper_id: int | None = None,
    valgt_hjelper: int | None = None,
    nullstill_valgt_hjelper: bool = False,
    ekstra_vilkar: ColumnElement[bool] | None = None,
    bruker_id: int | None = None,
) -> None:
    """Endrer status med én betinget `UPDATE` og øker `versjon` (AD-2).

    `WHERE` har `id`, `status IN fra`, eier når `oppdragsgiver_id` er gitt,
    `valgt_hjelper_id = valgt_hjelper` når `valgt_hjelper` er gitt (story 3.4),
    `NOT utgatt(tidspunkt)` når `ikke_passert` er sann, og `ekstra_vilkar` når det er gitt
    (hvem som kan markere utført og når, story 4.1). `bruker_id` er brukeren som handler, og
    går til `_avvis`, så en som ikke er part, får `FinnesIkke` når status ikke er Åpen
    (FR-9). Uten de to er alt som før. Med `valgt_hjelper_id` settes
    hjelperen i samme `UPDATE` (FR-15, story 3.3), og med `nullstill_valgt_hjelper` settes
    den til `NULL` (FR-17, story 3.4). Uten noen av dem røres ikke kolonnen, så et
    avbrudd fra Hjelper valgt beholder hjelperen (FR-7). En overgang som ikke står i
    `OVERGANGER`, og både `valgt_hjelper_id` og `nullstill_valgt_hjelper`, gir `ValueError`.
    Endres ingen rad, avgjør `_avvis`: finnes den ikke, eller har den en annen eier, gir
    det `FinnesIkke`. Uten eier og med `valgt_hjelper` gir en bruker som ikke er part
    (`hjelper_id` i `_avvis`) også `FinnesIkke`. Er den åpen og tidspunktet passert (bare
    med `ikke_passert`), gir det `Konflikt` med «Tidspunktet er passert.» (story 3.1).
    Ellers har noen endret den, og det gir `Konflikt`.
    """
    fra_ = (fra,) if isinstance(fra, str) else tuple(fra)
    if not fra_:
        raise ValueError("endre_status krever minst én fra-status.")
    for status in fra_:
        if (status, til) not in OVERGANGER:
            raise ValueError(f"Ulovlig statusovergang: {status} → {til}")
    if valgt_hjelper_id is not None and nullstill_valgt_hjelper:
        raise ValueError("valgt_hjelper_id og nullstill_valgt_hjelper kan ikke brukes samtidig.")

    na = klokke.na()
    vilkar = [Oppdrag.id == oppdrag_id, Oppdrag.status.in_(fra_)]
    if oppdragsgiver_id is not None:
        vilkar.append(Oppdrag.oppdragsgiver_id == oppdragsgiver_id)
    if valgt_hjelper is not None:
        vilkar.append(Oppdrag.valgt_hjelper_id == valgt_hjelper)
    if ikke_passert:
        vilkar.append(ikke_utgatt(na))
    if ekstra_vilkar is not None:
        vilkar.append(ekstra_vilkar)
    verdier: dict[str, Any] = {"status": til, "versjon": Oppdrag.versjon + 1}
    if valgt_hjelper_id is not None:
        verdier["valgt_hjelper_id"] = valgt_hjelper_id
    if nullstill_valgt_hjelper:
        verdier["valgt_hjelper_id"] = None
    resultat = db.execute(
        update(Oppdrag)
        .where(*vilkar)
        .values(**verdier)
        .execution_options(synchronize_session="fetch")
    )
    if resultat.rowcount == 1:
        return
    raise _avvis(
        db,
        oppdrag_id,
        na=na,
        eier_id=oppdragsgiver_id,
        bruker_id=bruker_id,
        hjelper_id=valgt_hjelper if oppdragsgiver_id is None else None,
        ikke_passert=ikke_passert,
    )


# ---------- interesse (FR-12, FR-13, AD-2) ----------


def har_interesse(db: Session, oppdrag_id: int, bruker_id: int) -> bool:
    """Om brukeren har meldt interesse for oppdraget (FR-12)."""
    return (
        db.scalar(
            select(Interesse.id).where(
                Interesse.oppdrag_id == oppdrag_id, Interesse.bruker_id == bruker_id
            )
        )
        is not None
    )


def _kan_meldes(oppdrag_id: int, bruker_id: int, na: datetime) -> list[ColumnElement[bool]]:
    """Vilkårene i `WHERE` for å melde interesse: åpen, ikke passert, ikke eget (FR-8, FR-12)."""
    return [
        Oppdrag.id == oppdrag_id,
        Oppdrag.status == "apen",
        Oppdrag.oppdragsgiver_id != bruker_id,
        ikke_utgatt(na),
    ]


def meld_interesse(
    db: Session, oppdrag_id: int, *, bruker_id: int, melding: str | None
) -> None:
    """Melder interesse for et åpent oppdrag som ikke er passert (FR-12, NFR-5, AD-2, AD-10).

    Meldingen trimmes og NFC-normaliseres før den telles, og en tom melding lagres
    som `NULL`. Over `MELDING_MAKS` tegn sjekkes de samme vilkårene uten å skrive, og
    om interessen finnes fra før eller brukeren er fjernet, så 404 og `Konflikt` går foran
    422 (`RegelBrudd`), som i `rediger_oppdrag`.

    Så kommer én betinget `UPDATE` av `versjon`, første skriving i transaksjonen, med
    id, status `apen`, en annen eier og `NOT utgatt` i `WHERE`. Endres 0 rader, gir
    `_avvis` `FinnesIkke`, «Tidspunktet er passert.» eller `Konflikt`. Etter den sjekkes
    `er_fjernet` (FR-12, story 3.4): en hjelper som er fjernet fra oppdraget, får `Konflikt`,
    og ruta ruller tilbake `versjon`. En som trakk seg selv, kan melde interesse igjen. Så
    settes interessen inn i `begin_nested()`. En interesse som finnes fra før (dobbeltklikk,
    to faner, samtidige forespørsler), bryter unik-constrainten og gir `Konflikt`, og
    ruta ruller tilbake `versjon`. «database is locked» i SQLite gir også `Konflikt`.

    Etter interessen finnes eller lages samtalen med oppdragsgiveren (story 7.1, FR-28, AD-19), og en
    ikke-tom melding blir første melding fra hjelperen. Melder hjelperen interesse på nytt etter å ha
    trukket den, brukes samme samtale.
    """
    url = detaljer_url(oppdrag_id)
    na = klokke.na()
    tekst = domene.normaliser_tekst(melding)
    with laas_gir_konflikt(KONFLIKT, url):
        if len(tekst) > domene.MELDING_MAKS:
            apent = db.scalar(select(Oppdrag.id).where(*_kan_meldes(oppdrag_id, bruker_id, na)))
            if apent is None:
                raise _avvis(db, oppdrag_id, na=na, bruker_id=bruker_id, ikke_passert=True)
            if har_interesse(db, oppdrag_id, bruker_id) or er_fjernet(db, oppdrag_id, bruker_id):
                raise Konflikt(KONFLIKT, url)
            raise RegelBrudd([("melding", melding_for_lang(len(tekst)))])

        resultat = db.execute(
            update(Oppdrag)
            .where(*_kan_meldes(oppdrag_id, bruker_id, na))
            .values(versjon=Oppdrag.versjon + 1)
            .execution_options(synchronize_session="fetch")
        )
        if resultat.rowcount != 1:
            raise _avvis(db, oppdrag_id, na=na, bruker_id=bruker_id, ikke_passert=True)
        if er_fjernet(db, oppdrag_id, bruker_id):
            raise Konflikt(KONFLIKT, url)
        try:
            with db.begin_nested():
                db.add(
                    Interesse(
                        oppdrag_id=oppdrag_id,
                        bruker_id=bruker_id,
                        melding=tekst or None,
                        opprettet=na,
                    )
                )
                db.flush()
        except IntegrityError:
            raise Konflikt(KONFLIKT, url) from None
        samtale_id = meldinger.finn_eller_lag_samtale(db, oppdrag_id, bruker_id)
        if tekst:
            meldinger.legg_inn_forste_melding(db, samtale_id, bruker_id, tekst, na)


def trekk_interesse(db: Session, oppdrag_id: int, *, bruker_id: int) -> None:
    """Trekker interessen mens oppdraget er åpent og ikke passert (FR-13, NFR-5, AD-2).

    Den samme betingede `UPDATE`-en som `meld_interesse`, uten eiervilkåret, og så
    `DELETE` av brukerens interesse. Endrer `UPDATE`-en 0 rader, gir `_avvis` svaret,
    så et passert tidspunkt gir «Tidspunktet er passert.», og interessen beholdes.
    Slettes ingen rad (to trykk, ingen interesse), gir det `Konflikt`, og ruta ruller
    tilbake `versjon`. Etterpå kan brukeren melde interesse på nytt, og det gir en ny
    rad med ny `opprettet` (FR-13).
    """
    url = detaljer_url(oppdrag_id)
    na = klokke.na()
    with laas_gir_konflikt(KONFLIKT, url):
        resultat = db.execute(
            update(Oppdrag)
            .where(Oppdrag.id == oppdrag_id, Oppdrag.status == "apen", ikke_utgatt(na))
            .values(versjon=Oppdrag.versjon + 1)
            .execution_options(synchronize_session="fetch")
        )
        if resultat.rowcount != 1:
            raise _avvis(db, oppdrag_id, na=na, bruker_id=bruker_id, ikke_passert=True)
        slettet = db.execute(
            delete(Interesse).where(
                Interesse.oppdrag_id == oppdrag_id, Interesse.bruker_id == bruker_id
            )
        )
        if slettet.rowcount != 1:
            raise Konflikt(KONFLIKT, url)


def interessevalg(
    oppdrag: OppdragVisning, har_interesse: bool, *, na: datetime, fjernet: bool = False
) -> str | None:
    """Hva detaljene viser nederst for en annen enn oppdragsgiveren (FR-8, FR-12, FR-13, AD-3).

    - `"fjernet"`: «Du er ikke lenger valgt til dette oppdraget», uten skjema og knapper, når
      `fjernet` (fra `er_fjernet`) er sann, også etter tidspunktet (FR-12, story 3.4).
    - `"meld"`: skjemaet «Melding til …» med «Meld interesse» (åpent, ikke passert).
    - `"meldt"`: «Du har meldt interesse. …» med «Trekk interessen».
    - `"passert"`: «Tidspunktet er passert.», uten skjema og knapper, både for den
      interesserte og for andre (FR-8, FR-13).
    - `None`: oppdragsgiveren (ingen interesseblokk), og status som ikke er Åpen.
    """
    if oppdrag.er_eier or oppdrag.status != "apen":
        return None
    if fjernet:
        return "fjernet"
    if utgatt(oppdrag.tidspunkt, na=na):
        return "passert"
    return "meldt" if har_interesse else "meld"


# ---------- interesserte (FR-6, FR-14, AD-3, AD-16) ----------


def meldt_for_endring(opprettet: datetime, vesentlig_endret: datetime | None) -> bool:
    """Om interessen ble meldt før oppdraget sist ble vesentlig endret (FR-6, AD-3).

    `interesse.opprettet < oppdrag.vesentlig_endret`, streng `<`, så samme tidspunkt ikke
    gir merket. `vesentlig_endret` er `NULL` til tidspunkt, godtgjørelse eller postnummer
    endres første gang, og da er ingen interesse meldt før en endring. Eneste definisjon av
    «Meldt før endring» (oppdragsgiveren) og av merket «Oppdraget er endret etter at du
    meldte interesse» (den interesserte). En interesse som trekkes og meldes på nytt, får
    ny `opprettet`, så merket forsvinner (FR-13).
    """
    return vesentlig_endret is not None and opprettet < vesentlig_endret


@dataclass(frozen=True)
class Interessert:
    """En rad i interessertlista (FR-14). Aldri `Bruker`, bare `OffentligBruker` (AD-16)."""

    bruker: OffentligBruker
    erfaring: domene.Erfaring
    melding: str | None
    meldt_for_endring: bool


def interesserte(db: Session, oppdrag_id: int, *, eier_id: int) -> list[Interessert]:
    """De som har meldt interesse for oppdraget, eldste først (FR-14, FR-6, FR-9, AD-16).

    Bare for oppdragsgiveren: eieren står i `WHERE`, så en annen `eier_id` gir tom liste,
    også om en rute glemmer å sjekke `er_eier`. Sortert på `interesse.opprettet` og så
    `interesse.id`. Navnene hentes med `hent_offentlige_brukere` og erfaringen med
    `erfaring`, begge for alle id-ene samtidig, så det er tre spørringer uansett antall.
    En slettet interessert står med som «Slettet bruker» (AD-8).
    """
    rader = db.execute(
        select(Interesse.bruker_id, Interesse.melding, Interesse.opprettet, Oppdrag.vesentlig_endret)
        .join(Oppdrag, Oppdrag.id == Interesse.oppdrag_id)
        .where(Interesse.oppdrag_id == oppdrag_id, Oppdrag.oppdragsgiver_id == eier_id)
        .order_by(Interesse.opprettet, Interesse.id)
    ).all()
    if not rader:
        return []
    ider = [rad.bruker_id for rad in rader]
    brukere = hent_offentlige_brukere(db, ider)
    erfaringer = erfaring(db, ider)
    return [
        Interessert(
            bruker=brukere[rad.bruker_id],
            erfaring=erfaringer[rad.bruker_id],
            melding=rad.melding,
            meldt_for_endring=meldt_for_endring(rad.opprettet, rad.vesentlig_endret),
        )
        for rad in rader
    ]


def interessen_er_endret(db: Session, oppdrag_id: int, bruker_id: int) -> bool:
    """Om brukerens interesse ble meldt før oppdraget sist ble vesentlig endret (FR-6, FR-18).

    Gir merket «Oppdraget er endret etter at du meldte interesse» i detaljene. Ruta kaller
    den bare når `interessevalg` er «meldt», altså situasjonen «Venter på svar». Uten
    interesse gir den `False`.
    """
    rad = db.execute(
        select(Interesse.opprettet, Oppdrag.vesentlig_endret)
        .join(Oppdrag, Oppdrag.id == Interesse.oppdrag_id)
        .where(Interesse.oppdrag_id == oppdrag_id, Interesse.bruker_id == bruker_id)
    ).first()
    return rad is not None and meldt_for_endring(rad.opprettet, rad.vesentlig_endret)


# ---------- velge hjelper (FR-15, AD-2) ----------


def _velgbar_hjelper(db: Session, hjelper_id: int) -> OffentligBruker | None:
    """Hjelperen som `OffentligBruker`, eller `None` når brukeren mangler eller er slettet (AD-8)."""
    hjelper = hent_offentlige_brukere(db, [hjelper_id]).get(hjelper_id)
    return None if hjelper is None or hjelper.slettet else hjelper


def kan_velges(db: Session, oppdrag_id: int, *, eier_id: int, hjelper_id: int) -> OffentligBruker:
    """Hjelperen til bekreftelsessiden «Velge {navn}?» (FR-15, FR-9, AD-16).

    Gir `FinnesIkke` (404) når oppdraget ikke finnes, når brukeren ikke er eieren, når
    status ikke er Åpen, og når hjelperen ikke har meldt interesse eller er slettet. Et
    passert tidspunkt gir siden, og POST-en gir «Tidspunktet er passert.».
    """
    try:
        oppdrag = hent_for_visning(db, oppdrag_id, eier_id)
    except IngenTilgang:
        raise FinnesIkke from None
    if not oppdrag.er_eier or oppdrag.status != "apen" or not har_interesse(db, oppdrag_id, hjelper_id):
        raise FinnesIkke
    hjelper = _velgbar_hjelper(db, hjelper_id)
    if hjelper is None:
        raise FinnesIkke
    return hjelper


def velg_hjelper(db: Session, oppdrag_id: int, *, eier_id: int, hjelper_id: int) -> str:
    """Velger hjelperen og gir visningsnavnet til kvitteringen (FR-15, NFR-5, AD-2).

    Første skriving er `endre_status(apen → hjelper_valgt)` med eier, `NOT utgatt` og
    `valgt_hjelper_id` i samme betingede `UPDATE`. Endres 0 rader, gir `_avvis`
    `FinnesIkke` (finnes ikke, annen eier), «Tidspunktet er passert.» eller `Konflikt`
    (status er ikke lenger Åpen: dobbeltklikk, to faner). Etter den sjekkes det at
    hjelperen har meldt interesse og ikke er slettet; ellers gir det `Konflikt`, og ruta
    ruller tilbake. Alt kjører i én `begin_nested()`, så `Konflikt` ruller tilbake `UPDATE`-en
    selv om kalleren ikke ruller tilbake. En id som ikke finnes i `bruker`, bryter
    fremmednøkkelen i `UPDATE`-en, som kjører i en indre `begin_nested()`, og gir også `Konflikt`. Eieren kan ikke ha
    interesse i eget oppdrag (`meld_interesse`), så eieren kan ikke velge seg selv.
    «database is locked» i SQLite gir `Konflikt`.
    """
    url = detaljer_url(oppdrag_id)
    with laas_gir_konflikt(KONFLIKT, url), db.begin_nested():
        try:
            with db.begin_nested():
                endre_status(
                    db,
                    oppdrag_id,
                    fra="apen",
                    til="hjelper_valgt",
                    oppdragsgiver_id=eier_id,
                    ikke_passert=True,
                    valgt_hjelper_id=hjelper_id,
                )
        except IntegrityError:
            raise Konflikt(KONFLIKT, url) from None
        # Inne i den ytre SAVEPOINT-en, så `Konflikt` ruller tilbake `UPDATE`-en også når kalleren
        # fanger den uten å rulle tilbake hele transaksjonen (seed, en senere service).
        hjelper = _velgbar_hjelper(db, hjelper_id)
        if hjelper is None or not har_interesse(db, oppdrag_id, hjelper_id):
            raise Konflikt(KONFLIKT, url)
    return hjelper.visningsnavn


# ---------- fjerne hjelper og trekke seg (FR-12, FR-17, AD-2, AD-3) ----------


def er_fjernet(db: Session, oppdrag_id: int, bruker_id: int) -> bool:
    """Om brukeren er fjernet som valgt hjelper fra oppdraget (FR-12, AD-3, story 3.4).

    `EXISTS` på en rad i `tidligere_hjelper` med `arsak='fjernet'`. Eneste regel for «fjernet»:
    `meld_interesse` avviser da en ny interesse, og detaljene viser «Du er ikke lenger valgt til
    dette oppdraget» (`interessevalg`). Regelen gjelder også om brukeren senere trakk seg.
    """
    return bool(
        db.scalar(
            select(
                select(TidligereHjelper.id)
                .where(
                    TidligereHjelper.oppdrag_id == oppdrag_id,
                    TidligereHjelper.bruker_id == bruker_id,
                    TidligereHjelper.arsak == "fjernet",
                )
                .exists()
            )
        )
    )


def _har_gatt(db: Session, oppdrag_id: int, bruker_id: int) -> bool:
    """Om brukeren har en rad i `tidligere_hjelper` for oppdraget, uansett årsak (`_avvis`)."""
    return bool(
        db.scalar(
            select(
                select(TidligereHjelper.id)
                .where(TidligereHjelper.oppdrag_id == oppdrag_id, TidligereHjelper.bruker_id == bruker_id)
                .exists()
            )
        )
    )


def hjelperen_gar(
    db: Session, oppdrag_id: int, *, hjelper_id: int, arsak: str, eier_id: int | None = None
) -> None:
    """Valgt hjelper går, og oppdraget blir Åpent igjen (FR-17, FR-4, AD-2, story 3.4).

    Eneste overgang `hjelper_valgt → apen`. Første skriving er `endre_status` med status,
    `valgt_hjelper_id = hjelper_id` og eventuelt eier i `WHERE`, og `valgt_hjelper_id = NULL`
    og `versjon + 1` i `SET`. Endres 0 rader, gir `_avvis` `FinnesIkke` (finnes ikke, annen
    eier, ikke part) eller `Konflikt` (status eller hjelper er endret: dobbeltklikk, to faner,
    den andre parten var først). Etter `UPDATE`-en skrives raden i `tidligere_hjelper` med
    `klokke.na()`, og den valgte hjelperens interesse slettes. Samtalen slettes ikke (story 7.1).
    De andre interessene står, så oppdragsgiveren kan velge blant dem (AD-2). Alt kjører i én `begin_nested()`, så en feil
    etter `UPDATE`-en ruller den tilbake. `arsak` som ikke står i `ARSAKER`, gir `ValueError`.
    «database is locked» i SQLite gir `Konflikt`. Telefonnumrene er borte etterpå, fordi
    `telefon_for_motpart` gir `None` ved Åpen (FR-16).
    """
    if arsak not in ARSAKER:
        raise ValueError(f"Ukjent årsak: {arsak!r}")
    url = detaljer_url(oppdrag_id)
    with laas_gir_konflikt(KONFLIKT, url), db.begin_nested():
        endre_status(
            db,
            oppdrag_id,
            fra="hjelper_valgt",
            til="apen",
            oppdragsgiver_id=eier_id,
            valgt_hjelper=hjelper_id,
            nullstill_valgt_hjelper=True,
        )
        db.add(
            TidligereHjelper(
                oppdrag_id=oppdrag_id, bruker_id=hjelper_id, arsak=arsak, tidspunkt=klokke.na()
            )
        )
        db.execute(
            delete(Interesse).where(Interesse.oppdrag_id == oppdrag_id, Interesse.bruker_id == hjelper_id)
        )
        db.flush()


def _valgt_hjelper(db: Session, oppdrag_id: int) -> OffentligBruker | None:
    """Den valgte hjelperen som `OffentligBruker`, eller `None` (en lesing, ikke en skriving)."""
    hjelper_id = db.scalar(select(Oppdrag.valgt_hjelper_id).where(Oppdrag.id == oppdrag_id))
    return None if hjelper_id is None else hent_offentlige_brukere(db, [hjelper_id]).get(hjelper_id)


def kan_fjerne(db: Session, oppdrag_id: int, *, eier_id: int) -> tuple[OppdragVisning, OffentligBruker]:
    """Oppdraget og hjelperen til bekreftelsessiden «Fjerne {navn} …?» (FR-17, FR-9, AD-16).

    Gir `FinnesIkke` (404) når oppdraget ikke finnes, når brukeren ikke er eieren, og når
    status ikke er Hjelper valgt.
    """
    try:
        oppdrag = hent_for_visning(db, oppdrag_id, eier_id)
    except IngenTilgang:
        raise FinnesIkke from None
    if not oppdrag.er_eier or oppdrag.status != "hjelper_valgt" or oppdrag.valgt_hjelper_id is None:
        raise FinnesIkke
    hjelper = hent_offentlige_brukere(db, [oppdrag.valgt_hjelper_id]).get(oppdrag.valgt_hjelper_id)
    if hjelper is None:
        raise FinnesIkke
    return oppdrag, hjelper


def kan_trekke_seg(db: Session, oppdrag_id: int, *, hjelper_id: int) -> OppdragVisning:
    """Oppdraget til bekreftelsessiden «Trekke deg fra «…»?» (FR-17, FR-9).

    Gir `FinnesIkke` (404) når oppdraget ikke finnes, når status ikke er Hjelper valgt, og når
    brukeren ikke er valgt hjelper.
    """
    try:
        oppdrag = hent_for_visning(db, oppdrag_id, hjelper_id)
    except IngenTilgang:
        raise FinnesIkke from None
    if oppdrag.status != "hjelper_valgt" or oppdrag.valgt_hjelper_id != hjelper_id:
        raise FinnesIkke
    return oppdrag


def fjern_hjelper(db: Session, oppdrag_id: int, *, eier_id: int) -> str:
    """Oppdragsgiveren fjerner valgt hjelper og får visningsnavnet til kvitteringen (FR-17, NFR-5).

    Leser først hvem som er valgt (en lesing er ikke en skriving), og kaller så `hjelperen_gar`
    med `fjernet` og eieren, så den betingede `UPDATE`-en har både eieren og hjelperen i
    `WHERE`. Er en annen valgt i mellomtiden, eller har hjelperen trukket seg, endres 0 rader,
    og `_avvis` svarer. Uten valgt hjelper (Åpen, Avbrutt fra Åpen) svarer `_avvis` med det
    samme: `FinnesIkke` for andre enn eieren, ellers `Konflikt`.
    """
    with laas_gir_konflikt(KONFLIKT, detaljer_url(oppdrag_id)):
        hjelper = _valgt_hjelper(db, oppdrag_id)
        if hjelper is None:
            raise _avvis(db, oppdrag_id, na=klokke.na(), eier_id=eier_id)
    hjelperen_gar(db, oppdrag_id, hjelper_id=hjelper.id, arsak="fjernet", eier_id=eier_id)
    return hjelper.visningsnavn


def trekk_seg(db: Session, oppdrag_id: int, *, hjelper_id: int) -> None:
    """Valgt hjelper trekker seg fra oppdraget (FR-17, NFR-5).

    `hjelperen_gar` med `trakk_seg`, uten eier, og med den innloggede som hjelperen i `WHERE`.
    En bruker som ikke er valgt hjelper, får `FinnesIkke`, og den som allerede har gått
    (dobbeltklikk, to faner, fjernet i mellomtiden) får `Konflikt`.
    """
    hjelperen_gar(db, oppdrag_id, hjelper_id=hjelper_id, arsak="trakk_seg")


# ---------- markere som utført (FR-19, AD-2, AD-3, AD-9) ----------


def hjelper_kan_markere(tidspunkt: Any, *, na: datetime) -> Any:
    """Om valgt hjelper kan markere ut fra tiden: `tidspunkt < neste_midnatt(na)` (FR-19, AD-9).

    Altså fra kl. 00:00 norsk tid på datoen for tidspunktet. Som `utgatt` gir den `bool` med en
    `datetime` og et SQL-uttrykk med kolonnen `Oppdrag.tidspunkt`, så `WHERE` i `marker_utfort`
    og `kan_markere_utfort` bruker samme grense.
    """
    return tidspunkt < tid.neste_midnatt(na)


def utfort_fra(tidspunkt: datetime) -> datetime:
    """Kl. 00:00 norsk tid på datoen for tidspunktet, når valgt hjelper kan markere (FR-19, AD-9).

    Gir datoteksten «Du kan markere oppdraget som utført fra fredag 6. nov.». `utfort_fra(t) <= na`
    er det samme som `hjelper_kan_markere(t, na=na)`.
    """
    return tid.midnatt(tidspunkt)


def kan_markere_utfort(
    status: str, tidspunkt: datetime, *, er_eier: bool, er_valgt_hjelper: bool, na: datetime
) -> bool:
    """Om brukeren kan markere oppdraget som utført akkurat nå (FR-19, AD-3).

    Bare ved Hjelper valgt. Oppdragsgiveren når tidspunktet er passert (`utgatt`), og valgt
    hjelper fra kl. 00:00 norsk tid på datoen (`hjelper_kan_markere`). Den samme regelen som
    `WHERE` i `marker_utfort`, så knappen og serveren aldri spriker.
    """
    if status != "hjelper_valgt":
        return False
    return bool(
        (er_eier and utgatt(tidspunkt, na=na))
        or (er_valgt_hjelper and hjelper_kan_markere(tidspunkt, na=na))
    )


def _kan_markere_vilkar(bruker_id: int, na: datetime) -> ColumnElement[bool]:
    """Vilkåret i `WHERE` for `marker_utfort`: hvem som kan markere, og når (FR-19, AD-2)."""
    return or_(
        and_(Oppdrag.oppdragsgiver_id == bruker_id, utgatt(Oppdrag.tidspunkt, na=na)),
        and_(Oppdrag.valgt_hjelper_id == bruker_id, hjelper_kan_markere(Oppdrag.tidspunkt, na=na)),
    )


def marker_utfort(db: Session, oppdrag_id: int, *, bruker_id: int) -> None:
    """Markerer oppdraget som utført (FR-19, NFR-5, AD-2).

    `endre_status(hjelper_valgt → utfort)` med hvem og når i samme betingede `UPDATE`
    (`_kan_markere_vilkar`): oppdragsgiveren når tidspunktet er passert, og valgt hjelper fra
    kl. 00:00 norsk tid på datoen. Endres 0 rader, svarer `_avvis` med `bruker_id`: `FinnesIkke`
    for en som ikke er part når status ikke er Åpen, og ellers `Konflikt` (for tidlig, feil
    status, eller den andre parten var først). Samtidige markeringer gir derfor én overgang.
    `valgt_hjelper_id` beholdes, så erfaringen teller (FR-21). «database is locked» i SQLite
    gir `Konflikt`.
    """
    na = klokke.na()
    with laas_gir_konflikt(KONFLIKT, detaljer_url(oppdrag_id)):
        endre_status(
            db,
            oppdrag_id,
            fra="hjelper_valgt",
            til="utfort",
            ekstra_vilkar=_kan_markere_vilkar(bruker_id, na),
            bruker_id=bruker_id,
        )


def kan_markere(db: Session, oppdrag_id: int, *, bruker_id: int) -> OppdragVisning:
    """Oppdraget til bekreftelsessiden «Marker som utført?» (FR-19, FR-9).

    Gir `FinnesIkke` (404) når oppdraget ikke finnes, når brukeren ikke kan se det, og når
    `kan_markere_utfort` sier nei akkurat nå, som `kan_trekke_seg`.
    """
    try:
        oppdrag = hent_for_visning(db, oppdrag_id, bruker_id)
    except IngenTilgang:
        raise FinnesIkke from None
    if not kan_markere_utfort(
        oppdrag.status,
        oppdrag.tidspunkt,
        er_eier=oppdrag.er_eier,
        er_valgt_hjelper=not oppdrag.er_eier and oppdrag.valgt_hjelper_id == bruker_id,
        na=klokke.na(),
    ):
        raise FinnesIkke
    return oppdrag


# ---------- gi tilbakemelding (FR-18, FR-20, AD-2, AD-3, AD-16) ----------


def motpart_id(oppdragsgiver_id: int, valgt_hjelper_id: int | None, bruker_id: int) -> int | None:
    """Den andre parten: valgt hjelper for oppdragsgiveren, og oppdragsgiveren for valgt hjelper.

    `None` når brukeren ikke er part eller oppdraget ikke har valgt hjelper. Mottakeren av en
    tilbakemelding regnes alltid ut slik, aldri fra skjemaet (FR-20, AD-7).
    """
    if valgt_hjelper_id is None:
        return None
    if bruker_id == oppdragsgiver_id:
        return valgt_hjelper_id
    if bruker_id == valgt_hjelper_id:
        return oppdragsgiver_id
    return None


def skal_gi_tilbakemelding(status: str, *, har_gitt: bool, motpart_slettet: bool) -> bool:
    """Om en part skal gi tilbakemelding: Utført, ikke gitt, og motparten er ikke slettet (FR-18, FR-20).

    Eneste regel for skjemaet i detaljene og for merket «Gi tilbakemelding» i begge fanene, så de
    aldri spriker (AD-3). Kalleren har sjekket at brukeren er part.
    """
    return status == "utfort" and not har_gitt and not motpart_slettet


def tolk_vurdering(verdi: str | int | None) -> int | None:
    """Stjernene som heltall 1–5, eller `None` (mangler, 0, 6, «x», flere sifre)."""
    if isinstance(verdi, bool):
        return None
    if isinstance(verdi, int):
        tall = verdi
    else:
        tekst = (verdi or "").strip()
        if len(tekst) != 1 or not (tekst.isascii() and tekst.isdigit()):
            return None
        tall = int(tekst)
    return tall if domene.VURDERING_MIN <= tall <= domene.VURDERING_MAKS else None


def valider_tilbakemelding(vurdering: str | int | None, kommentar: str | None) -> tuple[int, str | None]:
    """Feltreglene for en tilbakemelding (FR-20, NFR-10, AD-10).

    Gir `(vurdering, kommentar)`, der kommentaren er trimmet og NFC-normalisert, og `None` når den
    er tom eller bare mellomrom. Alle feltfeil samles i én `RegelBrudd`, i rekkefølgen `vurdering`
    («Velg antall stjerner.») og `kommentar` («Teksten kan ha høyst 500 tegn. Nå har den N.»).
    """
    feil: list[tuple[str, str]] = []
    stjerner = tolk_vurdering(vurdering)
    if stjerner is None:
        feil.append(("vurdering", VELG_STJERNER))
    tekst = domene.normaliser_tekst(kommentar)
    if len(tekst) > domene.MELDING_MAKS:
        feil.append(("kommentar", melding_for_lang(len(tekst))))
    if feil:
        raise RegelBrudd(feil)
    assert stjerner is not None
    return stjerner, tekst or None


def gi_tilbakemelding(
    db: Session,
    oppdrag_id: int,
    *,
    giver_id: int,
    vurdering: str | int | None,
    kommentar: str | None,
) -> str:
    """Gir den andre parten stjerner og en valgfri kommentar, og gir mottakerens navn (FR-20, NFR-5, AD-2).

    Oppdraget og partene sjekkes først (T8, R2). En part får `Konflikt` når status ikke er
    Utført, motparten er slettet eller tilbakemelding allerede er gitt. Dermed vises feltfeil
    bare når skjemaet kan brukes. Unik-constrainten fanger samtidige innsendinger.
    «database is locked» i SQLite gir `Konflikt`. Visningsnavnet brukes i kvitteringen.
    """
    url = detaljer_url(oppdrag_id)
    with laas_gir_konflikt(KONFLIKT, url):
        rad = db.execute(
            select(
                Oppdrag.oppdragsgiver_id,
                Oppdrag.valgt_hjelper_id,
                Oppdrag.status,
                _har_gitt(giver_id).label("har_gitt"),
            ).where(Oppdrag.id == oppdrag_id)
        ).first()
        if rad is None:
            raise FinnesIkke
        mottaker_id = motpart_id(rad.oppdragsgiver_id, rad.valgt_hjelper_id, giver_id)
        er_part = giver_id == rad.oppdragsgiver_id or mottaker_id is not None
        if not er_part:
            if rad.status != "apen":
                raise FinnesIkke
            raise Konflikt(KONFLIKT, url)
        if rad.status != "utfort" or mottaker_id is None or rad.har_gitt:
            raise Konflikt(KONFLIKT, url)
        mottakernavn = hent_aktivt_visningsnavn_med_laas(db, mottaker_id)
        if mottakernavn is None:
            raise Konflikt(KONFLIKT, url)
        stjerner, tekst = valider_tilbakemelding(vurdering, kommentar)
        try:
            with db.begin_nested():
                db.add(
                    Tilbakemelding(
                        oppdrag_id=oppdrag_id,
                        giver_id=giver_id,
                        mottaker_id=mottaker_id,
                        vurdering=stjerner,
                        kommentar=tekst,
                        opprettet=klokke.na(),
                    )
                )
                db.flush()
        except IntegrityError:
            raise Konflikt(KONFLIKT, url) from None
    return mottakernavn


@dataclass(frozen=True)
class TilbakemeldingVisning:
    """En gitt tilbakemelding slik malene viser den (FR-20, FR-21, AD-16). Bare navn, aldri `Bruker`.

    `giver` og `mottaker` er visningsnavn (fullt navn, eller «Slettet bruker»), og `mottaker_rolle` er
    rollen mottakeren hadde på oppdraget: `"hjelper"` eller `"oppdragsgiver"`, til metalinja
    «Fra {giver} · 9. nov. · {mottaker} var hjelper». `opprettet` gir datoen (filteret `dag_maned`).
    """

    vurdering: int
    kommentar: str | None
    giver: str
    mottaker: str
    mottaker_rolle: str
    opprettet: datetime


def _har_gitt(giver_id: int) -> Exists:
    """Korrelert `EXISTS`: om `giver_id` har gitt tilbakemelding på `Oppdrag.id` (FR-18, AD-3)."""
    return (
        select(Tilbakemelding.id)
        .where(Tilbakemelding.oppdrag_id == Oppdrag.id, Tilbakemelding.giver_id == giver_id)
        .correlate(Oppdrag)
        .exists()
    )


def gitt_tilbakemelding(db: Session, oppdrag_id: int, giver_id: int) -> TilbakemeldingVisning | None:
    """Tilbakemeldingen brukeren har gitt på oppdraget, eller `None` (FR-20, AD-16).

    To spørringer: raden med oppdragets valgte hjelper (for mottakerens rolle), og navnene med
    `hent_offentlige_brukere`. En slettet bruker heter «Slettet bruker» (AD-8).
    """
    rad = db.execute(
        select(
            Tilbakemelding.vurdering,
            Tilbakemelding.kommentar,
            Tilbakemelding.giver_id,
            Tilbakemelding.mottaker_id,
            Tilbakemelding.opprettet,
            Oppdrag.valgt_hjelper_id,
        )
        .join(Oppdrag, Oppdrag.id == Tilbakemelding.oppdrag_id)
        .where(Tilbakemelding.oppdrag_id == oppdrag_id, Tilbakemelding.giver_id == giver_id)
    ).first()
    if rad is None:
        return None
    navn = hent_offentlige_brukere(db, [rad.giver_id, rad.mottaker_id])

    def _navn(bruker_id: int) -> str:
        bruker = navn.get(bruker_id)
        return bruker.visningsnavn if bruker is not None else SLETTET_BRUKER

    return TilbakemeldingVisning(
        vurdering=rad.vurdering,
        kommentar=rad.kommentar,
        giver=_navn(rad.giver_id),
        mottaker=_navn(rad.mottaker_id),
        mottaker_rolle="hjelper" if rad.mottaker_id == rad.valgt_hjelper_id else "oppdragsgiver",
        opprettet=rad.opprettet,
    )


# ---------- telefonnummer (FR-16, AD-3, AD-16) ----------

# Statusene der partene ser hverandres telefonnummer (FR-16).
TELEFON_SYNLIG = frozenset({"hjelper_valgt", "utfort"})


@dataclass(frozen=True)
class Telefonkort:
    """Telefonboksen i detaljene (FR-16, DESIGN.md § phone-box): motpartens navn og nummer.

    `nummer` er «410 00 003» fra `telefon_visning`, og `href` er `tel:+4741000003`.
    """

    navn: str
    nummer: str
    href: str


def telefon_visning(nummer: str) -> str:
    """Åtte siffer som «410 00 003» (3-2-3, som eksempelet «912 34 567» i EXPERIENCE.md).

    Et nummer som ikke er åtte siffer, vises som det er.
    """
    if len(nummer) == 8 and nummer.isascii() and nummer.isdigit():
        return f"{nummer[:3]} {nummer[3:5]} {nummer[5:]}"
    return nummer


def telefon_for_motpart(db: Session, oppdrag: OppdragVisning, seer_id: int) -> Telefonkort | None:
    """Motpartens navn og telefonnummer, eller `None` (FR-16, FR-7, AD-3, AD-16).

    Eneste vei til et telefonnummer i en mal. Bare ved Hjelper valgt og Utført, og bare
    når seeren er oppdragsgiveren eller valgt hjelper. Motparten er den andre av de to.
    Avbrutt, Åpen, en annen seer, en slettet motpart og et manglende nummer gir `None`.
    """
    if oppdrag.status not in TELEFON_SYNLIG or oppdrag.valgt_hjelper_id is None:
        return None
    if seer_id == oppdrag.oppdragsgiver_id:
        motpart_id = oppdrag.valgt_hjelper_id
    elif seer_id == oppdrag.valgt_hjelper_id:
        motpart_id = oppdrag.oppdragsgiver_id
    else:
        return None
    motpart = hent_offentlige_brukere(db, [motpart_id]).get(motpart_id)
    if motpart is None or motpart.slettet:
        return None
    nummer = hent_telefon(db, motpart_id)
    if not nummer:
        return None
    return Telefonkort(navn=motpart.visningsnavn, nummer=telefon_visning(nummer), href=f"tel:+47{nummer}")


# ---------- legge ut (FR-5) ----------


def _sjekk_belop(tekst: str | None) -> int | None:
    """Hele kroner 1–10 000. Mellomrom (også NBSP) fjernes; resten må være ASCII-sifre.

    Mer enn fem sifre avvises før `int()`, som ellers gir `ValueError` ved over 4300 sifre.
    """
    verdi = "".join(domene.normaliser_tekst(tekst).split())
    if not verdi or len(verdi) > 5 or not (verdi.isascii() and verdi.isdigit()):
        return None
    belop = int(verdi)
    return belop if domene.BELOP_MIN <= belop <= domene.BELOP_MAKS else None


# ---------- bilde (FR-27, AD-18) ----------


@dataclass(frozen=True)
class Bildevalg:
    """Det brukeren valgte for bildet i én innsending (FR-27).

    `ny` er et gyldig bilde som skal lagres: en ny fil, eller det beholdte fra
    forrige innsending. `fjern` er «Fjern bildet». `feil` er feilteksten for en
    ugyldig fil (eller et ugyldig beholdt bilde), som vises ved `bilde`.
    """

    ny: Bilde | None = None
    fjern: bool = False
    feil: str | None = None


INGEN_BILDEVALG = Bildevalg()


def _beholdt(tekst: str | None) -> Bilde | None:
    try:
        return bildebehandling.fra_beholdt(tekst) if (tekst or "").strip() else None
    except RegelBrudd:
        return None


def tolk_bildevalg(
    fil: bytes | None, beholdt: str | None, fjern: str | None, *, tapt: bool = False
) -> Bildevalg:
    """Filfeltet, `bilde_beholdt` og `fjern_bilde` som ett `Bildevalg` (FR-27, AD-18). Kaster aldri.

    En ny fil går foran det beholdte bildet. Er den nye fila ugyldig, gir det
    `feil`, og et gyldig beholdt bilde står fortsatt i `ny`, så det vises igjen.
    Med «Fjern bildet» og uten ny fil brukes ikke det beholdte bildet. All
    behandling skjer i `oppdrag/bilde.py`.

    `tapt=True` betyr at en ny fil gikk tapt fordi innloggingen var utløpt (AD-7,
    story 2.6). Uten ny fil gir det feilen «Velg bildet på nytt.», så ingenting
    lagres, og et gyldig beholdt bilde vises fortsatt.
    """
    fjern_ = bool((fjern or "").strip())
    if fil:
        try:
            return Bildevalg(ny=bildebehandling.behandle(fil), fjern=fjern_)
        except RegelBrudd as brudd:
            return Bildevalg(
                ny=None if fjern_ else _beholdt(beholdt), fjern=fjern_, feil=brudd.feil[0][1]
            )
    if tapt:
        return Bildevalg(
            ny=None if fjern_ else _beholdt(beholdt), fjern=fjern_, feil=VELG_BILDET_PA_NYTT
        )
    if fjern_ or not (beholdt or "").strip():
        return Bildevalg(fjern=fjern_)
    try:
        return Bildevalg(ny=bildebehandling.fra_beholdt(beholdt or ""))
    except RegelBrudd as brudd:
        return Bildevalg(feil=brudd.feil[0][1])


def _sjekk_bildetekst(tekst: str | None, feil: list[tuple[str, str]]) -> str:
    bildetekst = domene.normaliser_tekst(tekst)
    if not bildetekst:
        feil.append(("bildetekst", SKRIV_BILDETEKST))
    elif len(bildetekst) < domene.BILDETEKST_MIN:
        feil.append(("bildetekst", BILDETEKST_FOR_KORT))
    elif len(bildetekst) > domene.BILDETEKST_MAKS:
        feil.append(("bildetekst", BILDETEKST_FOR_LANG))
    return bildetekst


def slett_bilde(db: Session, oppdrag_id: int) -> None:
    """Sletter bildet til et oppdrag, om det har ett (FR-27, AD-2, AD-18).

    Brukes når bildet fjernes ved redigering, og av slettingen av oppdrag og
    konto (4.5), før `oppdrag`-raden slettes. Committer ikke.
    """
    db.execute(delete(Oppdragsbilde).where(Oppdragsbilde.oppdrag_id == oppdrag_id))


def _lagre_bilde(db: Session, oppdrag_id: int, nytt: Bilde, bildetekst: str, na: datetime) -> None:
    """Setter inn eller bytter bildet til oppdraget."""
    verdier = {
        "bilde": nytt.bilde,
        "miniatyr": nytt.miniatyr,
        "bildetekst": bildetekst,
        "bredde": nytt.bredde,
        "hoyde": nytt.hoyde,
        "opprettet": na,
    }
    resultat = db.execute(
        update(Oppdragsbilde).where(Oppdragsbilde.oppdrag_id == oppdrag_id).values(**verdier)
    )
    if resultat.rowcount == 0:
        db.add(Oppdragsbilde(oppdrag_id=oppdrag_id, **verdier))
        db.flush()


def _har_bilde(db: Session, oppdrag_id: int) -> bool:
    return (
        db.scalar(select(Oppdragsbilde.oppdrag_id).where(Oppdragsbilde.oppdrag_id == oppdrag_id))
        is not None
    )


def hent_bilde(db: Session, oppdrag_id: int, bruker_id: int, *, liten: bool) -> bytes:
    """Den store JPEG-en, eller miniatyren med `liten=True` (FR-9, FR-27, AD-18).

    `hent_for_visning` først, så tilgangsregelen og 404 er de samme som for
    detaljene. Et oppdrag uten bilde gir også `FinnesIkke`. Bare denne
    funksjonen leser en binærkolonne, og bare én.
    """
    oppdrag = hent_for_visning(db, oppdrag_id, bruker_id)
    if oppdrag.bilde is None:
        raise FinnesIkke
    kolonne = Oppdragsbilde.miniatyr if liten else Oppdragsbilde.bilde
    data = db.scalar(select(kolonne).where(Oppdragsbilde.oppdrag_id == oppdrag_id))
    if data is None:
        raise FinnesIkke
    return data


# ---------- valider (FR-5, FR-6, FR-27) ----------


@dataclass(frozen=True)
class GyldigOppdrag:
    """Feltene etter `valider_oppdrag`: normalisert og klare til å lagres.

    `bildetekst` er `None` når oppdraget ikke får eller har et bilde.
    """

    tittel: str
    beskrivelse: str
    kategori: str
    postnummer: str
    tidspunkt: datetime
    belop: int | None
    bildetekst: str | None = None


def valider_oppdrag(
    *,
    beskrivelse: str | None,
    bildevalg: Bildevalg = INGEN_BILDEVALG,
    bildetekst: str | None = None,
    har_lagret_bilde: bool = False,
    tittel: str | None,
    kategori: str | None,
    postnummer: str | None,
    dato: str | None,
    klokkeslett: str | None,
    tilbud: str | None,
    belop: str | None,
    na: datetime | None = None,
) -> GyldigOppdrag:
    """Feltreglene for et oppdrag, felles for utlegging og redigering (FR-5, FR-6, NFR-10).

    Alle feltfeil samles i én `RegelBrudd`. Gruppene «Når?», kategori og «Hva
    tilbyr du?» har egne nøkler (`nar`, `kategori`, `tilbud`). Med «Uten
    betaling» ignoreres beløpet og blir `None`. Tidspunktet må være fram i tid
    regnet fra `na` (uten `na`: `klokke.na()`), så et passert tidspunkt gir
    «Velg et nytt tidspunkt fram i tid» også ved redigering.

    Bildet (FR-27): `bildevalg.feil` står ved `bilde`, rett etter beskrivelsen.
    «Hva viser bildet?» sjekkes bare når det finnes et gyldig bilde: nytt,
    beholdt, eller lagret (`har_lagret_bilde`) uten «Fjern bildet». Ellers
    ignoreres teksten.
    """
    feil: list[tuple[str, str]] = []

    beskrivelse_ = domene.normaliser_tekst(beskrivelse)
    if not beskrivelse_:
        feil.append(("beskrivelse", SKRIV_BESKRIVELSE))
    elif len(beskrivelse_) < domene.BESKRIVELSE_MIN:
        feil.append(("beskrivelse", BESKRIVELSE_FOR_KORT))
    elif len(beskrivelse_) > domene.BESKRIVELSE_MAKS:
        feil.append(("beskrivelse", beskrivelse_for_lang(len(beskrivelse_))))

    if bildevalg.feil:
        feil.append(("bilde", bildevalg.feil))
    bildetekst_: str | None = None
    if bildevalg.ny is not None or (har_lagret_bilde and not bildevalg.fjern):
        bildetekst_ = _sjekk_bildetekst(bildetekst, feil)

    tittel_ = domene.normaliser_tekst(tittel)
    if not tittel_:
        feil.append(("tittel", SKRIV_TITTEL))
    elif len(tittel_) < domene.TITTEL_MIN:
        feil.append(("tittel", TITTEL_FOR_KORT))
    elif len(tittel_) > domene.TITTEL_MAKS:
        feil.append(("tittel", TITTEL_FOR_LANG))

    if kategori not in domene.KATEGORIKODER:
        feil.append(("kategori", VELG_KATEGORI))

    postnummer_ = normaliser_postnummer(domene.normaliser_tekst(postnummer))
    if not domene.normaliser_tekst(postnummer):
        feil.append(("postnummer", SKRIV_POSTNUMMER))
    elif postnummer_ is None or not postnummer_finnes(postnummer_):
        feil.append(("postnummer", POSTNUMMER_UKJENT))

    tidspunkt: datetime | None = None
    try:
        tidspunkt = tid.tolk_tidspunkt(dato, klokkeslett, na=klokke.na() if na is None else na)
    except RegelBrudd as brudd:
        feil.extend(brudd.feil)

    belop_: int | None = None
    if tilbud not in TILBUD:
        feil.append(("tilbud", VELG_TILBUD))
    elif tilbud == "belop":
        belop_ = _sjekk_belop(belop)
        if belop_ is None:
            feil.append(("belop", BELOP_FEIL))

    if feil:
        raise RegelBrudd(feil)
    assert tidspunkt is not None and postnummer_ is not None and kategori is not None
    return GyldigOppdrag(
        tittel=tittel_,
        beskrivelse=beskrivelse_,
        kategori=kategori,
        postnummer=postnummer_,
        tidspunkt=tidspunkt,
        belop=belop_,
        bildetekst=bildetekst_,
    )


def opprett_oppdrag(
    db: Session,
    *,
    oppdragsgiver_id: int,
    beskrivelse: str | None,
    tittel: str | None,
    kategori: str | None,
    postnummer: str | None,
    dato: str | None,
    klokkeslett: str | None,
    tilbud: str | None,
    belop: str | None,
    skjema_id: str,
    bildetekst: str | None = None,
    bildevalg: Bildevalg = INGEN_BILDEVALG,
) -> int:
    """Legger ut et oppdrag med status `apen` og gir id-en (FR-5, FR-27, AD-2, AD-17).

    Feltene sjekkes av `valider_oppdrag` før innsettingen, så en ny innsending
    med feil viser feilene. Finnes `skjema_id` fra før, gir det `Duplikat` til
    det oppdraget. Bildet settes inn i samme `begin_nested()`, så en dobbel
    innsending gir én rad i `oppdrag` og én i `oppdragsbilde`.
    """
    na = klokke.na()
    gyldig = valider_oppdrag(
        beskrivelse=beskrivelse,
        bildevalg=bildevalg,
        bildetekst=bildetekst,
        tittel=tittel,
        kategori=kategori,
        postnummer=postnummer,
        dato=dato,
        klokkeslett=klokkeslett,
        tilbud=tilbud,
        belop=belop,
        na=na,
    )
    oppdrag = Oppdrag(
        oppdragsgiver_id=oppdragsgiver_id,
        tittel=gyldig.tittel,
        beskrivelse=gyldig.beskrivelse,
        kategori=gyldig.kategori,
        postnummer=gyldig.postnummer,
        tidspunkt=gyldig.tidspunkt,
        belop=gyldig.belop,
        status="apen",
        versjon=1,
        skjema_id=skjema_id,
        opprettet=na,
    )
    try:
        with db.begin_nested():
            db.add(oppdrag)
            db.flush()
            if bildevalg.ny is not None and gyldig.bildetekst is not None:
                _lagre_bilde(db, oppdrag.id, bildevalg.ny, gyldig.bildetekst, na)
    except IntegrityError:
        # Samme skjema sendt to ganger (AD-2). Brukeren sendes til oppdraget som
        # finnes; tilgangsregelen avgjør hva hen får se.
        funnet = db.scalar(select(Oppdrag.id).where(Oppdrag.skjema_id == skjema_id))
        if funnet is None:
            raise
        raise Duplikat(detaljer_url(funnet)) from None
    return oppdrag.id


# ---------- vise (FR-9, AD-16) ----------


def bildeversjon(versjon: int, opprettet: datetime) -> str:
    """`?v=` i URL-en til bildet: `oppdrag.versjon` og når bildet ble lagret (AD-18).

    `versjon` endres ved hver redigering. Tidspunktet skiller bilder på et oppdrag
    med samme id og versjon, for eksempel når SQLite gjenbruker en id etter ny seed,
    så nettleseren aldri viser et bilde fra bufferen (`immutable`) som hører til et
    slettet oppdrag.
    """
    return f"{versjon}-{int(opprettet.timestamp())}"


@dataclass(frozen=True)
class BildeInfo:
    """Det malene får vite om bildet til et oppdrag, uten binærdata (FR-27, AD-16).

    `versjon` er `bildeversjon(...)` og blir `?v=` i URL-en, så et nytt bilde får ny URL.
    """

    bildetekst: str
    bredde: int
    hoyde: int
    versjon: str


@dataclass(frozen=True)
class OppdragVisning:
    """Det malene får vite om et oppdrag. Ingen personfelt (AD-16)."""

    id: int
    tittel: str
    beskrivelse: str
    kategori: str
    postnummer: str
    poststed: str | None
    tidspunkt: datetime
    belop: int | None
    status: str
    oppdragsgiver_id: int
    er_eier: bool
    bilde: BildeInfo | None = None
    # Id-en til valgt hjelper (story 3.3), til `telefon_for_motpart`. Ingen personfelt.
    valgt_hjelper_id: int | None = None

    @property
    def sted(self) -> str:
        """Postnummer med poststed, «0571 Oslo»."""
        return " ".join(del_ for del_ in (self.postnummer, self.poststed) if del_)


@dataclass(frozen=True)
class OppdragRad:
    """En rad i «Oppdrag jeg har lagt ut» (FR-18). Ingen personfelt (AD-16).

    `merker` er handlingsmerkene fra `merker_lagt_ut`, i visningsrekkefølge.
    `antall_interesserte` er antallet som har meldt interesse når status er `apen`, også 0,
    og ellers `None`, så malen ikke viser linja (FR-18). `hjelper` er visningsnavnet til valgt
    hjelper ved Hjelper valgt og Utført, til «Hjelper: {navn}», og ellers `None` (story 3.3).
    """

    id: int
    tittel: str
    status: str
    tidspunkt: datetime
    merker: tuple[str, ...]
    antall_interesserte: int | None = None
    hjelper: str | None = None

    @property
    def gruppe(self) -> str:
        """«Trenger handling», «Pågår» eller «Ferdige» fra `gruppe_lagt_ut` (FR-18, story 3.5)."""
        return gruppe_lagt_ut(self.status, self.merker)


def hent_for_visning(db: Session, oppdrag_id: int, bruker_id: int) -> OppdragVisning:
    """Oppdraget slik brukeren får se det (FR-9).

    Åpne oppdrag kan ses av alle innloggede. Andre statuser kan bare ses av
    oppdragsgiveren og valgt hjelper. Finnes ikke gir `FinnesIkke`, ingen
    tilgang gir `IngenTilgang`. Begge vises som samme 404. Bildet hentes med
    `outerjoin`, uten binærkolonnene (FR-27).
    """
    rad = db.execute(
        select(
            Oppdrag,
            Oppdragsbilde.oppdrag_id.label("bilde_id"),
            Oppdragsbilde.bildetekst,
            Oppdragsbilde.bredde,
            Oppdragsbilde.hoyde,
            Oppdragsbilde.opprettet.label("bilde_opprettet"),
        )
        .outerjoin(Oppdragsbilde, Oppdragsbilde.oppdrag_id == Oppdrag.id)
        .where(Oppdrag.id == oppdrag_id)
    ).first()
    if rad is None:
        raise FinnesIkke
    oppdrag = rad.Oppdrag
    if oppdrag.status != "apen" and bruker_id not in (
        oppdrag.oppdragsgiver_id,
        oppdrag.valgt_hjelper_id,
    ):
        raise IngenTilgang
    return OppdragVisning(
        id=oppdrag.id,
        tittel=oppdrag.tittel,
        beskrivelse=oppdrag.beskrivelse,
        kategori=oppdrag.kategori,
        postnummer=oppdrag.postnummer,
        poststed=poststed(oppdrag.postnummer),
        tidspunkt=oppdrag.tidspunkt,
        belop=oppdrag.belop,
        status=oppdrag.status,
        oppdragsgiver_id=oppdrag.oppdragsgiver_id,
        er_eier=oppdrag.oppdragsgiver_id == bruker_id,
        valgt_hjelper_id=oppdrag.valgt_hjelper_id,
        bilde=None
        if rad.bilde_id is None
        else BildeInfo(
            bildetekst=rad.bildetekst,
            bredde=rad.bredde,
            hoyde=rad.hoyde,
            versjon=bildeversjon(oppdrag.versjon, rad.bilde_opprettet),
        ),
    )


# ---------- redigere og avbryte (FR-6, FR-7, FR-8, AD-2, AD-3) ----------

REDIGERBAR = frozenset({"apen"})  # FR-6: bare mens oppdraget er Åpent
AVBRYTBAR = frozenset({"apen", "hjelper_valgt"})  # FR-7, OVERGANGER


def hent_eget_oppdrag(
    db: Session, oppdrag_id: int, bruker_id: int, *, statuser: Iterable[str]
) -> OppdragVisning:
    """Brukerens eget oppdrag til redigering eller avbrudd (FR-6, FR-7).

    Finnes ikke, ingen tilgang eller en annen eier gir `FinnesIkke`, altså samme
    404 som for et oppdrag som ikke finnes. En status som ikke står i `statuser`,
    gir `Konflikt` til detaljene, som viser gjeldende status (§4.0).
    """
    try:
        oppdrag = hent_for_visning(db, oppdrag_id, bruker_id)
    except IngenTilgang:
        raise FinnesIkke from None
    if not oppdrag.er_eier:
        raise FinnesIkke
    if oppdrag.status not in frozenset(statuser):
        raise Konflikt(KONFLIKT, detaljer_url(oppdrag_id))
    return oppdrag


def skjemaverdier_for(oppdrag: OppdragVisning) -> dict[str, str]:
    """De lagrede verdiene som feltene i redigeringsskjemaet (FR-6, AD-9).

    Tidspunktet blir «25.11.2026» og «09:00» i norsk tid, også når det er passert
    (FR-8). «Uten betaling» (`belop` er `None`) gir `tilbud="uten"` og tomt beløp.
    `bildetekst` er teksten til det lagrede bildet, eller tom (FR-27).
    """
    dato, klokkeslett = tid.skjemaverdier(oppdrag.tidspunkt)
    return {
        "beskrivelse": oppdrag.beskrivelse,
        "bildetekst": oppdrag.bilde.bildetekst if oppdrag.bilde else "",
        "tittel": oppdrag.tittel,
        "kategori": oppdrag.kategori,
        "postnummer": oppdrag.postnummer,
        "dato": dato,
        "klokkeslett": klokkeslett,
        "tilbud": "uten" if oppdrag.belop is None else "belop",
        "belop": "" if oppdrag.belop is None else str(oppdrag.belop),
    }


def rediger_oppdrag(
    db: Session,
    oppdrag_id: int,
    *,
    oppdragsgiver_id: int,
    beskrivelse: str | None,
    tittel: str | None,
    kategori: str | None,
    postnummer: str | None,
    dato: str | None,
    klokkeslett: str | None,
    tilbud: str | None,
    belop: str | None,
    bildetekst: str | None = None,
    bildevalg: Bildevalg = INGEN_BILDEVALG,
) -> None:
    """Lagrer endringene i et åpent oppdrag (FR-6, FR-8, FR-27, NFR-5, AD-2, AD-3).

    Feltene sjekkes først med `valider_oppdrag`, så tekstene og rekkefølgen er de
    samme som ved utlegging. Ved feil sjekkes tilgangen før `RegelBrudd`, så 404
    (`FinnesIkke`) og `Konflikt` går foran 422.

    Så kommer én betinget `UPDATE`, første skriving i transaksjonen: `WHERE` har
    id, status `apen` og eier, men ikke `tidspunkt > nå`, fordi et utgått oppdrag
    skal kunne endres (FR-8). Den lagrer feltene, øker `versjon` og setter
    `vesentlig_endret` til `klokke.na()` bare når tidspunkt, beløp eller
    postnummer faktisk endres (AD-3). `IS DISTINCT FROM` gir riktig svar også
    for `NULL` («Uten betaling»). Endres ingen rad, gir det `FinnesIkke` (finnes
    ikke eller annen eier) eller `Konflikt` (status er endret), og ingenting
    lagres. «database is locked» i SQLite gir også `Konflikt`.

    Bildet skrives etter `UPDATE`-en (AD-2): et nytt bilde lagres eller bytter
    det gamle, «Fjern bildet» sletter det, og ellers oppdateres bildeteksten på
    et lagret bilde. Ingenting av dette rører `vesentlig_endret` (FR-27), men
    `versjon` øker alltid, så bildet får ny URL (`?v=`).
    """
    url = detaljer_url(oppdrag_id)
    na = klokke.na()
    with laas_gir_konflikt(KONFLIKT, url):
        har_lagret_bilde = _har_bilde(db, oppdrag_id)
        try:
            ny = valider_oppdrag(
                beskrivelse=beskrivelse,
                bildevalg=bildevalg,
                bildetekst=bildetekst,
                har_lagret_bilde=har_lagret_bilde,
                tittel=tittel,
                kategori=kategori,
                postnummer=postnummer,
                dato=dato,
                klokkeslett=klokkeslett,
                tilbud=tilbud,
                belop=belop,
                na=na,
            )
        except RegelBrudd:
            hent_eget_oppdrag(db, oppdrag_id, oppdragsgiver_id, statuser=REDIGERBAR)
            raise

        vesentlig = or_(
            Oppdrag.tidspunkt != ny.tidspunkt,
            Oppdrag.belop.is_distinct_from(ny.belop),
            Oppdrag.postnummer != ny.postnummer,
        )
        resultat = db.execute(
            update(Oppdrag)
            .where(
                Oppdrag.id == oppdrag_id,
                Oppdrag.status.in_(REDIGERBAR),
                Oppdrag.oppdragsgiver_id == oppdragsgiver_id,
            )
            .values(
                tittel=ny.tittel,
                beskrivelse=ny.beskrivelse,
                kategori=ny.kategori,
                postnummer=ny.postnummer,
                tidspunkt=ny.tidspunkt,
                belop=ny.belop,
                versjon=Oppdrag.versjon + 1,
                vesentlig_endret=case(
                    (vesentlig, literal(na, UtcDateTime())), else_=Oppdrag.vesentlig_endret
                ),
            )
            .execution_options(synchronize_session="fetch")
        )
        if resultat.rowcount == 1:
            if bildevalg.ny is not None and ny.bildetekst is not None:
                _lagre_bilde(db, oppdrag_id, bildevalg.ny, ny.bildetekst, na)
            elif bildevalg.fjern:
                slett_bilde(db, oppdrag_id)
            elif har_lagret_bilde and ny.bildetekst is not None:
                db.execute(
                    update(Oppdragsbilde)
                    .where(Oppdragsbilde.oppdrag_id == oppdrag_id)
                    .values(bildetekst=ny.bildetekst)
                )
            return
        eier = db.scalar(select(Oppdrag.oppdragsgiver_id).where(Oppdrag.id == oppdrag_id))
    if eier is None or eier != oppdragsgiver_id:
        raise FinnesIkke
    raise Konflikt(KONFLIKT, url)


def avbryt_oppdrag(db: Session, oppdrag_id: int, *, oppdragsgiver_id: int) -> None:
    """Avbryter et oppdrag fra `apen` eller `hjelper_valgt` (FR-7, AD-2).

    Går gjennom `endre_status`, så en annen eier gir `FinnesIkke` og en annen
    status (`utfort`, `avbrutt`) gir `Konflikt`. `valgt_hjelper_id` beholdes.
    Ingen `ikke_passert`: et utgått oppdrag kan også avbrytes (FR-8).
    «database is locked» i SQLite gir `Konflikt`.
    """
    with laas_gir_konflikt(KONFLIKT, detaljer_url(oppdrag_id)):
        endre_status(
            db,
            oppdrag_id,
            fra=tuple(sorted(AVBRYTBAR)),
            til="avbrutt",
            oppdragsgiver_id=oppdragsgiver_id,
        )


# ---------- slettet konto (FR-4, AD-2, AD-8, AD-18) ----------

SLETTES_MED_KONTO = ("apen", "avbrutt")  # FR-4: egne Åpne og Avbrutte slettes


def behandle_slettet_konto(db: Session, bruker_id: int) -> None:
    """Behandler oppdragsdataene til en konto som slettes, etter tabellen i FR-4 (AD-8).

    `profil/service.slett_konto` kaller den etter at gravsteinen er satt. Rekkefølgen er viktig:
    0. Alle samtaler der brukeren er part, slettes med alle meldingene, også motpartens
       (`meldinger.slett_samtaler_for`, story 7.1, AD-19).
    1. Egne Åpne og Avbrutte samles først, så de nylig avbrutte i steg 2 ikke slettes. Første
       skriving er `UPDATE oppdrag SET versjon = versjon + 1` med id, eier og status i `WHERE`
       (AD-2). Endres ikke alle, har en annen forespørsel endret ett av dem, og det gir
       `Konflikt`. Så slettes barna eksplisitt (bildet, interessene og `tidligere_hjelper`) og
       til slutt oppdragene. Ingen `ON DELETE CASCADE`.
    2. Egne med Hjelper valgt blir Avbrutt med `endre_status`, og hjelperen beholdes, så
       hjelperen ser at oppdraget ikke blir noe av (FR-7).
    3. Bildet slettes på egne oppdrag som er igjen (Utført, og Avbrutt fra steg 2, FR-27).
    4. Der brukeren er valgt hjelper ved Hjelper valgt, går oppdraget tilbake til Åpen med
       `hjelperen_gar(..., arsak="slettet")`, så oppdragsgiveren ser «Hjelperen trakk seg» (FR-17, FR-18).
    5. Interessene brukeren har meldt og tilbakemeldingene brukeren har fått, slettes.
    6. Eier brukeren fortsatt et oppdrag som er Åpent eller har Hjelper valgt, eller er brukeren
       valgt hjelper ved Hjelper valgt, har en samtidig forespørsel endret oppdragene etter
       lesingene, og det gir `Konflikt`.

    Tilbakemeldinger brukeren har gitt, røres ikke, og vises som «Slettet bruker». Utførte
    oppdrag beholdes og teller fortsatt i den andre partens profil. `FinnesIkke` fra en
    statusendring blir `Konflikt`, fordi brukeren er part i alle oppdragene her, så det betyr
    at noen har endret dem samtidig. Committer aldri: ruta eier transaksjonen (AD-17).
    """
    with laas_gir_konflikt(KONFLIKT, "/"):
        meldinger.slett_samtaler_for(db, bruker_id)
        try:
            _slett_egne_apne_og_avbrutte(db, bruker_id)
            egne_valgt = db.scalars(
                select(Oppdrag.id)
                .where(Oppdrag.oppdragsgiver_id == bruker_id, Oppdrag.status == "hjelper_valgt")
                .order_by(Oppdrag.id)
            ).all()
            for oppdrag_id in egne_valgt:
                endre_status(
                    db, oppdrag_id, fra="hjelper_valgt", til="avbrutt", oppdragsgiver_id=bruker_id
                )
            egne_igjen = db.scalars(
                select(Oppdrag.id).where(Oppdrag.oppdragsgiver_id == bruker_id).order_by(Oppdrag.id)
            ).all()
            for oppdrag_id in egne_igjen:
                slett_bilde(db, oppdrag_id)
            som_hjelper = db.scalars(
                select(Oppdrag.id)
                .where(Oppdrag.valgt_hjelper_id == bruker_id, Oppdrag.status == "hjelper_valgt")
                .order_by(Oppdrag.id)
            ).all()
            for oppdrag_id in som_hjelper:
                hjelperen_gar(db, oppdrag_id, hjelper_id=bruker_id, arsak="slettet")
        except FinnesIkke:
            raise Konflikt(KONFLIKT, "/") from None
        db.execute(delete(Interesse).where(Interesse.bruker_id == bruker_id))
        db.execute(delete(Tilbakemelding).where(Tilbakemelding.mottaker_id == bruker_id))
        # En samtidig endring etter lesingene over (hjelperen trakk seg mellom steg 1 og 2, eller en
        # oppdragsgiver valgte brukeren etter steg 4) kan ha etterlatt et oppdrag gravsteinen eier som
        # Åpent eller med Hjelper valgt, eller der den er valgt hjelper. Da rulles alt tilbake.
        igjen = db.scalar(
            select(
                select(Oppdrag.id)
                .where(
                    or_(
                        and_(
                            Oppdrag.oppdragsgiver_id == bruker_id,
                            Oppdrag.status.in_(("apen", "hjelper_valgt")),
                        ),
                        and_(Oppdrag.valgt_hjelper_id == bruker_id, Oppdrag.status == "hjelper_valgt"),
                    )
                )
                .exists()
            )
        )
        if igjen:
            raise Konflikt(KONFLIKT, "/")
        db.flush()


def _slett_egne_apne_og_avbrutte(db: Session, bruker_id: int) -> None:
    """Steg 1 i `behandle_slettet_konto`: egne Åpne og Avbrutte med barna (FR-4, AD-2)."""
    ider = db.scalars(
        select(Oppdrag.id).where(
            Oppdrag.oppdragsgiver_id == bruker_id, Oppdrag.status.in_(SLETTES_MED_KONTO)
        )
    ).all()
    if not ider:
        return
    resultat = db.execute(
        update(Oppdrag)
        .where(
            Oppdrag.id.in_(ider),
            Oppdrag.oppdragsgiver_id == bruker_id,
            Oppdrag.status.in_(SLETTES_MED_KONTO),
        )
        .values(versjon=Oppdrag.versjon + 1)
    )
    if resultat.rowcount != len(ider):
        raise Konflikt(KONFLIKT, "/")
    db.execute(delete(Oppdragsbilde).where(Oppdragsbilde.oppdrag_id.in_(ider)))
    db.execute(delete(Interesse).where(Interesse.oppdrag_id.in_(ider)))
    db.execute(delete(TidligereHjelper).where(TidligereHjelper.oppdrag_id.in_(ider)))
    db.execute(delete(Oppdrag).where(Oppdrag.id.in_(ider)))


# ---------- «Mine oppdrag» (FR-8, FR-18, NFR-11, AD-3) ----------

# Handlingsmerkene hos oppdragsgiveren, ordrett fra FR-18 (EXPERIENCE.md § Merker, story 3.5).
VELG_HJELPER = "Velg hjelper"
HJELPEREN_TRAKK_SEG = "Hjelperen trakk seg"
# Handlingsmerket for begge parter ved Hjelper valgt når tidspunktet er passert, ordrett fra FR-18
# (story 4.1).
ER_JOBBEN_GJORT = "Er jobben gjort?"
# Handlingsmerket for begge parter ved Utført til tilbakemeldingen er gitt, ordrett fra FR-18 (story 4.2).
GI_TILBAKEMELDING = "Gi tilbakemelding"
# Årsakene i den nyeste raden i `tidligere_hjelper` som gir «Hjelperen trakk seg» (FR-17, FR-4).
ARSAKER_TRAKK_SEG = frozenset({"trakk_seg", "slettet"})

# Gruppene i begge fanene, ordrett og i visningsrekkefølge (FR-18, EXPERIENCE.md § Grupper).
TRENGER_HANDLING = "Trenger handling"
PAGAR = "Pågår"
FERDIGE = "Ferdige"
GRUPPER = (TRENGER_HANDLING, PAGAR, FERDIGE)
# Id-en til gruppens `h2` (`aria-labelledby`), uten æøå.
GRUPPENOKKEL = {TRENGER_HANDLING: "trenger-handling", PAGAR: "pagar", FERDIGE: "ferdige"}

# Fanene i «Mine oppdrag» (UX-DR23). Verdien av `?fane=`.
FANE_LAGT_UT = "lagt-ut"
FANE_HJELPER = "hjelper"


def hjelperen_trakk_seg(status: str, nyeste_arsak: str | None) -> bool:
    """Om oppdragsgiveren skal se «Hjelperen trakk seg» (FR-17, FR-18, FR-4, AD-3).

    Status `apen` og årsaken i den nyeste raden i `tidligere_hjelper` for oppdraget er
    `trakk_seg` eller `slettet`. Velges en ny hjelper, er status ikke lenger Åpen, og det
    samme gjelder ved avbrudd. Fjernes den nye hjelperen, er den nyeste raden `fjernet`, så
    merket kommer ikke tilbake. Tidspunktet spiller ingen rolle (story 3.5).
    """
    return status == "apen" and nyeste_arsak in ARSAKER_TRAKK_SEG


def merker_lagt_ut(
    status: str,
    tidspunkt: datetime,
    *,
    na: datetime,
    antall_interesserte: int = 0,
    hjelperen_trakk_seg: bool = False,
    skal_gi: bool = False,
) -> tuple[str, ...]:
    """Handlingsmerkene på et eget oppdrag, beregnet ved lesing (FR-8, FR-18, AD-3).

    I fast visningsrekkefølge (story 3.5):
    1. «Hjelperen trakk seg»: `hjelperen_trakk_seg` (fra regelen med samme navn).
    2. «Velg hjelper»: status `apen`, tidspunktet ikke passert, og minst én interessert.
    3. «Tidspunktet er passert»: status `apen` og `utgatt(tidspunkt)`. Står i stedet for
       «Velg hjelper» når tidspunktet er passert.
    4. «Er jobben gjort?»: status `hjelper_valgt` og `utgatt(tidspunkt)` (FR-19, story 4.1).
       Kan ikke stå sammen med de andre, som alle krever Åpen.
    5. «Gi tilbakemelding»: status `utfort` og `skal_gi` (fra `skal_gi_tilbakemelding`:
       ikke gitt, og motparten er ikke slettet, FR-20, story 4.2). Står alene.

    Lista, gruppene, tallet i menyen og detaljene bruker alle denne funksjonen, så de aldri spriker.
    """
    merker: list[str] = []
    if hjelperen_trakk_seg:
        merker.append(HJELPEREN_TRAKK_SEG)
    if status == "apen":
        if utgatt(tidspunkt, na=na):
            merker.append(TIDSPUNKTET_ER_PASSERT)
        elif antall_interesserte > 0:
            merker.append(VELG_HJELPER)
    if status == "hjelper_valgt" and utgatt(tidspunkt, na=na):
        merker.append(ER_JOBBEN_GJORT)
    if status == "utfort" and skal_gi:
        merker.append(GI_TILBAKEMELDING)
    return tuple(merker)


def gruppe_lagt_ut(status: str, merker: tuple[str, ...]) -> str:
    """Gruppen til en rad i «Oppdrag jeg har lagt ut» (FR-18).

    Med minst ett merke «Trenger handling». Uten merke gir Åpen og Hjelper valgt «Pågår», og
    Utført og Avbrutt «Ferdige».
    """
    if merker:
        return TRENGER_HANDLING
    return PAGAR if status in ("apen", "hjelper_valgt") else FERDIGE


def gruppe_hjelper(situasjon: str, merker: tuple[str, ...]) -> str:
    """Gruppen til en rad i «Oppdrag jeg hjelper med», etter brukerens situasjon (FR-18).

    Med minst ett merke «Trenger handling». Uten merke gir «Venter på svar» og «Du er valgt»
    «Pågår», og de seks andre situasjonene «Ferdige», også når oppdraget fortsatt er Åpent.
    """
    if merker:
        return TRENGER_HANDLING
    return PAGAR if situasjon in (VENTER_PA_SVAR, DU_ER_VALGT) else FERDIGE


@dataclass(frozen=True)
class Gruppe:
    """En gruppe i «Mine oppdrag»: navnet (`h2`), id-nøkkelen og radene (FR-18, AD-16)."""

    navn: str
    nokkel: str
    rader: tuple[Any, ...]


def sorter_i_grupper(rader: Iterable[OppdragRad | HjelperRad]) -> list[Gruppe]:
    """Radene i gruppene «Trenger handling», «Pågår» og «Ferdige», i den rekkefølgen (FR-18).

    Hver rad står i nøyaktig én gruppe (`rad.gruppe`), og en gruppe uten rader er ikke med.
    Radene må komme sortert som i FR-10: tidspunkt, så når oppdraget ble lagt ut, så id
    (`lagt_ut_av` og `hjelper_med` gir det). «Trenger handling» og «Pågår» beholder den
    rekkefølgen, tidligste først. «Ferdige» sorteres stabilt på tidspunkt med nyeste først,
    så like tidspunkt fortsatt står med eldste utlagte først, og så id.
    """
    delt: dict[str, list[Any]] = {navn: [] for navn in GRUPPER}
    for rad in rader:
        delt[rad.gruppe].append(rad)
    delt[TRENGER_HANDLING].sort(key=lambda rad: rad.tidspunkt)
    delt[PAGAR].sort(key=lambda rad: rad.tidspunkt)
    delt[FERDIGE].sort(key=lambda rad: rad.tidspunkt, reverse=True)
    return [Gruppe(navn, GRUPPENOKKEL[navn], tuple(delt[navn])) for navn in GRUPPER if delt[navn]]


def standardfane(lagt_ut: Iterable[OppdragRad], hjelper: Iterable[HjelperRad]) -> str:
    """Fanen «Mine oppdrag» åpner uten `?fane=` (UX-DR23, EXPERIENCE.md § tabs).

    «Lagt ut» når den har en rad med merker, ellers «hjelper med» når den har det, ellers
    «lagt ut».
    """
    if any(rad.merker for rad in lagt_ut):
        return FANE_LAGT_UT
    if any(rad.merker for rad in hjelper):
        return FANE_HJELPER
    return FANE_LAGT_UT


def _nyeste_arsak(bruker_id: int | None = None) -> Any:
    """Korrelert subquery: årsaken i den nyeste raden i `tidligere_hjelper` for `Oppdrag.id`.

    Nyeste er høyeste `tidspunkt`, så høyeste `id`, med `LIMIT 1`. Med `bruker_id` bare den
    brukerens rader («Oppdrag jeg hjelper med»), uten `slettet`, som bare en slettet konto har
    og som ikke har noen situasjon (story 4.5). Ellers alle radene for oppdraget
    («Hjelperen trakk seg» hos oppdragsgiveren, også `slettet`).
    """
    vilkar = [TidligereHjelper.oppdrag_id == Oppdrag.id]
    if bruker_id is not None:
        vilkar.append(TidligereHjelper.bruker_id == bruker_id)
        vilkar.append(TidligereHjelper.arsak != "slettet")
    return (
        select(TidligereHjelper.arsak)
        .where(*vilkar)
        .order_by(TidligereHjelper.tidspunkt.desc(), TidligereHjelper.id.desc())
        .limit(1)
        .correlate(Oppdrag)
        .scalar_subquery()
    )


def nyeste_arsak(db: Session, oppdrag_id: int) -> str | None:
    """Årsaken i den nyeste raden i `tidligere_hjelper` for oppdraget, eller `None` (detaljene)."""
    return db.scalar(select(_nyeste_arsak()).where(Oppdrag.id == oppdrag_id))


# Statusene der raden for oppdragsgiveren viser «Hjelper: {navn}» (story 3.3, FR-18).
HJELPER_SYNLIG = frozenset({"hjelper_valgt", "utfort"})


def lagt_ut_av(db: Session, bruker_id: int) -> list[OppdragRad]:
    """Oppdragene brukeren har lagt ut, med merker og antall interesserte (FR-14, FR-18, AD-3).

    Sortert etter tidspunkt, tidligste først, så etter når oppdraget ble lagt ut,
    eldste først, og til sist etter id, så rekkefølgen alltid er fast (som FR-10).
    `klokke.na()` leses én gang, så alle radene bruker samme grense. Antallet
    interesserte kommer fra én gruppert spørring for alle brukerens oppdrag, og står bare
    på åpne oppdrag. Navnet på valgt hjelper står ved Hjelper valgt og Utført, hentet med
    `hent_offentlige_brukere` for alle radene samtidig (story 3.3). Ved Avbrutt står det ikke.
    Årsaken i den nyeste raden i `tidligere_hjelper` kommer fra en korrelert subquery i samme
    spørring, og gir «Hjelperen trakk seg» gjennom `hjelperen_trakk_seg` (story 3.5). Om brukeren har
    gitt tilbakemelding, kommer fra en korrelert `EXISTS` i samme spørring, og om hjelperen er slettet
    fra navnene som allerede hentes, så merket «Gi tilbakemelding» (`skal_gi_tilbakemelding`) ikke gir
    flere spørringer (story 4.2). En hjelper som mangler, regnes som slettet.
    """
    na = klokke.na()
    rader = db.execute(
        select(
            Oppdrag.id,
            Oppdrag.tittel,
            Oppdrag.status,
            Oppdrag.tidspunkt,
            Oppdrag.valgt_hjelper_id,
            _nyeste_arsak().label("tidligere"),
            _har_gitt(bruker_id).label("har_gitt"),
        )
        .where(Oppdrag.oppdragsgiver_id == bruker_id)
        .order_by(Oppdrag.tidspunkt, Oppdrag.opprettet, Oppdrag.id)
    ).all()
    antall: dict[int, int] = {
        oppdrag_id: tall
        for oppdrag_id, tall in db.execute(
            select(Interesse.oppdrag_id, func.count())
            .join(Oppdrag, Oppdrag.id == Interesse.oppdrag_id)
            .where(Oppdrag.oppdragsgiver_id == bruker_id)
            .group_by(Interesse.oppdrag_id)
        )
    }
    hjelpere = hent_offentlige_brukere(
        db,
        [rad.valgt_hjelper_id for rad in rader if rad.status in HJELPER_SYNLIG and rad.valgt_hjelper_id],
    )
    return [
        OppdragRad(
            id=rad.id,
            tittel=rad.tittel,
            status=rad.status,
            tidspunkt=rad.tidspunkt,
            merker=merker_lagt_ut(
                rad.status,
                rad.tidspunkt,
                na=na,
                antall_interesserte=antall.get(rad.id, 0),
                hjelperen_trakk_seg=hjelperen_trakk_seg(rad.status, rad.tidligere),
                skal_gi=skal_gi_tilbakemelding(
                    rad.status,
                    har_gitt=bool(rad.har_gitt),
                    motpart_slettet=rad.valgt_hjelper_id not in hjelpere
                    or hjelpere[rad.valgt_hjelper_id].slettet,
                ),
            ),
            antall_interesserte=antall.get(rad.id, 0) if rad.status == "apen" else None,
            hjelper=hjelpere[rad.valgt_hjelper_id].visningsnavn
            if rad.status in HJELPER_SYNLIG and rad.valgt_hjelper_id in hjelpere
            else None,
        )
        for rad in rader
    ]


# Situasjonene i «Oppdrag jeg hjelper med», ordrett fra FR-18 (EXPERIENCE.md § Mine oppdrag).
VENTER_PA_SVAR = "Venter på svar"
SITUASJON_PASSERT = "Tidspunktet er passert"
IKKE_VALGT = "Ikke valgt"
AVBRUTT = "Avbrutt"
DU_ER_VALGT = "Du er valgt"
UTFORT = "Utført"
DU_ER_IKKE_LENGER_VALGT = "Du er ikke lenger valgt"
DU_TRAKK_DEG = "Du trakk deg"
# Situasjonene der raden kan åpnes (FR-9). De andre viser «bare tittel og status», unntatt
# «Avbrutt» for valgt hjelper, som også kan åpnes (FR-7). Se `kan_apnes`.
SITUASJONER_MED_LENKE = frozenset({VENTER_PA_SVAR, SITUASJON_PASSERT, DU_ER_VALGT, UTFORT})
# Situasjonene etter at valgt hjelper gikk (story 3.4): «Som for andre innloggede» (FR-9), altså en
# lenkerad bare når status er Åpen.
SITUASJONER_SOM_ANDRE = frozenset({DU_ER_IKKE_LENGER_VALGT, DU_TRAKK_DEG})
# Situasjonen etter den nyeste raden i `tidligere_hjelper` (FR-17, FR-18).
SITUASJON_ETTER_ARSAK = {"fjernet": DU_ER_IKKE_LENGER_VALGT, "trakk_seg": DU_TRAKK_DEG}


def kan_apnes(situasjon: str, *, er_valgt_hjelper: bool, status: str | None = None) -> bool:
    """Om raden i «Oppdrag jeg hjelper med» er en lenkerad (FR-9, FR-18, FR-7).

    Valgt hjelper kan alltid åpne oppdraget («Du er valgt», «Utført», «Avbrutt»). Ellers
    bare «Venter på svar» og «Tidspunktet er passert»; «Ikke valgt» og «Avbrutt» uten valgt
    hjelper viser bare tittel og status. «Du er ikke lenger valgt» og «Du trakk deg» er som for
    andre innloggede: en lenkerad når `status` er Åpen, og ellers ikke (story 3.4).
    """
    if er_valgt_hjelper:
        return True
    if situasjon in SITUASJONER_SOM_ANDRE:
        return status == "apen"
    return situasjon in SITUASJONER_MED_LENKE


@dataclass(frozen=True)
class HjelperRad:
    """En rad i «Oppdrag jeg hjelper med» (FR-18). Ingen personfelt (AD-16).

    `situasjon` er fra `situasjon_hjelper`, og `lenke` sier om raden kan åpnes. `merker`
    er handlingsmerkene fra `merker_hjelper` (story 3.2), og `gruppe` kommer fra
    `gruppe_hjelper` (story 3.5).
    """

    id: int
    tittel: str
    status: str
    tidspunkt: datetime
    situasjon: str
    lenke: bool
    merker: tuple[str, ...] = ()

    @property
    def gruppe(self) -> str:
        """«Trenger handling», «Pågår» eller «Ferdige» fra `gruppe_hjelper` (FR-18, story 3.5)."""
        return gruppe_hjelper(self.situasjon, self.merker)

    @property
    def situasjon_synlig(self) -> bool:
        """Når situasjonen er lik statusen («Avbrutt»), vises bare statusmerket (EXPERIENCE.md)."""
        return self.situasjon != domene.status_tekst(self.status)


def situasjon_hjelper(
    status: str,
    tidspunkt: datetime,
    valgt_hjelper_id: int | None,
    bruker_id: int,
    *,
    na: datetime,
    har_interesse: bool = True,
    tidligere: str | None = None,
) -> str:
    """Brukerens situasjon, beregnet ved lesing (FR-18, AD-3).

    Prioriteten er valgt hjelper, så interesse, så den nyeste raden i `tidligere_hjelper`
    (story 3.4), så en som trakk seg og meldte interesse på nytt, ser «Venter på svar».

    Radene for valgt hjelper i FR-18 (story 3.3), med eller uten interesse:
    - Hjelper valgt: «Du er valgt».
    - Utført: «Utført».
    - Avbrutt: «Avbrutt» (FR-7).

    De fire radene for «Har interesse» (`har_interesse`):
    - Åpen, ikke passert: «Venter på svar».
    - Åpen, passert (FR-8): «Tidspunktet er passert».
    - En annen valgt hjelper (Hjelper valgt, Utført eller Avbrutt): «Ikke valgt».
    - Avbrutt uten valgt hjelper: «Avbrutt».

    Uten interesse, etter `tidligere` (årsaken i den nyeste raden, FR-17):
    - `fjernet`: «Du er ikke lenger valgt».
    - `trakk_seg`: «Du trakk deg».

    En status uten rad i tabellen gir `ValueError`, også Åpen med brukeren som valgt
    hjelper, som overgangen i story 3.4 ikke etterlater, og uten interesse og uten en
    `tidligere` som har en situasjon (`slettet` gjelder en slettet konto, som ikke ser fanen).
    """
    if valgt_hjelper_id is not None and valgt_hjelper_id == bruker_id:
        valgt = {"hjelper_valgt": DU_ER_VALGT, "utfort": UTFORT, "avbrutt": AVBRUTT}
        if status not in valgt:
            raise ValueError(f"Ingen situasjon for valgt hjelper med status {status!r}.")
        return valgt[status]
    if not har_interesse:
        if tidligere not in SITUASJON_ETTER_ARSAK:
            raise ValueError(f"Ingen situasjon uten interesse med årsak {tidligere!r}.")
        return SITUASJON_ETTER_ARSAK[tidligere]
    if status == "apen":
        return SITUASJON_PASSERT if utgatt(tidspunkt, na=na) else VENTER_PA_SVAR
    if valgt_hjelper_id is not None and status in ("hjelper_valgt", "utfort", "avbrutt"):
        return IKKE_VALGT
    if status == "avbrutt":
        return AVBRUTT
    raise ValueError(f"Ingen situasjon for status {status!r} uten valgt hjelper.")


def merker_hjelper(
    situasjon: str,
    opprettet: datetime | None,
    vesentlig_endret: datetime | None,
    *,
    tidspunkt: datetime,
    na: datetime,
    skal_gi: bool = False,
) -> tuple[str, ...]:
    """Handlingsmerkene på en rad i «Oppdrag jeg hjelper med» (FR-6, FR-18, AD-3).

    - «Oppdraget er endret etter at du meldte interesse»: situasjonen er «Venter på svar» og
      `meldt_for_endring` (story 3.2).
    - «Er jobben gjort?»: situasjonen er «Du er valgt» (Hjelper valgt) og `utgatt(tidspunkt)`
      (FR-19, story 4.1).
    - «Gi tilbakemelding»: situasjonen er «Utført» (valgt hjelper) og `skal_gi` (fra
      `skal_gi_tilbakemelding`, FR-20, story 4.2).

    «Tidspunktet er passert», «Ikke valgt», «Utført» og «Avbrutt» er situasjoner, ikke merker (FR-18).
    Teller i menyen fra story 3.5. `opprettet` er `None` for valgt hjelper uten interesse, og da er
    situasjonen aldri «Venter på svar». Detaljene kaller den uten `skal_gi`, fordi skjemaet
    selv står der (spec 4.2, mockupen key-tilbakemelding.html).
    """
    if (
        situasjon == VENTER_PA_SVAR
        and opprettet is not None
        and meldt_for_endring(opprettet, vesentlig_endret)
    ):
        return (ENDRET_ETTER_INTERESSE,)
    if situasjon == DU_ER_VALGT and utgatt(tidspunkt, na=na):
        return (ER_JOBBEN_GJORT,)
    if situasjon == UTFORT and skal_gi:
        return (GI_TILBAKEMELDING,)
    return ()


def hjelper_med(db: Session, bruker_id: int) -> list[HjelperRad]:
    """Oppdragene brukeren har meldt interesse for, er valgt hjelper på eller har gått fra, med
    én situasjon hver (FR-18, AD-3).

    `outerjoin` på brukerens egen interesse, og `interesse IS NOT NULL OR valgt_hjelper_id =
    bruker OR` en rad i `tidligere_hjelper`, så valgt hjelper uten interesse (story 3.3, seed
    «Bytte lyspære i taket») og en hjelper som er fjernet eller trakk seg (story 3.4) også er med.
    Årsaken i brukerens nyeste rad i `tidligere_hjelper` (`tidspunkt`, så `id`, høyeste først)
    kommer fra en korrelert subquery med `LIMIT 1`, så flere rader gir én rad per oppdrag. Unik
    interesse per bruker og oppdrag gir høyst én rad per oppdrag. Sortert som `lagt_ut_av`:
    tidspunkt, så når oppdraget ble lagt ut, så id, så `sorter_i_grupper` kan dele dem i
    grupper (story 3.5). `klokke.na()` leses én gang. `lenke` kommer fra `kan_apnes`, og
    `merker` fra `merker_hjelper`, med `interesse.opprettet` (`NULL` uten interesse) og
    `oppdrag.vesentlig_endret` fra samme spørring (FR-6). «Gi tilbakemelding» (story 4.2): om brukeren
    har gitt tilbakemelding, kommer fra en korrelert `EXISTS` i samme spørring, og om oppdragsgiveren
    er slettet fra én `hent_offentlige_brukere` for de utførte oppdragene der brukeren er valgt hjelper,
    så antallet spørringer er fast. En oppdragsgiver som mangler, regnes som slettet.
    """
    na = klokke.na()
    nyeste = _nyeste_arsak(bruker_id)
    rader = db.execute(
        select(
            Oppdrag.id,
            Oppdrag.tittel,
            Oppdrag.status,
            Oppdrag.tidspunkt,
            Oppdrag.oppdragsgiver_id,
            Oppdrag.valgt_hjelper_id,
            Oppdrag.vesentlig_endret,
            Interesse.id.label("interesse_id"),
            Interesse.opprettet.label("meldt"),
            nyeste.label("tidligere"),
            _har_gitt(bruker_id).label("har_gitt"),
        )
        .select_from(Oppdrag)
        .outerjoin(
            Interesse, (Interesse.oppdrag_id == Oppdrag.id) & (Interesse.bruker_id == bruker_id)
        )
        .where(
            or_(
                Interesse.id.is_not(None),
                Oppdrag.valgt_hjelper_id == bruker_id,
                nyeste.is_not(None),
            )
        )
        .order_by(Oppdrag.tidspunkt, Oppdrag.opprettet, Oppdrag.id)
    ).all()
    oppdragsgivere = hent_offentlige_brukere(
        db,
        [rad.oppdragsgiver_id for rad in rader if rad.status == "utfort" and rad.valgt_hjelper_id == bruker_id],
    )
    ut = []
    for rad in rader:
        situasjon = situasjon_hjelper(
            rad.status,
            rad.tidspunkt,
            rad.valgt_hjelper_id,
            bruker_id,
            na=na,
            har_interesse=rad.interesse_id is not None,
            tidligere=rad.tidligere,
        )
        ut.append(
            HjelperRad(
                id=rad.id,
                tittel=rad.tittel,
                status=rad.status,
                tidspunkt=rad.tidspunkt,
                situasjon=situasjon,
                lenke=kan_apnes(
                    situasjon, er_valgt_hjelper=rad.valgt_hjelper_id == bruker_id, status=rad.status
                ),
                merker=merker_hjelper(
                    situasjon,
                    rad.meldt,
                    rad.vesentlig_endret,
                    tidspunkt=rad.tidspunkt,
                    na=na,
                    skal_gi=rad.valgt_hjelper_id == bruker_id and skal_gi_tilbakemelding(
                        rad.status,
                        har_gitt=bool(rad.har_gitt),
                        motpart_slettet=rad.oppdragsgiver_id not in oppdragsgivere
                        or oppdragsgivere[rad.oppdragsgiver_id].slettet,
                    ),
                ),
            )
        )
    return ut


def antall_trenger_handling(db: Session, bruker_id: int) -> int:
    """Menykroken `(db, bruker_id) -> int`: antall oppdrag under «Trenger handling» i begge
    fanene (FR-18, NFR-11, AR-13, AD-3).

    Regnes fra `lagt_ut_av` og `hjelper_med`, ikke med en egen `COUNT`, så lista og tallet
    aldri kan vise forskjellig. Et oppdrag med flere merker telles én gang. Oppdragsgiveren
    kan ikke ha interesse i eget oppdrag eller være valgt hjelper på det, så ingen oppdrag
    står i begge fanene. Ingenting lagres om hva brukeren har sett.
    """
    lagt_ut = sum(1 for rad in lagt_ut_av(db, bruker_id) if rad.merker)
    return lagt_ut + sum(1 for rad in hjelper_med(db, bruker_id) if rad.merker)


def menytall(db: Session, bruker_id: int) -> domene.Menytall:
    """Menykroken `(db, bruker_id) -> Menytall` (NFR-11, FR-29, AD-3, AD-19, story 7.2).

    `mine_oppdrag` er `antall_trenger_handling`, uendret, og `meldinger` er
    `meldinger.antall_uleste`, med én spørring.
    """
    return domene.Menytall(
        mine_oppdrag=antall_trenger_handling(db, bruker_id),
        meldinger=meldinger.antall_uleste(db, bruker_id),
    )


# ---------- oversikten (FR-10, FR-11) ----------


@dataclass(frozen=True)
class OppdragKort:
    """Et kort i oversikten: det kortet viser, og id-en til lenken. Ingen personfelt (AD-16)."""

    id: int
    tittel: str
    kategori: str
    postnummer: str
    poststed: str | None
    tidspunkt: datetime
    belop: int | None
    # `bildeversjon(...)` når oppdraget har bilde (`?v=` i URL-en til miniatyren), ellers None.
    bildeversjon: str | None = None

    @property
    def sted(self) -> str:
        """Postnummer med poststed, «0571 Oslo»."""
        return " ".join(del_ for del_ in (self.postnummer, self.poststed) if del_)


def ledige_oppdrag(
    db: Session, *, postnummer: str, kategori: str | None, bruker_id: int
) -> list[OppdragKort]:
    """Åpne oppdrag i postnummeret der tidspunktet ikke er passert (FR-8, FR-10, FR-11).

    Brukerens egne vises ikke. `kategori=None` gir alle kategorier. Sortert
    etter tidspunkt, så etter når oppdraget ble lagt ut, eldste først, og til
    sist etter id, så rekkefølgen alltid er fast. Bildet finnes med `outerjoin`
    på `oppdragsbilde`, uten binærkolonnene (FR-27).
    """
    vilkar = [
        Oppdrag.status == "apen",
        Oppdrag.postnummer == postnummer,
        Oppdrag.oppdragsgiver_id != bruker_id,
        ikke_utgatt(),
    ]
    if kategori is not None:
        vilkar.append(Oppdrag.kategori == kategori)
    rader = db.execute(
        select(
            Oppdrag.id,
            Oppdrag.tittel,
            Oppdrag.kategori,
            Oppdrag.postnummer,
            Oppdrag.tidspunkt,
            Oppdrag.belop,
            Oppdrag.versjon,
            Oppdragsbilde.oppdrag_id.label("bilde_id"),
            Oppdragsbilde.opprettet.label("bilde_opprettet"),
        )
        .outerjoin(Oppdragsbilde, Oppdragsbilde.oppdrag_id == Oppdrag.id)
        .where(*vilkar)
        .order_by(Oppdrag.tidspunkt, Oppdrag.opprettet, Oppdrag.id)
    ).all()
    sted = poststed(postnummer)
    return [
        OppdragKort(
            id=rad.id,
            tittel=rad.tittel,
            kategori=rad.kategori,
            postnummer=rad.postnummer,
            poststed=sted,
            tidspunkt=rad.tidspunkt,
            belop=rad.belop,
            bildeversjon=None if rad.bilde_id is None else bildeversjon(rad.versjon, rad.bilde_opprettet),
        )
        for rad in rader
    ]


# ---------- erfaring (FR-9, FR-14, FR-21, AR-13) ----------


@dataclass(frozen=True)
class MottattTilbakemelding:
    """Tilbakemeldingen med giverens offentlige navn og eventuell profillenke (FR-21)."""

    vurdering: int
    kommentar: str | None
    giver: str
    giver_id: int | None
    mottaker_rolle: str
    opprettet: datetime


def mottatte_tilbakemeldinger(db: Session, mottaker_id: int) -> tuple[MottattTilbakemelding, ...]:
    """Leser mottatte tilbakemeldinger nyeste først, med ett batchet giveroppslag."""
    rader = db.execute(
        select(
            Tilbakemelding.vurdering, Tilbakemelding.kommentar, Tilbakemelding.giver_id,
            Tilbakemelding.opprettet, Oppdrag.valgt_hjelper_id,
        )
        .join(Oppdrag, Oppdrag.id == Tilbakemelding.oppdrag_id)
        .where(Tilbakemelding.mottaker_id == mottaker_id)
        .order_by(Tilbakemelding.opprettet.desc(), Tilbakemelding.id.desc())
    ).all()
    givere = hent_offentlige_brukere(db, (rad.giver_id for rad in rader))
    tilbakemeldinger: list[MottattTilbakemelding] = []
    for rad in rader:
        giver = givere.get(rad.giver_id)
        tilbakemeldinger.append(MottattTilbakemelding(
            vurdering=rad.vurdering,
            kommentar=rad.kommentar,
            giver=giver.visningsnavn if giver is not None else SLETTET_BRUKER,
            giver_id=giver.id if giver is not None and not giver.slettet else None,
            mottaker_rolle="hjelper" if mottaker_id == rad.valgt_hjelper_id else "oppdragsgiver",
            opprettet=rad.opprettet,
        ))
    return tuple(tilbakemeldinger)


def erfaring(db: Session, bruker_ids: Iterable[int]) -> dict[int, domene.Erfaring]:
    """Teller utførte oppdrag som valgt hjelper og alle mottatte vurderinger i én spørring."""
    ider = sorted(set(bruker_ids))
    if not ider:
        return {}
    tall: dict[int, dict[str, int]] = {bruker_id: {} for bruker_id in ider}
    vurderinger: dict[int, tuple[float | None, int]] = {}
    # Aggreger hver tabell separat. NULL-kategori markerer raden med vurderinger.
    kategori_telling = (
        select(Oppdrag.valgt_hjelper_id, Oppdrag.kategori, func.count(), null())
        .where(Oppdrag.status == "utfort", Oppdrag.valgt_hjelper_id.in_(ider))
        .group_by(Oppdrag.valgt_hjelper_id, Oppdrag.kategori)
    )
    vurdering_telling = (
        select(Tilbakemelding.mottaker_id, null(), func.count(), func.avg(Tilbakemelding.vurdering))
        .where(Tilbakemelding.mottaker_id.in_(ider))
        .group_by(Tilbakemelding.mottaker_id)
    )
    for bruker_id, kategori, antall, snitt in db.execute(kategori_telling.union_all(vurdering_telling)):
        if kategori is None:
            vurderinger[bruker_id] = (float(snitt), antall)
        else:
            tall[bruker_id][kategori] = antall
    resultat: dict[int, domene.Erfaring] = {}
    for bruker_id, per in tall.items():
        snitt, antall = vurderinger.get(bruker_id, (None, 0))
        resultat[bruker_id] = domene.Erfaring(
            fullforte=sum(per.values()),
            per_kategori=tuple(
                (kode, per[kode]) for kode, _ in domene.KATEGORIER if per.get(kode)
            ),
            snitt=snitt,
            antall_vurderinger=antall,
        )
    return resultat
