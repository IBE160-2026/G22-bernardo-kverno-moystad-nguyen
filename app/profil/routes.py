"""Egen profil, andres profil og «Rediger profil» (FR-21, FR-22, AD-16, AR-24).

- GET `/profil/rediger` viser navn, e-post og fødselsdato som tekst, og feltene Om meg,
  Postnummer og Telefonnummer med de lagrede verdiene. Det er den eneste siden som viser
  egen e-post, telefon og fødselsdato (`EgneOpplysninger`, AR-24).
- POST `/profil/rediger` lagrer bare de tre feltene for innlogget bruker med
  `identity.service.oppdater_profil`. Andre felt i skjemaet ignoreres, og bruker-id-en
  kommer alltid fra sesjonen (NFR-5). Lagring gir 303 til `/profil` med «Profilen er
  oppdatert.». Ved `RegelBrudd` vises skjemaet igjen med 422, alle feilene og verdiene,
  og ingenting lagres (NFR-10). Ruta eier transaksjonen (AD-17).
- GET `/profil/slett` viser hva som slettes og hva som blir stående, og passordfeltet (FR-4,
  `key-slett-konto.html`). Siden er bekreftelsen. Aktivt menyvalg er «Profil».
- POST `/profil/slett` sletter kontoen til innlogget bruker med `profil.service.slett_konto`
  etter `identity.service.bekreft_passord`, i én transaksjon. Bruker-id-en kommer alltid fra
  sesjonen (NFR-5). Tomt felt, feil passord og for mange forsøk gir 422 med feilen i
  feiloppsummeringen og ved feltet, og feltet tømmes. Et feil passord lagres som mislykket
  innloggingsforsøk, men ingenting annet endres. Riktig passord gir 303 til `/logg-inn` med
  «Kontoen din er slettet.», og sesjonscookien slettes. En vanlig innsending nummer to møter
  401-mønsteret (AD-7), fordi sesjonen er slettet. To samtidige forespørsler der kontoen alt er
  slettet når den andre kommer fram, får samme svar som en vellykket sletting. En `Konflikt`
  ruller alt tilbake og gir 303 til
  `/profil/slett` med feilmeldingen `konto_ikke_slettet`.
- GET `/profil/{id}` for en slettet bruker gir 410 med «Slettet bruker» og lenke til
  oversikten (FR-4). Ukjent id gir 404.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from starlette.requests import Request
from starlette.responses import Response

from app.core import domene
from app.core.db import hent_db, laas_gir_konflikt
from app.core.feil import FinnesIkke, Konflikt, RegelBrudd
from app.core.kvittering import FEILMELDINGER, sett_kvittering
from app.core.postnummer import poststed
from app.core.render import render
from app.core.sesjon import Innlogget, innlogget_bruker, slett_sesjonscookie
from app.identity.service import (
    EgneOpplysninger,
    bekreft_passord,
    hent_egne_opplysninger,
    hent_offentlig_bruker,
    oppdater_profil,
)
from app.profil.service import hent_profil, slett_konto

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


# ---------- slette konto (FR-4) ----------

KONTO_IKKE_SLETTET = FEILMELDINGER["konto_ikke_slettet"]


def _vis_sletting(
    request: Request, *, feil: list[tuple[str, str]] | None = None, status_code: int = 200
) -> HTMLResponse:
    return render(
        request,
        "profil/slett.html",
        tittel="Slett konto",
        aktiv_meny="profil",
        underside=True,
        status_code=status_code,
        feil=feil or [],
        feltfeil=dict(feil or []),
    )


def _konto_slettet(request: Request) -> Response:
    """303 til innloggingssiden med «Kontoen din er slettet.», og sesjonscookien slettes."""
    svar = RedirectResponse(request.app.url_path_for("identity.logg_inn"), status_code=303)
    slett_sesjonscookie(svar, secure=request.app.state.settings.produksjon)
    sett_kvittering(request, svar, "konto_slettet")
    return svar


@router.get("/profil/slett", name="profil.slett", response_class=HTMLResponse)
def slett(request: Request, innlogget: Innlogget = Depends(innlogget_bruker)) -> HTMLResponse:
    """FR-4: forklaringen, passordfeltet og «Slett kontoen min»."""
    return _vis_sletting(request)


@router.post("/profil/slett", name="profil.send_slett", response_class=HTMLResponse)
def send_slett(
    request: Request,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> Response:
    """FR-4: sletter kontoen når passordet stemmer, ellers 422 og ingenting slettet."""
    passord = request.state.skjema.get("passord", "")
    url = str(request.app.url_path_for("profil.slett"))
    try:
        with laas_gir_konflikt(KONTO_IKKE_SLETTET, url), db.begin():
            feil = bekreft_passord(db, innlogget.bruker_id, passord)
            if feil is None:
                slett_konto(db, innlogget.bruker_id)
    except FinnesIkke:
        # Kontoen er alt slettet, for eksempel ved dobbeltklikk: samme svar som ved sletting.
        return _konto_slettet(request)
    except Konflikt:
        raise Konflikt(KONTO_IKKE_SLETTET, url) from None
    if feil is not None:
        return _vis_sletting(request, feil=[("passord", feil)], status_code=422)
    return _konto_slettet(request)


@router.get("/profil/{bruker_id:int}", name="profil.vis", response_class=HTMLResponse)
def vis_profil(
    request: Request,
    bruker_id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> Response:
    """Ukjent id gir 404, og en slettet bruker gir 410 med «Slettet bruker» (FR-4)."""
    if not 1 <= bruker_id <= MAKS_ID:
        raise FinnesIkke  # før databasekallet, så store tall ikke gir OverflowError
    if bruker_id == innlogget.bruker_id:
        return RedirectResponse(request.app.url_path_for("profil.min"), status_code=303)
    profil = hent_profil(db, bruker_id)
    if profil is None:
        bruker = hent_offentlig_bruker(db, bruker_id)
        if bruker is None or not bruker.slettet:
            raise FinnesIkke
        return render(
            request, "profil/slettet.html", tittel="Slettet bruker", aktiv_meny=None, status_code=410
        )
    return render(
        request,
        "profil/vis.html",
        tittel=f"{profil.opplysninger.bruker.visningsnavn} – profil",
        aktiv_meny=None,
        profil=profil,
    )
