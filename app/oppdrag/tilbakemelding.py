"""Gi og vise tilbakemelding (FR-18, FR-20, AD-2, AD-3, AD-16).

Flyttet ut av `service.py` uendret 2026-12-12. Se oversikten i `service.py`. Funksjonene her
committer aldri (AD-17).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import Exists, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core import domene, klokke
from app.core.db import laas_gir_konflikt
from app.core.feil import FinnesIkke, Konflikt, RegelBrudd
from app.identity.service import (
    SLETTET_BRUKER,
    hent_aktivt_visningsnavn_med_laas,
    hent_offentlige_brukere,
)
from app.oppdrag.models import Oppdrag, Tilbakemelding
from app.oppdrag.felles import KONFLIKT, VELG_STJERNER, detaljer_url, melding_for_lang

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
