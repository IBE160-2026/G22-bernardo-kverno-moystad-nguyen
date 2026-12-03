"""Egen profil, andres profil og «Rediger profil» (FR-21, FR-22, AD-16, AR-24).

- GET `/profil/rediger` viser navn, e-post og fødselsdato som tekst, og feltene Om meg,
  Postnummer og Telefonnummer med de lagrede verdiene. Det er den eneste siden som viser
  egen e-post, telefon og fødselsdato (`EgneOpplysninger`, AR-24).
- POST `/profil/rediger` lagrer bare de tre feltene for innlogget bruker med
  `identity.service.oppdater_profil`. Andre felt i skjemaet ignoreres, og bruker-id-en
  kommer alltid fra sesjonen (NFR-5). Lagring gir 303 til `/profil` med «Profilen er
  oppdatert.». Ved `RegelBrudd` vises skjemaet igjen med 422, alle feilene og verdiene,
  og ingenting lagres (NFR-10). Ruta eier transaksjonen (AD-17).
"""

from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from starlette.requests import Request
from starlette.responses import Response

from app.core import domene
from app.core.db import hent_db
from app.core.feil import FinnesIkke, RegelBrudd
from app.core.kvittering import sett_kvittering
from app.core.postnummer import poststed
from app.core.render import render
from app.core.sesjon import Innlogget, innlogget_bruker
from app.identity.service import EgneOpplysninger, hent_egne_opplysninger, oppdater_profil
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


# Feltene i «Rediger profil», i rekkefølgen de vises (FR-22). Andre felt ignoreres.
REDIGERINGSFELT = ("om_meg", "postnummer", "telefon")


def _egne_opplysninger(db: Session, innlogget: Innlogget) -> EgneOpplysninger:
    egne = hent_egne_opplysninger(db, innlogget.bruker_id)
    if egne is None:
        raise FinnesIkke
    return egne


def _vis_redigering(
    request: Request,
    egne: EgneOpplysninger,
    *,
    verdier: dict[str, str],
    feil: list[tuple[str, str]] | None = None,
    status_code: int = 200,
) -> HTMLResponse:
    return render(
        request,
        "profil/rediger.html",
        tittel="Rediger profil",
        aktiv_meny="profil",
        underside=True,
        status_code=status_code,
        egne=egne,
        verdier=verdier,
        poststed=poststed(verdier["postnummer"]) or "",
        om_meg_antall=domene.antall_tegn(verdier["om_meg"]),
        om_meg_maks=domene.MELDING_MAKS,
        feil=feil or [],
        feltfeil=dict(feil or []),
    )


@router.get("/profil/rediger", name="profil.rediger", response_class=HTMLResponse)
def rediger(
    request: Request,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> HTMLResponse:
    """FR-22: skjemaet med de lagrede verdiene, telefonen som lagret."""
    egne = _egne_opplysninger(db, innlogget)
    verdier = {"om_meg": egne.om_meg, "postnummer": egne.postnummer, "telefon": egne.telefon}
    return _vis_redigering(request, egne, verdier=verdier)


@router.post("/profil/rediger", name="profil.send_rediger", response_class=HTMLResponse)
def send_rediger(
    request: Request,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> Response:
    """FR-22: lagrer de tre feltene, eller viser skjemaet igjen med 422 og alle feilene."""
    skjema: dict[str, str] = request.state.skjema
    verdier = {felt: skjema.get(felt, "") for felt in REDIGERINGSFELT}
    try:
        with db.begin():
            oppdater_profil(db, innlogget.bruker_id, **verdier)
    except RegelBrudd as brudd:
        return _vis_redigering(
            request, _egne_opplysninger(db, innlogget), verdier=verdier, feil=brudd.feil,
            status_code=422,
        )
    svar = RedirectResponse(request.app.url_path_for("profil.min"), status_code=303)
    sett_kvittering(request, svar, "profil_oppdatert")
    return svar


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
