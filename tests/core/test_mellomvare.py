"""Mellomvaren: rekkefølge, sikkerhetsheadere, CSRF/Origin og avspilling av kroppen.

Krav: AD-5, NFR-12, AR-15, AR-29. Sesjonsoppslaget: AD-4.
"""

from __future__ import annotations

import asyncio
import re
from datetime import datetime, timedelta, timezone

import pytest
from fastapi import Depends, FastAPI, Form
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app import lag_app
from app.core import klokke
from app.core.config import Settings
from app.core.csrf import (
    BILDET_ER_FOR_STORT,
    CSRF_SEKUNDER,
    MAKS_KROPP,
    MAKS_MULTIPART,
    CsrfMellomvare,
)
from app.core.db import hent_db
from app.core.feil import FeilMellomvare
from app.core.headere import SIKKERHETSHEADERE, HeaderMellomvare
from app.core.mellomvare import SesjonMellomvare
from app.core.sesjon import SESJON_SEKUNDER, Innlogget, Innloggingsresultat, Innloggingsutfall, offentlig
from app.identity.models import Bruker, Sesjon
from app.identity.service import IdentityAutentisering, hash_sesjonsnokkel

SIKKERHETSHEADERE_TEKST = {n.decode(): v.decode() for n, v in SIKKERHETSHEADERE}
CSRF_FELT_MONSTER = re.compile(r'name="csrf_token" value="([^"]+)"')


def hent_csrf(klient: TestClient) -> str:
    """Henter innloggingssiden, så klienten får CSRF-cookien, og gir nøkkelen fra skjemaet."""
    svar = klient.get("/logg-inn")
    treff = CSRF_FELT_MONSTER.search(svar.text)
    assert treff, "Innloggingssiden mangler csrf_token"
    return treff.group(1)


def antall_brukere(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(Bruker))


@pytest.fixture
def testruter(app: FastAPI) -> FastAPI:
    """Ekko- og skriveruter, registrert bare i testene (aldri i lag_app())."""

    @app.post("/_test/ekko")
    @offentlig
    async def ekko(request: Request) -> JSONResponse:
        skjema = await request.form()
        felt = {k: v for k, v in skjema.multi_items() if isinstance(v, str)}
        filer = [k for k, v in skjema.multi_items() if not isinstance(v, str)]
        return JSONResponse({"rute": felt, "filer": filer, "state": request.state.skjema})

    @app.post("/_test/form")
    @offentlig
    def form_parameter(navn: str = Form()) -> JSONResponse:
        return JSONResponse({"navn": navn})

    @app.post("/_test/skriv")
    @offentlig
    def skriv(db: Session = Depends(hent_db)) -> JSONResponse:
        with db.begin():
            db.add(Bruker(navn="Skrevet av testrute", opprettet=klokke.na()))
        return JSONResponse({"ok": True})

    @app.post("/_test/filer")
    @offentlig
    def filer(request: Request) -> JSONResponse:
        """Det mellomvaren la i `request.state`, uten at ruta leser kroppen selv (AD-18)."""
        return JSONResponse({
            "skjema": request.state.skjema,
            "filer": {navn: data.decode("latin-1") for navn, data in request.state.filer.items()},
        })

    @app.get("/_test/egen-buffer")
    @offentlig
    def egen_buffer() -> Response:
        return Response(b"x", media_type="image/jpeg", headers={"Cache-Control": "private, max-age=60"})

    @app.get("/_test/html-buffer")
    @offentlig
    def html_buffer() -> Response:
        return Response("<p>x</p>", media_type="text/html", headers={"Cache-Control": "public, max-age=60"})

    @app.get("/_test/innlogget")
    @offentlig
    def innlogget(request: Request) -> JSONResponse:
        bruker = request.state.innlogget
        return JSONResponse({"bruker_id": bruker.bruker_id if bruker else None})

    return app


# ---------- rekkefølge ----------


