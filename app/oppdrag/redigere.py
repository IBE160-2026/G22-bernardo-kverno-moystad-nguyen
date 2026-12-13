"""Redigere og avbryte eget oppdrag (FR-6, FR-7, FR-8, AD-2, AD-3).

Flyttet ut av `service.py` uendret 2026-12-12. Se oversikten i `service.py`. Funksjonene her
committer aldri (AD-17).
"""

from __future__ import annotations

from collections.abc import Iterable

from sqlalchemy import case, literal, or_, select, update
from sqlalchemy.orm import Session

from app.core import klokke, tid
from app.core.db import UtcDateTime, laas_gir_konflikt
from app.core.feil import FinnesIkke, IngenTilgang, Konflikt, RegelBrudd
from app.oppdrag.models import Oppdrag, Oppdragsbilde
from app.oppdrag.felles import KONFLIKT, detaljer_url
from app.oppdrag.status import endre_status
from app.oppdrag.visning import OppdragVisning, hent_for_visning
from app.oppdrag.legge_ut import Bildevalg, INGEN_BILDEVALG, _har_bilde, _lagre_bilde, slett_bilde, valider_oppdrag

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
