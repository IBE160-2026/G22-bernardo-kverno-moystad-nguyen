"""Telefonnummeret til motparten (FR-16, AD-3, AD-16). Eneste vei til et telefonnummer i en mal.

Flyttet ut av `service.py` uendret 2026-12-12. Se oversikten i `service.py`.
"""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.identity.service import (
    hent_offentlige_brukere,
    hent_telefon,
)
from app.oppdrag.visning import OppdragVisning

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