def test_rekkefolgen_er_feil_headere_csrf_sesjon(app: FastAPI) -> None:
    """AD-5: feilhåndtering → headere → CSRF/Origin → sesjon → ruter."""
    klasser = [m.cls for m in app.user_middleware]
    assert klasser == [FeilMellomvare, HeaderMellomvare, CsrfMellomvare, SesjonMellomvare]


class TellendeAutentisering:
    def __init__(self) -> None:
        self.kall = 0

    def finn_innlogget(self, request: Request) -> Innlogget | None:
        self.kall += 1
        return None

    def logg_inn(self, db, epost, passord, *, gammel_nokkel=None) -> Innloggingsresultat:
        return Innloggingsresultat(Innloggingsutfall.FEIL)

    def logg_ut(self, db, nokkel) -> None:
        return None

    def sjekk_innloggingsskjema(self, epost, passord) -> list[tuple[str, str]]:
        return []


def test_statiske_filer_slar_ikke_opp_sesjonen(sesjonsfabrikk) -> None:
    """AD-4: /static trenger ikke databaseoppslag."""
    teller = TellendeAutentisering()
    app = lag_app(autentisering=teller)
    app.state.sesjonsfabrikk = sesjonsfabrikk
    with TestClient(app) as klient:
        assert klient.get("/static/css/app.css").status_code == 200
    assert teller.kall == 0


def test_csrf_avviser_for_sesjonsoppslaget(sesjonsfabrikk) -> None:
    """AD-5: CSRF-sjekken skjer før innloggingen, så en avvist POST når aldri sesjonen."""
    teller = TellendeAutentisering()
    app = lag_app(autentisering=teller)
    app.state.sesjonsfabrikk = sesjonsfabrikk
    with TestClient(app) as klient:
        klient.get("/logg-inn")
        assert teller.kall == 1
        svar = klient.post("/logg-inn", data={"csrf_token": "feil"})
    assert svar.status_code == 403
    assert teller.kall == 1


def test_feilside_fra_csrf_far_headere_fordi_headere_ligger_utenfor(klient: TestClient) -> None:
    svar = klient.post("/logg-inn", data={"epost": "a@b.no"})
    assert svar.status_code == 403
    for navn, verdi in SIKKERHETSHEADERE_TEKST.items():
        assert svar.headers[navn] == verdi


# ---------- headere ----------


@pytest.mark.parametrize("sti", ["/logg-inn", "/finnes-ikke", "/static/css/app.css"])
def test_sikkerhetsheadere_pa_get(klient: TestClient, sti: str) -> None:
    svar = klient.get(sti)
    for navn, verdi in SIKKERHETSHEADERE_TEKST.items():
        assert svar.headers.get(navn) == verdi, f"{navn} mangler på {sti}"


def test_sikkerhetsheadere_pa_405(klient: TestClient, lag_bruker, logg_inn_som) -> None:
    nokkel = hent_csrf(klient)
    logg_inn_som(klient, lag_bruker())
    svar = klient.post("/", data={"csrf_token": nokkel})
    assert svar.status_code == 405
    for navn, verdi in SIKKERHETSHEADERE_TEKST.items():
        assert svar.headers[navn] == verdi


def test_sikkerhetsheadere_finnes_bare_en_gang(klient: TestClient) -> None:
    svar = klient.get("/logg-inn")
    for navn in SIKKERHETSHEADERE_TEKST:
        assert len(svar.headers.get_list(navn)) == 1


# ---------- CSRF ----------


def test_csrf_cookie_er_httponly_og_samesite_lax(klient: TestClient) -> None:
    svar = klient.get("/logg-inn")
    cookie = svar.headers["set-cookie"]
    assert cookie.startswith("csrf=")
    assert "HttpOnly" in cookie
    assert "SameSite=Lax" in cookie
    assert "Secure" not in cookie  # bare i produksjon (AD-14)


