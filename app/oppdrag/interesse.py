"""Melde og trekke interesse, og lista over interesserte (FR-6, FR-12–FR-14, AD-2, AD-3).

Flyttet ut av `service.py` uendret 2026-12-12. Se oversikten i `service.py`. Funksjonene her
committer aldri (AD-17).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import ColumnElement, delete, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core import domene, klokke
from app.core.db import laas_gir_konflikt
from app.core.feil import Konflikt, RegelBrudd
from app.identity.service import (
    OffentligBruker,
    hent_offentlige_brukere,
)
from app.oppdrag import meldinger
from app.oppdrag.models import Interesse, Oppdrag
from app.oppdrag.felles import KONFLIKT, detaljer_url, ikke_utgatt, melding_for_lang, utgatt
from app.oppdrag.status import _avvis, er_fjernet
from app.oppdrag.visning import OppdragVisning
from app.oppdrag.oversikt import erfaring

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
