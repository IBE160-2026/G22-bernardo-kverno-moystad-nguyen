"""Nabolagshelten. `lag_app()` setter sammen appen (AD-1, AD-5, AD-14).

Her kobles slicene til `core`: `Autentisering` fra identity (AD-4) og
menykroken `(db, bruker_id) -> Menytall` fra oppdrag, som gir tallene ved «Mine
oppdrag» og «Meldinger» i menyen (NFR-11, FR-29, AD-3, AD-19). Mangler en
kobling, starter ikke appen.
Postnummerregisteret lastes her, så en manglende `data/postnumre.tsv` stopper
oppstarten og ikke den første forespørselen som trenger et postnummer (AR-1).
Bare når `APP_ENV=test` kobles `/_test/tilstand` og seed inn (AD-14).
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core import postnummer
from app.core.config import KonfigFeil, Settings, hent_settings
from app.core.db import lag_motor, lag_sesjonsfabrikk
from app.core.domene import Menytall
from app.core.feil import registrer_feilhandlere
from app.core.mellomvare import lag_mellomvare
from app.core.sesjon import Autentisering
from app.ki.service import konfigurer_utgave

logger = logging.getLogger(__name__)

STATIC_MAPPE = Path(__file__).resolve().parent / "core" / "static"

_STANDARD: Any = object()


def _standard_autentisering() -> Autentisering:
    from app.identity.service import IdentityAutentisering

    return IdentityAutentisering()


def _standard_menykrok() -> Callable[..., Menytall]:
    from app.oppdrag.service import menytall

    return menytall


def lag_app(
    *,
    autentisering: Autentisering | None = _STANDARD,
    menykrok: Callable[..., Menytall] | None = _STANDARD,
    settings: Settings | None = None,
) -> FastAPI:
    """Lager appen med mellomvare, feilhandlere, statiske filer og rutene.

    Uten argumenter kobles identity sin `Autentisering` og oppdrag sin menykrok
    (`menytall`, som gir `Menytall`) inn. Gis `None` eller et objekt som ikke er en
    `Autentisering`, eller en menykrok som er `None` eller ikke kan kalles,
    nekter appen å starte (AD-1). Kroken lagres i `app.state.menykrok`.
    """
    settings = settings or hent_settings()

    if autentisering is _STANDARD:
        autentisering = _standard_autentisering()
    if autentisering is None or not isinstance(autentisering, Autentisering):
        melding = "Oppstarten stopper: lag_app() mangler kobling til Autentisering (AD-1, AD-4)."
        logger.critical(melding)
        raise KonfigFeil(melding)

    if menykrok is _STANDARD:
        menykrok = _standard_menykrok()
    if menykrok is None or not callable(menykrok):
        melding = (
            "Oppstarten stopper: lag_app() mangler menykroken (db, bruker_id) -> Menytall "
            "til tallene ved «Mine oppdrag» og «Meldinger» (AD-1, AD-3)."
        )
        logger.critical(melding)
        raise KonfigFeil(melding)

    postnummer._register()

    app = FastAPI(
        title="Nabolagshelten",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
        middleware=lag_mellomvare(settings, autentisering),
    )
    motor = lag_motor(settings.database_url)
    app.state.settings = settings
    app.state.autentisering = autentisering
    app.state.menykrok = menykrok
    app.state.ki_utgave = konfigurer_utgave(settings)
    app.state.motor = motor
    app.state.sesjonsfabrikk = lag_sesjonsfabrikk(motor)

    registrer_feilhandlere(app)
    app.mount("/static", StaticFiles(directory=STATIC_MAPPE), name="static")

    from app.identity.routes import router as identity_router
    from app.oppdrag.routes import router as oppdrag_router
    from app.profil.routes import router as profil_router

    app.include_router(identity_router)
    app.include_router(oppdrag_router)
    app.include_router(profil_router)

    if settings.test:
        # Bare i test: E2E setter tilstanden gjennom `/_test/tilstand` (AD-14).
        # `core` når seed bare gjennom `app.state`, som `Autentisering` (AD-1).
        from app import seed
        from app.core.testtilstand import router as testtilstand_router

        app.state.last_eksempeldata = seed.last_eksempeldata
        app.include_router(testtilstand_router)
    return app
