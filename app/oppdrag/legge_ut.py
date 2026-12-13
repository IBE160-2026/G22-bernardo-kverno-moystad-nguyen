"""Legge ut oppdrag: bildevalg, feltregler og innsetting (FR-5, FR-6, FR-27, AD-2, AD-18).

Selve bildebehandlingen (Pillow) ligger i `bilde.py` (AD-18). Flyttet ut av `service.py` uendret
2026-12-12. Se oversikten i `service.py`. Funksjonene her committer aldri (AD-17).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import delete, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core import domene, klokke, tid
from app.core.feil import Duplikat, FinnesIkke, RegelBrudd
from app.core.postnummer import finnes as postnummer_finnes
from app.core.postnummer import normaliser_postnummer
from app.identity.service import (
    POSTNUMMER_UKJENT,
    SKRIV_POSTNUMMER,
)
from app.oppdrag import bilde as bildebehandling
from app.oppdrag.bilde import (
    BILDETEKST_FOR_KORT,
    BILDETEKST_FOR_LANG,
    SKRIV_BILDETEKST,
    Bilde,
)
from app.oppdrag.models import Oppdrag, Oppdragsbilde
from app.oppdrag.felles import BELOP_FEIL, BESKRIVELSE_FOR_KORT, SKRIV_BESKRIVELSE, SKRIV_TITTEL, TILBUD, TITTEL_FOR_KORT, TITTEL_FOR_LANG, VELG_BILDET_PA_NYTT, VELG_KATEGORI, VELG_TILBUD, beskrivelse_for_lang, detaljer_url
from app.oppdrag.visning import hent_for_visning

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
