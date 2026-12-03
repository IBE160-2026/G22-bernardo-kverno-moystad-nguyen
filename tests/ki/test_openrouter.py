"""Story 5.2 (FR-23–FR-25): utgavevalg og leverandørkontrakten."""

import asyncio
import json
import logging

import httpx
import pytest

from app import lag_app
from app.core.config import Settings
from app.core.domene import KATEGORIKODER
from app.ki import openrouter, service
from app.ki.mock import Mock

TESTNOKKEL = "sk-or-v1-" + "a" * 64
GYLDIG = {
    "kategori": "snomaking",
    "tittel": "Måke innkjørselen",
    "beskrivelse": "Jeg trenger hjelp til å måke innkjørselen.",
    "tips": "Skriv gjerne når det passer.",
}


@pytest.mark.parametrize(
    ("miljo", "nokkel", "modell", "ekstern"),
    [
        ("production", TESTNOKKEL, openrouter.MODELL, True),
        ("production", "", openrouter.MODELL, False),
        ("production", "sk-or-v1-din-nokkel", openrouter.MODELL, False),
        ("production", TESTNOKKEL, "", False),
        ("production", TESTNOKKEL, openrouter.MODELL.removesuffix(":free"), False),
        ("production", TESTNOKKEL, "openrouter/free", False),
        ("test", TESTNOKKEL, openrouter.MODELL, False),
        ("local", TESTNOKKEL, openrouter.MODELL, False),
    ],
)
def test_valg_ved_oppstart(miljo, nokkel, modell, ekstern):
    settings = Settings(
        _env_file=None,
        app_env=miljo,
        database_url="postgresql+psycopg://localhost/nabolagshelten",
        secret_key="lokal testsignering med minst 32 tegn",
        openrouter_api_key=nokkel,
        openrouter_model=modell,
        vercel="",
    )
    app = lag_app(settings=settings)
    try:
        utgave = service.velg_utgave(app.state.ki_utgave)
        assert isinstance(utgave, openrouter.OpenRouter if ekstern else Mock)
        assert utgave.sender_eksternt() is ekstern
    finally:
        app.state.motor.dispose()


@pytest.fixture
def transport(monkeypatch):
    klientklasse = httpx.AsyncClient

    def koble_til(handler):
        monkeypatch.setattr(
            openrouter.httpx,
            "AsyncClient",
            lambda **valg: klientklasse(transport=httpx.MockTransport(handler), **valg),
        )

    return koble_til


def _svar(innhold, *, grunn="stop", avslag=None):
    melding = {"content": innhold}
    if avslag:
        melding["refusal"] = avslag
    return {"choices": [{"finish_reason": grunn, "message": melding}]}


def test_nyttelast_og_validert_svar(transport):
    beskrivelse = "Jeg trenger hjelp til å måke innkjørselen."

    def handler(request):
        assert all(frist is None for frist in request.extensions["timeout"].values())
        assert request.method == "POST"
        assert str(request.url) == "https://openrouter.ai/api/v1/chat/completions"
        assert request.headers["Authorization"] == f"Bearer {TESTNOKKEL}"
        data = json.loads(request.content)
        assert data["model"] == openrouter.MODELL
        assert data["response_format"] == {"type": "json_object"}
        system, bruker = data["messages"]
        assert system["role"] == "system"
        assert all(kode in system["content"] for kode in KATEGORIKODER)
        assert "bokmål" in system["content"]
        assert bruker == {"role": "user", "content": beskrivelse}
        assert data["temperature"] == 0
        assert data["reasoning"] == {"enabled": False}
        assert data["max_tokens"] == 800
        assert set(data) == {
            "model", "messages", "response_format", "temperature", "reasoning", "max_tokens"
        }
        return httpx.Response(200, json=_svar(json.dumps(GYLDIG)))

    transport(handler)
    forslag = asyncio.run(service.hent_forslag(openrouter.OpenRouter(TESTNOKKEL), beskrivelse))
    assert forslag == service.Forslag(**GYLDIG)


@pytest.mark.parametrize(
    ("status", "data"),
    [
        (401, {"error": {"message": "Avvist"}}),
        (502, _svar(json.dumps(GYLDIG))),
        (429, {"error": {"message": "Kvote hos leverandøren"}}),
        (200, {"error": {"message": "Leverandørfeil"}}),
        (200, {**_svar(json.dumps(GYLDIG)), "error": {"message": "Avvist"}}),
        (200, {"choices": []}),
        (200, _svar(None)),
        (200, _svar(json.dumps(GYLDIG), grunn="length")),
        (200, _svar(json.dumps(GYLDIG), avslag="Avvist selv med gyldig JSON")),
        (200, _svar("ugyldig JSON")),
        (200, _svar(json.dumps({**GYLDIG, "kategori": "ukjent"}))),
        (200, _svar(json.dumps({**GYLDIG, "tittel": "ab"}))),
    ],
)
def test_avvist_eller_ugyldig_svar(transport, status, data):
    transport(lambda request: httpx.Response(status, json=data))
    beskrivelse = "Privat beskrivelse for testen."
    assert asyncio.run(service.hent_forslag(openrouter.OpenRouter(TESTNOKKEL), beskrivelse)) is None


@pytest.mark.parametrize("status", [200, 502])
def test_nokkel_beskrivelse_og_svar_logges_ikke(transport, caplog, status):
    nokkel = "sk-or-v1-" + "c3d4" * 16
    beskrivelse = "KONFIDENSIELL_INNDATA_91a"
    svarsentinel = "KONFIDENSIELT_SVAR_27b"
    data = (
        _svar(json.dumps({**GYLDIG, "tips": svarsentinel}))
        if status == 200
        else {"error": {"message": svarsentinel}}
    )
    transport(lambda request: httpx.Response(status, json=data))
    with caplog.at_level(logging.DEBUG):
        forslag = asyncio.run(service.hent_forslag(openrouter.OpenRouter(nokkel), beskrivelse))
    if status == 200:
        assert forslag is not None and forslag.tips == svarsentinel
    else:
        assert forslag is None
    assert nokkel not in caplog.text
    assert beskrivelse not in caplog.text
    assert svarsentinel not in caplog.text


def test_for_stort_svar_avbrytes_for_hele_responsen_er_lest(transport):
    class StorRespons(httpx.AsyncByteStream):
        async def __aiter__(self):
            yield b" " * (openrouter._MAKS_SVARBYTE + 4096)
            pytest.fail("Klienten ba om mer data etter at grensen var overskredet")

    transport(lambda request: httpx.Response(200, stream=StorRespons()))
    assert asyncio.run(
        service.hent_forslag(openrouter.OpenRouter(TESTNOKKEL), GYLDIG["beskrivelse"])
    ) is None


def test_samlet_frist_avbryter_openrouter(transport, monkeypatch):
    async def handler(request):
        await asyncio.sleep(1)
        return httpx.Response(200, json=_svar(json.dumps(GYLDIG)))

    monkeypatch.setattr(service, "FRIST_SEKUNDER", 0.01)
    transport(handler)
    assert asyncio.run(
        service.hent_forslag(openrouter.OpenRouter(TESTNOKKEL), GYLDIG["beskrivelse"])
    ) is None
