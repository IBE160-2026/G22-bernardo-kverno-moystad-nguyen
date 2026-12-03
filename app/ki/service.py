"""Felles grensesnitt og svarvalidering (FR-25, AD-12)."""

import asyncio
import json
from dataclasses import dataclass
from datetime import timedelta
from time import monotonic
from typing import Protocol

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.core import domene, klokke
from app.core.config import Settings
from app.ki.mock import FeilMock, Mock
from app.ki.models import KiBruk
from app.ki.openrouter import MODELL, OpenRouter, gyldig_nokkelformat

FRIST_SEKUNDER = 10


class KiUtgave(Protocol):
    def sender_eksternt(self) -> bool: ...

    async def foresla(self, beskrivelse: str) -> str: ...


_UTGAVER = {"mock": Mock(), "feil": FeilMock()}


def konfigurer_utgave(settings: Settings) -> str | KiUtgave:
    nokkel = settings.openrouter_api_key.strip()
    if (
        settings.produksjon
        and settings.openrouter_model.strip() == MODELL
        and gyldig_nokkelformat(nokkel)
    ):
        return OpenRouter(nokkel)
    return "mock"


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


async def hent_forslag(utgave: KiUtgave, beskrivelse: str) -> Forslag | None:
    frist = monotonic() + FRIST_SEKUNDER
    try:
        async with asyncio.timeout(FRIST_SEKUNDER):
            forslag = _valider(await utgave.foresla(beskrivelse))
        return forslag if monotonic() <= frist else None
    except Exception:
        # Tekst, svar og leverandørfeil skal holdes utenfor logger (AD-12).
        return None