def test_csrf_cookie_varer_lenger_enn_sesjonen(klient: TestClient) -> None:
    """#38: cookien overlever at nettleseren lukkes, og varer lenger enn sesjonen (FR-2)."""
    cookie = klient.get("/logg-inn").headers["set-cookie"]
    assert f"Max-Age={CSRF_SEKUNDER}" in cookie
    assert CSRF_SEKUNDER > SESJON_SEKUNDER


def test_csrf_cookie_byttes_ikke_nar_den_finnes(klient: TestClient) -> None:
    forste = hent_csrf(klient)
    andre = klient.get("/logg-inn")
    assert "set-cookie" not in andre.headers
    assert CSRF_FELT_MONSTER.search(andre.text).group(1) == forste


def test_gyldig_post_urlencoded_gir_ruta_feltene(klient: TestClient, testruter) -> None:
    """Kroppen spilles av: ruta får feltene selv om mellomvaren har lest den."""
    nokkel = hent_csrf(klient)
    svar = klient.post("/_test/ekko", data={"csrf_token": nokkel, "navn": "Kari Ås"})
    assert svar.status_code == 200
    assert svar.json()["rute"] == {"csrf_token": nokkel, "navn": "Kari Ås"}
    assert svar.json()["state"]["navn"] == "Kari Ås"


def test_gyldig_post_multipart_gir_ruta_feltene(klient: TestClient, testruter) -> None:
    nokkel = hent_csrf(klient)
    svar = klient.post(
        "/_test/ekko",
        data={"csrf_token": nokkel, "beskrivelse": "Måke snø"},
        files={"vedlegg": ("notat.txt", b"innhold", "text/plain")},
    )
    assert svar.status_code == 200
    assert svar.json()["rute"]["beskrivelse"] == "Måke snø"
    assert svar.json()["filer"] == ["vedlegg"]
    assert svar.json()["state"] == {"csrf_token": nokkel, "beskrivelse": "Måke snø"}


def test_fastapi_form_parameter_virker_etter_avspilling(klient: TestClient, testruter) -> None:
    nokkel = hent_csrf(klient)
    svar = klient.post("/_test/form", data={"csrf_token": nokkel, "navn": "Amir"})
    assert svar.status_code == 200
    assert svar.json() == {"navn": "Amir"}


def test_gyldig_post_med_samme_origin(klient: TestClient, testruter) -> None:
    nokkel = hent_csrf(klient)
    svar = klient.post(
        "/_test/ekko",
        data={"csrf_token": nokkel},
        headers={"Origin": "http://testserver", "Sec-Fetch-Site": "same-origin"},
    )
    assert svar.status_code == 200


@pytest.mark.parametrize(
    "data",
    [
        {},  # manglende nøkkel
        {"csrf_token": ""},
        {"csrf_token": "feil-nokkel"},
    ],
    ids=["mangler", "tom", "feil"],
)
def test_post_med_feil_eller_manglende_nokkel_avvises(
    klient: TestClient, testruter, db: Session, data: dict
) -> None:
    hent_csrf(klient)
    for_ = antall_brukere(db)
    svar = klient.post("/_test/skriv", data={**data, "navn": "x"})
    assert svar.status_code == 403
    assert "Noe gikk galt. Prøv igjen om litt." in svar.text
    assert 'href="' in svar.text  # lenke tilbake
    assert antall_brukere(db) == for_


def test_post_uten_csrf_cookie_avvises(klient: TestClient, testruter, db: Session) -> None:
    nokkel = hent_csrf(klient)
    klient.cookies.clear()
    svar = klient.post("/_test/skriv", data={"csrf_token": nokkel})
    assert svar.status_code == 403
    skrevet = select(func.count()).select_from(Bruker).where(Bruker.navn == "Skrevet av testrute")
    assert db.scalar(skrevet) == 0


def test_post_med_forfalsket_cookie_avvises(klient: TestClient, testruter) -> None:
    nokkel = hent_csrf(klient)
    klient.cookies.set("csrf", "forfalsket.signatur")
    svar = klient.post("/_test/ekko", data={"csrf_token": nokkel})
    assert svar.status_code == 403


