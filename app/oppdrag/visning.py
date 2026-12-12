"""Det malene får vite om et oppdrag (FR-9, AD-16): `hent_for_visning` og `OppdragVisning`.

Flyttet ut av `service.py` uendret 2026-12-12. Se oversikten i `service.py`.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.feil import FinnesIkke, IngenTilgang
from app.core.postnummer import poststed
from app.oppdrag.models import Oppdrag, Oppdragsbilde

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
