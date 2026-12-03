"""Tabellene `oppdrag`, `oppdragsbilde`, `interesse`, `tidligere_hjelper`, `tilbakemelding`, `samtale` og
`melding`, eid av oppdrag (AD-1, AD-2, AD-13, AD-18, AD-19, AR-12, NFR-9).

- Kategori og status lagres som koder fra `core/domene.py`. CHECK-constraints
  avviser andre verdier i begge databasene (AD-10).
- `belop` er NULL for «Uten betaling», ellers 1–10 000 (FR-5).
- `versjon` økes av hver statusavhengige skriving (AD-2).
- `skjema_id` er unik og stopper dobbel innsending (AD-2, NFR-5).
- Ingen adresse (NFR-9), og ingen `ON DELETE CASCADE` (AD-2).
- `oppdragsbilde` (story 2.7, FR-27, AD-18): høyst ett bilde per oppdrag,
  med `oppdrag_id` som primærnøkkel og fremmednøkkel. `bilde` og `miniatyr` er
  JPEG-er laget av `oppdrag/bilde.py` og lastes bare når de leses eksplisitt
  (`deferred=True`), så lister og kort aldri henter binærdata. Barnet slettes
  eksplisitt før oppdraget (`slett_bilde`), uten `ON DELETE CASCADE`.
- `interesse` (story 3.1, FR-12, FR-13): én rad per bruker og oppdrag, sikret med
  unik-constrainten `uq_interesse_oppdrag_id_bruker_id` (AD-2, NFR-5). `melding` er
  NULL når brukeren ikke skrev noe, ellers høyst 500 tegn etter trim og NFC (AD-10).
  `opprettet` er når interessen ble meldt, og en ny melding etter trekking gir ny rad
  (FR-13). Indeksen på `bruker_id` gir «Oppdrag jeg hjelper med» (FR-18). Ingen
  `ON DELETE CASCADE`: radene slettes eksplisitt før oppdraget (AD-2).
- `tidligere_hjelper` (story 3.4, FR-12, FR-17, FR-18): én rad hver gang valgt hjelper går,
  skrevet bare av overgangen `hjelper_valgt → apen` (`hjelperen_gar`, AD-2). `arsak` er en av
  `ARSAKER`, sikret med CHECK `ck_tidligere_hjelper_arsak`. Ingen unik-constraint: den nyeste
  raden (`tidspunkt`, så `id`) gjelder (AD-3). Indeksen på `bruker_id` gir «Oppdrag jeg hjelper
  med», og indeksen på `oppdrag_id` gir `er_fjernet`, nyeste rad per oppdrag og fremmednøkkelsjekken. Ingen `ON DELETE CASCADE`: radene slettes eksplisitt før oppdraget (AD-2).
- `tilbakemelding` (story 4.2, FR-20): én rad per giver og oppdrag, sikret med unik-constrainten
  `uq_tilbakemelding_oppdrag_id_giver_id` (AD-2, NFR-5). `mottaker_id` er den andre parten, regnet ut
  på serveren. `vurdering` er 1–5 (CHECK `ck_tilbakemelding_vurdering`), og `kommentar` er NULL når
  brukeren ikke skrev noe, ellers høyst 500 tegn etter trim og NFC (AD-10). Indeksene på
  `mottaker_id` og `giver_id` gir profilen (4.3) og slettingen av konto (4.5). Radene kan ikke
  endres eller slettes av brukerne. Ingen `ON DELETE CASCADE`: radene slettes eksplisitt før
  oppdraget (AD-2).
- `samtale` (story 7.1, FR-28, AD-19): én samtale per oppdrag og hjelper, sikret med unik-constrainten
  `uq_samtale_oppdrag_id_hjelper_id`. Oppdragsgiveren er den andre parten og står på oppdraget.
  `giver_lest_til` og `hjelper_lest_til` er id-en til siste leste melding (NULL: ingenting er lest). De
  er ingen fremmednøkler, så `samtale` og `melding` ikke peker på hverandre, og 7.1 leser og skriver dem
  ikke (story 7.2). Indeksen på `hjelper_id` gir «Meldinger» og slettingen av konto (FR-4).
- `melding` (story 7.1, FR-28, AD-19): `tekst` er 1–1000 tegn etter trim og NFC (AD-10). `skjema_id`
  er unik og stopper dobbel innsending (AD-2, NFR-5). Den er NULL for meldinger fra «Meld interesse» og
  fra migreringen. Indeksen på `samtale_id` gir meldingene i en samtale. Ingen `ON DELETE CASCADE`:
  meldingene slettes eksplisitt før samtalen, og samtalene før oppdraget (AD-2).
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import CheckConstraint, ForeignKey, Integer, LargeBinary, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

# Importeres for å registrere `postnummer` og `bruker` i metadataen, så fremmednøklene finnes.
import app.identity.models  # noqa: F401
from app.core import postnummer as _postnummer  # noqa: F401
from app.core.db import Base, UtcDateTime
from app.core.domene import (
    BELOP_MAKS,
    BELOP_MIN,
    KATEGORIER,
    MELDING_MAKS,
    STATUSER,
    VURDERING_MAKS,
    VURDERING_MIN,
)


def _i_lista(kolonne: str, par: tuple[tuple[str, str], ...]) -> str:
    koder = ", ".join(f"'{kode}'" for kode, _ in par)
    return f"{kolonne} IN ({koder})"


SJEKK_STATUS = _i_lista("status", STATUSER)
SJEKK_KATEGORI = _i_lista("kategori", KATEGORIER)
SJEKK_BELOP = f"belop IS NULL OR (belop >= {BELOP_MIN} AND belop <= {BELOP_MAKS})"

# Hvorfor valgt hjelper gikk (story 3.4, AD-2): fjernet av oppdragsgiveren, trakk seg selv, eller
# slettet konto (FR-4, skrives først i Epic 4).
ARSAKER: tuple[str, ...] = ("fjernet", "trakk_seg", "slettet")
SJEKK_ARSAK = "arsak IN (" + ", ".join(f"'{arsak}'" for arsak in ARSAKER) + ")"
SJEKK_VURDERING = f"vurdering >= {VURDERING_MIN} AND vurdering <= {VURDERING_MAKS}"

# Lengste melding i en samtale (FR-28, AD-19), i tegn etter `domene.normaliser_tekst`.
MELDINGSTEKST_MAKS = 1000


class Oppdrag(Base):
    __tablename__ = "oppdrag"
    __table_args__ = (
        CheckConstraint(SJEKK_STATUS, name="status"),
        CheckConstraint(SJEKK_KATEGORI, name="kategori"),
        CheckConstraint(SJEKK_BELOP, name="belop"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    oppdragsgiver_id: Mapped[int] = mapped_column(ForeignKey("bruker.id"), nullable=False, index=True)
    tittel: Mapped[str] = mapped_column(String(80), nullable=False)
    beskrivelse: Mapped[str] = mapped_column(String(1000), nullable=False)
    kategori: Mapped[str] = mapped_column(String(30), nullable=False)
    postnummer: Mapped[str] = mapped_column(String(4), ForeignKey("postnummer.nummer"), nullable=False)
    tidspunkt: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False, index=True)
    belop: Mapped[int | None] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    valgt_hjelper_id: Mapped[int | None] = mapped_column(ForeignKey("bruker.id"))
    versjon: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    skjema_id: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    opprettet: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False)
    vesentlig_endret: Mapped[datetime | None] = mapped_column(UtcDateTime)


class Oppdragsbilde(Base):
    __tablename__ = "oppdragsbilde"

    oppdrag_id: Mapped[int] = mapped_column(
        ForeignKey("oppdrag.id"), primary_key=True, autoincrement=False
    )
    bilde: Mapped[bytes] = mapped_column(LargeBinary, nullable=False, deferred=True)
    miniatyr: Mapped[bytes] = mapped_column(LargeBinary, nullable=False, deferred=True)
    bildetekst: Mapped[str] = mapped_column(String(120), nullable=False)
    bredde: Mapped[int] = mapped_column(Integer, nullable=False)
    hoyde: Mapped[int] = mapped_column(Integer, nullable=False)
    opprettet: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False)


class Interesse(Base):
    __tablename__ = "interesse"
    __table_args__ = (
        # Navnet settes her, fordi navnekonvensjonen for `uq` bare tar med første kolonne.
        UniqueConstraint("oppdrag_id", "bruker_id", name="uq_interesse_oppdrag_id_bruker_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    oppdrag_id: Mapped[int] = mapped_column(ForeignKey("oppdrag.id"), nullable=False)
    bruker_id: Mapped[int] = mapped_column(ForeignKey("bruker.id"), nullable=False, index=True)
    melding: Mapped[str | None] = mapped_column(String(MELDING_MAKS))
    opprettet: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False)


class TidligereHjelper(Base):
    __tablename__ = "tidligere_hjelper"
    __table_args__ = (CheckConstraint(SJEKK_ARSAK, name="arsak"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    oppdrag_id: Mapped[int] = mapped_column(ForeignKey("oppdrag.id"), nullable=False, index=True)
    bruker_id: Mapped[int] = mapped_column(ForeignKey("bruker.id"), nullable=False, index=True)
    arsak: Mapped[str] = mapped_column(String(20), nullable=False)
    tidspunkt: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False)


class Tilbakemelding(Base):
    __tablename__ = "tilbakemelding"
    __table_args__ = (
        # Navnet settes her, fordi navnekonvensjonen for `uq` bare tar med første kolonne.
        UniqueConstraint("oppdrag_id", "giver_id", name="uq_tilbakemelding_oppdrag_id_giver_id"),
        CheckConstraint(SJEKK_VURDERING, name="vurdering"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    oppdrag_id: Mapped[int] = mapped_column(ForeignKey("oppdrag.id"), nullable=False)
    giver_id: Mapped[int] = mapped_column(ForeignKey("bruker.id"), nullable=False, index=True)
    mottaker_id: Mapped[int] = mapped_column(ForeignKey("bruker.id"), nullable=False, index=True)
    vurdering: Mapped[int] = mapped_column(Integer, nullable=False)
    kommentar: Mapped[str | None] = mapped_column(String(MELDING_MAKS))
    opprettet: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False)


class Samtale(Base):
    __tablename__ = "samtale"
    __table_args__ = (
        # Navnet settes her, fordi navnekonvensjonen for `uq` bare tar med første kolonne.
        UniqueConstraint("oppdrag_id", "hjelper_id", name="uq_samtale_oppdrag_id_hjelper_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    oppdrag_id: Mapped[int] = mapped_column(ForeignKey("oppdrag.id"), nullable=False)
    hjelper_id: Mapped[int] = mapped_column(ForeignKey("bruker.id"), nullable=False, index=True)
    opprettet: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False)
    # Lest-status (story 7.2). 7.1 leser og skriver dem ikke.
    giver_lest_til: Mapped[int | None] = mapped_column(Integer)
    hjelper_lest_til: Mapped[int | None] = mapped_column(Integer)


class Melding(Base):
    __tablename__ = "melding"

    id: Mapped[int] = mapped_column(primary_key=True)
    samtale_id: Mapped[int] = mapped_column(ForeignKey("samtale.id"), nullable=False, index=True)
    avsender_id: Mapped[int] = mapped_column(ForeignKey("bruker.id"), nullable=False)
    tekst: Mapped[str] = mapped_column(String(MELDINGSTEKST_MAKS), nullable=False)
    opprettet: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False)
    skjema_id: Mapped[str | None] = mapped_column(String(64), unique=True)