def test_post_som_ikke_er_skjema_avvises(klient: TestClient, testruter) -> None:
    hent_csrf(klient)
    svar = klient.post("/_test/ekko", json={"csrf_token": "x"})
    assert svar.status_code == 403


@pytest.mark.parametrize(
    "headere",
    [
        {"Origin": "https://angriper.example"},
        {"Origin": "null"},
        {"Sec-Fetch-Site": "cross-site"},
        {"Sec-Fetch-Site": "same-site"},
    ],
    ids=["fremmed-origin", "null-origin", "cross-site", "same-site"],
)
def test_post_fra_annet_nettsted_avvises_selv_med_riktig_nokkel(
    klient: TestClient, testruter, db: Session, headere: dict
) -> None:
    nokkel = hent_csrf(klient)
    for_ = antall_brukere(db)
    svar = klient.post("/_test/skriv", data={"csrf_token": nokkel}, headers=headere)
    assert svar.status_code == 403
    assert "Noe gikk galt. Prøv igjen om litt." in svar.text
    assert antall_brukere(db) == for_


def test_gyldig_post_til_skriverute_lagrer(klient: TestClient, testruter, db: Session) -> None:
    """Kontroll for testene over: skriveruta lagrer når nøkkelen stemmer."""
    nokkel = hent_csrf(klient)
    for_ = antall_brukere(db)
    svar = klient.post("/_test/skriv", data={"csrf_token": nokkel})
    assert svar.status_code == 200
    assert antall_brukere(db) == for_ + 1


def test_csrf_cookie_er_secure_i_produksjon(sesjonsfabrikk) -> None:
    """AD-14: `Secure` på CSRF-cookien bare i produksjon.

    Produksjon godtar ikke SQLite, så URL-en er Postgres. Motoren kobler aldri til,
    fordi sesjonsfabrikken byttes til test-databasen.
    """
    settings = Settings(
        _env_file=None,
        app_env="production",
        secret_key="x" * 32,
        database_url="postgresql+psycopg://u@localhost/d",
    )
    app = lag_app(settings=settings)
    app.state.sesjonsfabrikk = sesjonsfabrikk
    with TestClient(app) as klient:
        svar = klient.get("/logg-inn")
    assert "Secure" in svar.headers["set-cookie"]


def test_for_stor_kropp_uten_content_length_avvises(klient: TestClient, testruter) -> None:
    """Grensen på 1 MB holder også når kroppen kommer i biter uten Content-Length."""
    nokkel = hent_csrf(klient)

    def biter():
        yield f"csrf_token={nokkel}&tekst=".encode()
        bit = b"x" * 65536
        for _ in range(MAKS_KROPP // len(bit) + 1):
            yield bit

    svar = klient.post(
        "/_test/ekko",
        content=biter(),
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert svar.status_code == 413


def test_frakobling_midt_i_kroppen_kaller_ikke_ruta() -> None:
    """En avbrutt kropp er ikke et helt skjema: ingen rute kalles, og ingen svar sendes."""
    kalt = []

    async def rute(scope, receive, send) -> None:
        kalt.append(scope)

    meldinger = iter(
        [
            {"type": "http.request", "body": b"csrf_token=abc&navn=Ka", "more_body": True},
            {"type": "http.disconnect"},
        ]
    )
    sendt = []

    async def receive():
        return next(meldinger)

    async def send(melding) -> None:
        sendt.append(melding)

    mellomvare = CsrfMellomvare(rute, secret_key="test", secure_cookie=False)
    scope = {
        "type": "http",
        "method": "POST",
        "path": "/",
        "headers": [(b"content-type", b"application/x-www-form-urlencoded")],
    }
    asyncio.run(mellomvare(scope, receive, send))
    assert kalt == []
    assert sendt == []


def test_for_stor_kropp_avvises(klient: TestClient, testruter) -> None:
    nokkel = hent_csrf(klient)
    svar = klient.post(
        "/_test/ekko", data={"csrf_token": nokkel, "tekst": "x" * (MAKS_KROPP + 1)}
    )
    assert svar.status_code == 413
    assert "Noe gikk galt. Prøv igjen om litt." in svar.text
    for navn, verdi in SIKKERHETSHEADERE_TEKST.items():
        assert svar.headers[navn] == verdi


# ---------- sesjon ----------


def _lag_sesjon(
    db: Session,
    *,
    utloper: datetime,
    slettet: bool = False,
    nokkel: str = hash_sesjonsnokkel("testnokkel"),
) -> int:
    na = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)
    with db.begin():
        bruker = Bruker(
            navn="Kari",
            postnummer="0571",
            opprettet=na,
            slettet_tidspunkt=na if slettet else None,
        )
        db.add(bruker)
        db.flush()
        db.add(Sesjon(nokkel=nokkel, bruker_id=bruker.id, opprettet=na, utloper=utloper))
    return bruker.id


def test_sesjonsmellomvaren_setter_innlogget(klient, testruter, db, sett_na) -> None:
    """AD-4: mellomvaren slår opp cookien `sesjon` gjennom Autentisering."""
    sett_na(datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc))
    bruker_id = _lag_sesjon(db, utloper=datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc))
    klient.cookies.set("sesjon", "testnokkel")
    assert klient.get("/_test/innlogget").json() == {"bruker_id": bruker_id}


