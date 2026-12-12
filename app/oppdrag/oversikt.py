"""Oversikten over ledige oppdrag og erfaring (FR-9, FR-10, FR-11, FR-14, FR-21, AR-13).

Flyttet ut av `service.py` uendret 2026-12-12. Se oversikten i `service.py`.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import func, null, select
from sqlalchemy.orm import Session

from app.core import domene
from app.core.postnummer import poststed
from app.identity.service import (
    SLETTET_BRUKER,
    hent_offentlige_brukere,
)
from app.oppdrag.models import Oppdrag, Oppdragsbilde, Tilbakemelding
from app.oppdrag.felles import ikke_utgatt
from app.oppdrag.visning import bildeversjon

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
