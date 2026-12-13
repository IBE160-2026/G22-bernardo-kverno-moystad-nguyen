"""Feiltekster, statusoverganger og små felles regler for oppdrag (FR-5, FR-8, AD-2, AD-3).

`utgatt` og `ikke_utgatt` er eneste definisjon av «tidspunktet er passert». Flyttet ut av
`service.py` uendret 2026-12-12. Se oversikten i `service.py`.
"""

from __future__ import annotations

import secrets
from datetime import datetime
from typing import Any

from sqlalchemy import ColumnElement, not_

from app.core import domene, klokke
from app.oppdrag.models import Oppdrag

# Feiltekstene står ordrett i EXPERIENCE.md § Feiltekster ved felt (FR-5).
SKRIV_BESKRIVELSE = "Skriv hva du trenger hjelp til."
BESKRIVELSE_FOR_KORT = "Skriv minst 10 tegn."
SKRIV_TITTEL = "Skriv en tittel."
TITTEL_FOR_KORT = "Tittelen må ha minst 3 tegn."
TITTEL_FOR_LANG = "Tittelen kan ha høyst 80 tegn."
VELG_KATEGORI = "Velg en kategori."
VELG_TILBUD = "Velg beløp eller uten betaling."
BELOP_FEIL = "Skriv et beløp fra 1 til 10 000 kr, i hele kroner."
KONFLIKT = "Oppdraget er endret. Last siden på nytt."
# Ved bildet når en ny fil gikk tapt ved utløpt innlogging (AD-7, FR-27, EXPERIENCE.md § Feiltekster ved felt).
VELG_BILDET_PA_NYTT = "Velg bildet på nytt."
# Handlingsmerket på egne utgåtte oppdrag, ordrett fra FR-18 (EXPERIENCE.md § Merker).
TIDSPUNKTET_ER_PASSERT = "Tidspunktet er passert"
# Feilmeldingen når en handling krever at tidspunktet ikke er passert (FR-8, FR-13,
# FR-15, story 3.1). Uten «Last siden på nytt», fordi en ny lasting ikke hjelper.
PASSERT = "Tidspunktet er passert."
# Handlingsmerket hos den interesserte, ordrett fra FR-6 og FR-18 og aldri forkortet
# (EXPERIENCE.md § Ordrette tekster fra PRD).
ENDRET_ETTER_INTERESSE = "Oppdraget er endret etter at du meldte interesse"
# Feilteksten ved stjernene, ordrett fra EXPERIENCE.md § Feiltekster ved felt (FR-20).
VELG_STJERNER = "Velg antall stjerner."

TILBUD = frozenset({"belop", "uten"})

# Lovlige statusoverganger (AD-2, PRD §4.0). Andre gir `ValueError`.
OVERGANGER: frozenset[tuple[str, str]] = frozenset(
    {
        ("apen", "hjelper_valgt"),
        ("apen", "avbrutt"),
        ("hjelper_valgt", "apen"),
        ("hjelper_valgt", "utfort"),
        ("hjelper_valgt", "avbrutt"),
    }
)


def beskrivelse_for_lang(antall: int) -> str:
    return f"Beskrivelsen kan ha høyst {domene.BESKRIVELSE_MAKS} tegn. Nå har den {antall}."


def melding_for_lang(antall: int) -> str:
    """Feiltekst ved meldingen og kommentaren (FR-12, FR-20), fra `domene.fritekst_for_lang`."""
    return domene.fritekst_for_lang(antall)


def detaljer_url(oppdrag_id: int) -> str:
    """Stien til detaljene, lik `app.url_path_for("oppdrag.detaljer", id=...)`."""
    return f"/oppdrag/{oppdrag_id}"


def utgatt(tidspunkt: Any, *, na: datetime | None = None) -> Any:
    """Om tidspunktet er passert: `tidspunkt <= na` (FR-8, AD-3).

    Eneste definisjon av «utgått». Med en `datetime` gir den `bool`, og med
    kolonnen `Oppdrag.tidspunkt` et SQL-uttrykk, så spørringene og merket i
    «Mine oppdrag» (2.4) bruker samme grense. Uten `na` brukes `klokke.na()`.
    """
    return tidspunkt <= (klokke.na() if na is None else na)


def ikke_utgatt(na: datetime | None = None) -> ColumnElement[bool]:
    """SQL-vilkåret for oppdrag der tidspunktet ikke er passert (`NOT utgatt`)."""
    return not_(utgatt(Oppdrag.tidspunkt, na=na))


def ny_skjema_id() -> str:
    """Engangsnøkkelen i skjemaet «Nytt oppdrag» (AD-2). 22 tegn fra `[A-Za-z0-9_-]`."""
    return secrets.token_urlsafe(16)
