"""Kvittering med verdier i den signerte cookien (story 3.3, FR-15, NFR-12, AR-27).

`sett_kvittering(request, svar, nokkel, **verdier)` legger `[nøkkel, {verdier}]` i cookien når
teksten er en mal, og bare nøkkelen ellers. `les_kvittering` godtar begge, så en cookie med bare
nøkkelen virker som før. Malen fylles inn én gang, og ukjente nøkler, verdier som ikke er tekst
og en mal som mangler verdier gir `None`.
"""

from __future__ import annotations

import pytest
from itsdangerous import URLSafeTimedSerializer
from starlette.requests import Request
from starlette.responses import Response

from app.core.kvittering import KVITTERING_COOKIE, TEKSTER, les_kvittering, sett_kvittering


def _request(app, cookie: str | None = None) -> Request:
    headers = [] if cookie is None else [(b"cookie", f"{KVITTERING_COOKIE}={cookie}".encode())]
    return Request({"type": "http", "app": app, "headers": headers, "method": "GET", "path": "/"})


def _signert(app, nyttelast) -> str:
    return URLSafeTimedSerializer(app.state.settings.secret_key, salt=KVITTERING_COOKIE).dumps(nyttelast)


def _cookie_fra(svar: Response) -> str:
    verdi = svar.headers["set-cookie"].split(";", 1)[0]
    navn, _, signert = verdi.partition("=")
    assert navn == KVITTERING_COOKIE
    return signert.strip('"')


def test_malen_for_valgt_hjelper_er_ordrett() -> None:
    """EXPERIENCE.md § Tekster som mangler i kildene: «Du har valgt {navn}. Avtal detaljene direkte.»."""
    assert TEKSTER["hjelper_valgt"] == "Du har valgt {navn}. Avtal detaljene direkte."


def test_kvittering_med_verdier_rundtur(app) -> None:
    """FR-15: navnet ligger i cookien og fylles inn ved lesing."""
    svar = Response()
    sett_kvittering(_request(app), svar, "hjelper_valgt", navn="Jonas Dahl")
    assert les_kvittering(_request(app, _cookie_fra(svar))) == "Du har valgt Jonas Dahl. Avtal detaljene direkte."


def test_navn_med_klammer_og_html_fylles_inn_en_gang(app) -> None:
    """NFR-12: et navn med `{` og `<b>` settes inn som det er. Teksten escapes av Jinja i malen."""
    svar = Response()
    sett_kvittering(_request(app), svar, "hjelper_valgt", navn="<b>{navn}</b> {0}")
    assert les_kvittering(_request(app, _cookie_fra(svar))) == (
        "Du har valgt <b>{navn}</b> {0}. Avtal detaljene direkte."
    )


def test_gammel_kvittering_med_bare_nokkel_virker_som_for(app) -> None:
    """Story 3.3, matriseraden «Gammel kvittering»: `oppdrag_avbrutt` uten verdier, og den nye koden
    skriver fortsatt bare nøkkelen når det ikke er verdier."""
    assert les_kvittering(_request(app, _signert(app, "oppdrag_avbrutt"))) == "Oppdraget er avbrutt."
    svar = Response()
    sett_kvittering(_request(app), svar, "oppdrag_avbrutt")
    signert = _cookie_fra(svar)
    nyttelast = URLSafeTimedSerializer(app.state.settings.secret_key, salt=KVITTERING_COOKIE).loads(signert)
    assert nyttelast == "oppdrag_avbrutt"


@pytest.mark.parametrize(
    "nyttelast",
    [
        "hjelper_valgt",  # malen uten verdier
        ["hjelper_valgt", {}],
        ["hjelper_valgt", {"annet": "x"}],
        ["hjelper_valgt", {"navn": 5}],
        ["ukjent", {"navn": "Jonas"}],
        ["hjelper_valgt"],
        ["hjelper_valgt", "Jonas"],
        {"nokkel": "hjelper_valgt"},
        5,
    ],
)
def test_ugyldig_nyttelast_gir_none(app, nyttelast) -> None:
    """AR-27: cookien kan aldri få appen til å vise annen tekst, eller en mal med `{navn}` ufylt."""
    assert les_kvittering(_request(app, _signert(app, nyttelast))) is None


def test_sett_kvittering_avviser_ukjent_nokkel_og_manglende_verdier(app) -> None:
    with pytest.raises(ValueError):
        sett_kvittering(_request(app), Response(), "ukjent")
    with pytest.raises(ValueError):
        sett_kvittering(_request(app), Response(), "hjelper_valgt")
