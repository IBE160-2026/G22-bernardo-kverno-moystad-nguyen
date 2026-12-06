"""Felles grensesnitt og svarvalidering (FR-25, AD-12).

Feil i KI-kallet og stille fallback til mock i produksjon logges, men bare med
feiltype, HTTP-status og årsak. Nøkkel, beskrivelse og svar logges aldri (AD-12, #49).
"""

import asyncio
import json
import logging
from dataclasses import dataclass
from datetime import timedelta
from time import monotonic
from typing import Protocol

import httpx
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.core import domene, klokke
from app.core.config import Settings
from app.ki.mock import FeilMock, Mock
from app.ki.models import KiBruk
from app.ki.openrouter import MODELL, OpenRouter, gyldig_nokkelformat

logger = logging.getLogger(__name__)

FRIST_SEKUNDER = 10


class KiUtgave(Protocol):
    def sender_eksternt(self) -> bool: ...

    async def foresla(self, beskrivelse: str) -> str: ...


_UTGAVER = {"mock": Mock(), "feil": FeilMock()}


def _grunn_til_mock(settings: Settings, nokkel: str) -> str | None:
    """Hvorfor produksjon ikke kan bruke OpenRouter, eller None hvis den kan."""
    if not nokkel:
        return "OPENROUTER_API_KEY mangler"
    if not gyldig_nokkelformat(nokkel):
        return "OPENROUTER_API_KEY har feil format"
    if settings.openrouter_model.strip() != MODELL:
        return f"OPENROUTER_MODEL er ikke {MODELL}"
    return None


def konfigurer_utgave(settings: Settings) -> str | KiUtgave:
    """Velg KI-utgave ved oppstart og logg valget, uten nøkkelen (FR-23, AD-12, #49)."""
    if not settings.produksjon:
        logger.info("KI-utgave: mock (ikke produksjon)")
        return "mock"
    nokkel = settings.openrouter_api_key.strip()
    grunn = _grunn_til_mock(settings, nokkel)
    if grunn:
        logger.warning(
            "KI-utgave: mock i produksjon fordi %s. «Få forslag» bruker ikke ekte KI.", grunn
        )
        return "mock"
    logger.info("KI-utgave: openrouter (%s)", MODELL)
    return OpenRouter(nokkel)


def velg_utgave(utgave: str | KiUtgave) -> KiUtgave:
    return _UTGAVER[utgave] if isinstance(utgave, str) else utgave


@dataclass(frozen=True)
class Forslag:
    kategori: str
    tittel: str
    beskrivelse: str
    tips: str | None


def _tekst(svar: dict, felt: str, minimum: int, maksimum: int) -> str:
    verdi = svar[felt]
    if not isinstance(verdi, str):
        raise ValueError(felt)
    tekst = domene.normaliser_tekst(verdi)
    tekst.encode("utf-8")
    if not minimum <= len(tekst) <= maksimum:
        raise ValueError(felt)
    return tekst


def _valider(jsontekst: str) -> Forslag:
    svar = json.loads(jsontekst)
    if not isinstance(svar, dict) or svar.keys() - {"kategori", "tittel", "beskrivelse", "tips"}:
        raise ValueError("Ugyldige svarfelt")
    kategori = _tekst(svar, "kategori", 1, 100)
    if kategori not in domene.KATEGORIKODER:
        raise ValueError("Ukjent kategori")
    tittel = _tekst(svar, "tittel", domene.TITTEL_MIN, domene.TITTEL_MAKS)
    if "\n" in tittel:
        raise ValueError("Tittel må være én linje")
    return Forslag(
        kategori=kategori,
        tittel=tittel,
        beskrivelse=_tekst(svar, "beskrivelse", domene.BESKRIVELSE_MIN, domene.BESKRIVELSE_MAKS),
        tips=_tekst(svar, "tips", 0, 200) if svar.get("tips") is not None else None,
    )


def registrer_ki_bruk(db: Session, bruker_id: int) -> bool:
    """Rydd og tell i rutas transaksjon, etter at brukerraden er låst (AD-12)."""
    na = klokke.na()
    db.execute(delete(KiBruk).where(KiBruk.tidspunkt <= na - timedelta(hours=1)))
    antall = db.scalar(
        select(func.count()).select_from(KiBruk).where(KiBruk.bruker_id == bruker_id)
    )
    if antall >= 20:
        return False
    db.add(KiBruk(bruker_id=bruker_id, tidspunkt=na))
    return True


def _feilbeskrivelse(feil: Exception) -> str:
    """Bare feiltype og HTTP-status: feilteksten kan inneholde svar fra leverandøren (AD-12)."""
    if isinstance(feil, httpx.HTTPStatusError):
        return f"HTTP {feil.response.status_code}"
    if isinstance(feil, TimeoutError):
        return f"fristen på {FRIST_SEKUNDER} s gikk ut"
    return type(feil).__name__


async def hent_forslag(utgave: KiUtgave, beskrivelse: str) -> Forslag | None:
    """Gi et validert forslag, eller None slik at brukeren fyller ut selv (FR-25).

    Feil logges som advarsel med utgave og feiltype, så en modell som forsvinner
    hos leverandøren synes i loggen (#49). Tekst, svar og nøkkel logges ikke (AD-12).
    """
    navn = type(utgave).__name__
    frist = monotonic() + FRIST_SEKUNDER
    try:
        async with asyncio.timeout(FRIST_SEKUNDER):
            forslag = _valider(await utgave.foresla(beskrivelse))
    except Exception as feil:
        logger.warning("KI-forslag feilet (%s): %s", navn, _feilbeskrivelse(feil))
        return None
    if monotonic() > frist:
        logger.warning("KI-forslag feilet (%s): svaret kom etter fristen", navn)
        return None
    return forslag
