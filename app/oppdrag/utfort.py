"""Markere oppdraget som utført (FR-19, AD-2, AD-3, AD-9).

Flyttet ut av `service.py` uendret 2026-12-12. Se oversikten i `service.py`. Funksjonene her
committer aldri (AD-17).
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import ColumnElement, and_, or_
from sqlalchemy.orm import Session

from app.core import klokke, tid
from app.core.db import laas_gir_konflikt
from app.core.feil import FinnesIkke, IngenTilgang
from app.oppdrag.models import Oppdrag
from app.oppdrag.felles import KONFLIKT, detaljer_url, utgatt
from app.oppdrag.status import endre_status
from app.oppdrag.visning import OppdragVisning, hent_for_visning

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