def test_utlopt_sesjon_gir_ingen_innlogget(klient, testruter, db, sett_na) -> None:
    utloper = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
    _lag_sesjon(db, utloper=utloper)
    sett_na(utloper + timedelta(seconds=1))
    klient.cookies.set("sesjon", "testnokkel")
    assert klient.get("/_test/innlogget").json() == {"bruker_id": None}


def test_slettet_bruker_gir_ingen_innlogget(klient, testruter, db, sett_na) -> None:
    sett_na(datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc))
    _lag_sesjon(db, utloper=datetime(2026, 12, 1, tzinfo=timezone.utc), slettet=True)
    klient.cookies.set("sesjon", "testnokkel")
    assert klient.get("/_test/innlogget").json() == {"bruker_id": None}


def test_sesjonen_slas_opp_med_hash_av_nokkelen(klient, testruter, db, sett_na) -> None:
    """Tabellen har bare hashen; en rad med selve nøkkelen gir ingen innlogging."""
    sett_na(datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc))
    _lag_sesjon(db, utloper=datetime(2026, 12, 1, tzinfo=timezone.utc), nokkel="testnokkel")
    klient.cookies.set("sesjon", "testnokkel")
    assert klient.get("/_test/innlogget").json() == {"bruker_id": None}


def test_ukjent_eller_manglende_sesjon_gir_ingen_innlogget(klient, testruter) -> None:
    assert klient.get("/_test/innlogget").json() == {"bruker_id": None}
    klient.cookies.set("sesjon", "finnes-ikke")
    assert klient.get("/_test/innlogget").json() == {"bruker_id": None}


def test_identity_implementerer_autentisering() -> None:
    from app.core.sesjon import Autentisering

    assert isinstance(IdentityAutentisering(), Autentisering)


# ---------- keepalive (AR-7): GET / med en falsk sesjonscookie ----------


def test_keepalive_gir_303_etter_sesjonsoppslag(klient: TestClient) -> None:
    """keepalive.yml forventer 303 når databasen svarer og sesjonen ikke finnes."""
    klient.cookies.set("sesjon", "keepalive")
    svar = klient.get("/", follow_redirects=False)
    assert svar.status_code == 303
    assert svar.headers["location"] == "/logg-inn?neste=/"


