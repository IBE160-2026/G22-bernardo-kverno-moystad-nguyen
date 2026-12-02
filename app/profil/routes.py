"""Egen profil og andres profil (FR-21, AD-16, AR-24)."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from starlette.requests import Request
from starlette.responses import Response

from app.core.db import hent_db
from app.core.feil import FinnesIkke
from app.core.render import render
from app.core.sesjon import Innlogget, innlogget_bruker
from app.profil.service import hent_profil

router = APIRouter()

MAKS_ID = 2**31 - 1  # største verdi for en heltallskolonne i Postgres


@router.get("/profil", name="profil.min", response_class=HTMLResponse)
def min_profil(
    request: Request,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> HTMLResponse:
    profil = hent_profil(db, innlogget.bruker_id, egen=True)
    if profil is None:
        raise FinnesIkke
    return render(request, "profil/vis.html", tittel="Min profil", aktiv_meny="profil", profil=profil)


@router.get("/profil/{bruker_id:int}", name="profil.vis", response_class=HTMLResponse)
def vis_profil(
    request: Request,
    bruker_id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> Response:
    """Ukjent eller slettet id gir 404."""
    if not 1 <= bruker_id <= MAKS_ID:
        raise FinnesIkke  # før databasekallet, så store tall ikke gir OverflowError
    if bruker_id == innlogget.bruker_id:
        return RedirectResponse(request.app.url_path_for("profil.min"), status_code=303)
    profil = hent_profil(db, bruker_id)
    if profil is None:
        raise FinnesIkke
    return render(
        request,
        "profil/vis.html",
        tittel=f"{profil.opplysninger.bruker.visningsnavn} – profil",
        aktiv_meny=None,
        profil=profil,
    )