def test_keepalive_gir_ikke_303_naar_databasen_feiler(app: FastAPI) -> None:
    """Er Supabase på pause, skal keepalive feile (500), ikke få 303 som om alt var i orden.
    Et «mykt» except rundt sesjonsoppslaget ville skjule det."""

    def feilende_sesjonsfabrikk():
        raise OperationalError("SELECT 1", {}, Exception("databasen svarer ikke"))

    app.state.sesjonsfabrikk = feilende_sesjonsfabrikk
    with TestClient(app, raise_server_exceptions=False) as klient:
        klient.cookies.set("sesjon", "keepalive")
        svar = klient.get("/", follow_redirects=False)
    assert svar.status_code == 500


# ---------- filfelt og grensene (story 2.7, AD-5, AD-18) ----------


def test_filer_legges_i_state_som_bytes_og_ikke_i_skjema(klient: TestClient, testruter) -> None:
    """AD-18: ikke-tomme filer i `request.state.filer`, tekstfeltene i `request.state.skjema` som før."""
    nokkel = hent_csrf(klient)
    svar = klient.post(
        "/_test/filer",
        data={"csrf_token": nokkel, "bildetekst": "Snø"},
        files=[
            ("bilde", ("bilde.jpg", b"forste", "image/jpeg")),
            ("bilde", ("annet.jpg", b"andre", "image/jpeg")),
            ("vedlegg", ("notat.txt", b"tekst", "text/plain")),
        ],
    )
    assert svar.status_code == 200
    assert svar.json() == {
        "skjema": {"csrf_token": nokkel, "bildetekst": "Snø"},
        "filer": {"bilde": "forste", "vedlegg": "tekst"},  # første ikke-tomme fil per navn
    }


def test_tomt_filfelt_gir_ingen_fil(klient: TestClient, testruter) -> None:
    """Et filfelt uten valgt fil (tomt filnavn, 0 byte) gir ingen fil, og en senere ikke-tom fil teller."""
    nokkel = hent_csrf(klient)
    svar = klient.post(
        "/_test/filer",
        data={"csrf_token": nokkel},
        files=[("bilde", ("", b"", "application/octet-stream")), ("annet", ("", b"", "application/octet-stream")),
               ("annet", ("b.png", b"png", "image/png"))],
    )
    assert svar.status_code == 200
    assert svar.json()["filer"] == {"annet": "png"}


def test_urlencoded_gir_tom_filliste(klient: TestClient, testruter) -> None:
    nokkel = hent_csrf(klient)
    svar = klient.post("/_test/filer", data={"csrf_token": nokkel, "navn": "Kari"})
    assert svar.status_code == 200
    assert svar.json() == {"skjema": {"csrf_token": nokkel, "navn": "Kari"}, "filer": {}}


def test_multipart_godtar_fil_og_tekstfelt_over_1_mb(klient: TestClient, testruter) -> None:
    """AD-18: grensen for multipart er over 1 MB, og et stort tekstfelt (`bilde_beholdt`) avvises ikke."""
    nokkel = hent_csrf(klient)
    stor_tekst = "A" * (2 * 1024 * 1024)
    svar = klient.post(
        "/_test/filer",
        data={"csrf_token": nokkel, "bilde_beholdt": stor_tekst},
        files={"bilde": ("bilde.jpg", b"x" * (2 * 1024 * 1024), "image/jpeg")},
    )
    assert svar.status_code == 200
    assert len(svar.json()["skjema"]["bilde_beholdt"]) == len(stor_tekst)
    assert len(svar.json()["filer"]["bilde"]) == 2 * 1024 * 1024


def test_multipart_over_grensen_gir_413_med_bildeteksten(klient: TestClient, testruter) -> None:
    """413 for et skjema med bilde sier «Bildet er for stort. Velg et bilde på høyst 4 MB.»."""
    nokkel = hent_csrf(klient)
    svar = klient.post(
        "/_test/filer",
        data={"csrf_token": nokkel},
        files={"bilde": ("bilde.jpg", b"x" * MAKS_MULTIPART, "image/jpeg")},
    )
    assert svar.status_code == 413
    assert f"<h1>{BILDET_ER_FOR_STORT}</h1>" in svar.text
    assert "Noe gikk galt" not in svar.text


def test_multipart_over_grensen_uten_content_length_gir_413(klient: TestClient, testruter) -> None:
    """Grensen holder også når kroppen kommer i biter, og ruta kalles ikke."""
    nokkel = hent_csrf(klient)
    grense = "grense123"

    def biter():
        hode = (
            f"--{grense}\r\nContent-Disposition: form-data; name=\"csrf_token\"\r\n\r\n{nokkel}\r\n"
            f"--{grense}\r\nContent-Disposition: form-data; name=\"bilde\"; filename=\"a.jpg\"\r\n"
            "Content-Type: image/jpeg\r\n\r\n"
        )
        yield hode.encode()
        bit = b"x" * 65536
        for _ in range(MAKS_MULTIPART // len(bit) + 1):
            yield bit

    svar = klient.post(
        "/_test/filer", content=biter(), headers={"Content-Type": f"multipart/form-data; boundary={grense}"}
    )
    assert svar.status_code == 413


def test_urlencoded_grensen_er_fortsatt_1_mb(klient: TestClient, testruter) -> None:
    """Story 2.7 hever bare grensen for multipart. Urlencoded over 1 MB gir 413 med den vanlige teksten."""
    nokkel = hent_csrf(klient)
    svar = klient.post("/_test/filer", data={"csrf_token": nokkel, "tekst": "x" * (2 * 1024 * 1024)})
    assert svar.status_code == 413
    assert "Noe gikk galt. Prøv igjen om litt." in svar.text


def test_grensene_for_kroppen() -> None:
    """AD-18: multipart har plass til én fil og ett beholdt bilde (base64) av største størrelse,
    med 256 KiB margin. Teksten på 413-siden er den samme som feltfeilen i `oppdrag/bilde.py`."""
    from app.oppdrag.bilde import FOR_STORT, MAKS_BYTE

    assert MAKS_KROPP == 1024 * 1024
    assert MAKS_MULTIPART == MAKS_BYTE + -(-MAKS_BYTE * 4 // 3) + 256 * 1024
    assert MAKS_MULTIPART > MAKS_BYTE + len(base64_av(MAKS_BYTE)) + 100_000
    assert BILDET_ER_FOR_STORT == FOR_STORT


def base64_av(antall: int) -> bytes:
    import base64

    return base64.b64encode(bytes(antall))


def test_multipart_med_fil_uten_csrf_gir_403(klient: TestClient, testruter) -> None:
    """Invariant 1.x: en fil endrer ikke CSRF-sjekken."""
    hent_csrf(klient)
    svar = klient.post(
        "/_test/filer", data={"csrf_token": "feil"}, files={"bilde": ("a.jpg", b"x", "image/jpeg")}
    )
    assert svar.status_code == 403


def test_egen_cache_control_beholdes(klient: TestClient, testruter) -> None:
    """AD-18: en `Cache-Control` ruta har satt selv, beholdes, og `no-store` legges ikke til."""
    svar = klient.get("/_test/egen-buffer")
    assert svar.headers.get_list("cache-control") == ["private, max-age=60"]
    assert svar.headers["x-content-type-options"] == "nosniff"


def test_html_med_egen_cache_control_far_likevel_no_store(klient: TestClient, testruter) -> None:
    """FR-2: bare JPEG-svar (bilderutene) beholder sin egen `Cache-Control`."""
    svar = klient.get("/_test/html-buffer")
    assert svar.headers.get_list("cache-control") == ["no-store"]


def test_svar_uten_egen_cache_control_far_no_store(klient: TestClient, testruter) -> None:
    """FR-2: alt annet enn `/static/` og ruter med egen `Cache-Control` har fortsatt `no-store`."""
    nokkel = hent_csrf(klient)
    svar = klient.post("/_test/filer", data={"csrf_token": nokkel})
    assert svar.headers.get_list("cache-control") == ["no-store"]
