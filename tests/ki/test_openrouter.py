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
    ("miljo", "nokkel", "modell", "ekstern", "grunn"),
    [
        ("production", TESTNOKKEL, openrouter.MODELL, True, None),
        ("production", "", openrouter.MODELL, False, "OPENROUTER_API_KEY mangler"),
        ("production", "sk-or-v1-din-nokkel", openrouter.MODELL, False, "feil format"),
        ("production", TESTNOKKEL, "", False, "OPENROUTER_MODEL er ikke"),
        (
            "production", TESTNOKKEL, openrouter.MODELL.removesuffix(":free"), False,
            "OPENROUTER_MODEL er ikke",
        ),
        ("production", TESTNOKKEL, "openrouter/free", False, "OPENROUTER_MODEL er ikke"),
        ("test", TESTNOKKEL, openrouter.MODELL, False, None),
        ("local", TESTNOKKEL, openrouter.MODELL, False, None),
    ],
)
def test_valg_ved_oppstart(miljo, nokkel, modell, ekstern, grunn, caplog):
    settings = Settings(
        _env_file=None,
        app_env=miljo,
        database_url="postgresql+psycopg://localhost/nabolagshelten",
        secret_key="lokal testsignering med minst 32 tegn",
        openrouter_api_key=nokkel,
        openrouter_model=modell,
        vercel="",
    )
    with caplog.at_level(logging.DEBUG, logger="app.ki.service"):
        app = lag_app(settings=settings)
    try:
        utgave = service.velg_utgave(app.state.ki_utgave)
        assert isinstance(utgave, openrouter.OpenRouter if ekstern else Mock)
        assert utgave.sender_eksternt() is ekstern
    finally:
        app.state.motor.dispose()
    # #49: valget logges alltid, og stille fallback i produksjon gir en advarsel med årsaken.
    valg = [r for r in caplog.records if r.name == "app.ki.service"]
    assert len(valg) == 1
    assert valg[0].getMessage().startswith(
        "KI-utgave: openrouter" if ekstern else "KI-utgave: mock"
    )
    if grunn:
        assert valg[0].levelno == logging.WARNING
        assert grunn in valg[0].getMessage()
    else:
        assert valg[0].levelno == logging.INFO
    if nokkel:
        assert nokkel not in caplog.text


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
        # Modellen krever resonnering: lav innsats, og resonneringen holdes utenfor svaret.
        assert data["reasoning"] == {"effort": "low", "exclude": True}
        assert data["max_tokens"] == 2000
        # NFR-9: bare leverandører som ikke lagrer eller trener på teksten.
        assert data["provider"] == {"data_collection": "deny"}
        assert set(data) == {
            "model", "messages", "response_format", "temperature", "reasoning", "max_tokens",
            "provider",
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


def _ki_advarsler(caplog):
    return [
        r.getMessage() for r in caplog.records
        if r.name == "app.ki.service" and r.levelno == logging.WARNING
    ]


@pytest.mark.parametrize(
    ("status", "data", "forventet"),
    [
        (401, {"error": {"message": "User not found."}}, "HTTP 401 (nøkkelen ble avvist)"),
        (
            404, {"error": {"code": 404, "message": "No endpoints found for x/y:free."}},
            "HTTP 404 (modellen har ingen leverandør)",
        ),
        (
            404, {"error": {"message": "No endpoints found matching your data policy"}},
            "HTTP 404 (ingen leverandør oppfyller personvernkravet)",
        ),
        (
            404,
            {"error": {"message": "No endpoints found that can handle the requested parameters."}},
            "HTTP 404 (ingen leverandør støtter parameterne)",
        ),
        (400, {"error": {"message": "x/y is not a valid model ID"}}, "HTTP 400 (modellen finnes ikke)"),
        (
            400,
            {"error": {"message": "Reasoning is mandatory for this endpoint and cannot be disabled."}},
            "HTTP 400 (modellen krever resonnering)",
        ),
        # OpenRouter sender ofte bare «Provider returned error» ved 429 fra leverandøren.
        (429, {"error": {"message": "Provider returned error"}}, "HTTP 429 (kvote eller ratebegrensning)"),
        (402, {"error": {"message": "Insufficient credits"}}, "HTTP 402 (kontoen mangler kreditt)"),
        (429, {"error": {"message": "Rate limit exceeded"}}, "HTTP 429 (kvote eller ratebegrensning)"),
        (502, {"error": {"message": "Bad gateway"}}, "HTTP 502 (ukjent årsak)"),
        (503, ["ikke et objekt"], "HTTP 503 (ukjent årsak)"),
        (200, {"error": {"message": "Leverandørfeil"}}, "HTTP 200 (ukjent årsak)"),
        (200, {"choices": []}, "IndexError"),
        (200, _svar("ugyldig JSON"), "JSONDecodeError"),
    ],
)
def test_feil_fra_openrouter_logges_med_bare_feiltype(transport, caplog, status, data, forventet):
    """#49: status og en fast årsak synes i loggen, aldri OpenRouters egen tekst."""
    transport(lambda request: httpx.Response(status, json=data))
    with caplog.at_level(logging.DEBUG):
        forslag = asyncio.run(
            service.hent_forslag(openrouter.OpenRouter(TESTNOKKEL), "Privat beskrivelse")
        )
    assert forslag is None
    assert _ki_advarsler(caplog) == [f"KI-forslag feilet (OpenRouter): {forventet}"]
    melding = (
        data.get("error", {}).get("message", "ugyldig JSON") if isinstance(data, dict) else data[0]
    )
    assert melding not in caplog.text
    assert TESTNOKKEL not in caplog.text
    assert "Privat beskrivelse" not in caplog.text


def test_feiltekst_som_gjengir_beskrivelsen_logges_ikke(transport, caplog):
    """AD-12: selv om leverandøren siterer teksten i feilen, logges bare den faste årsaken."""
    beskrivelse = "KONFIDENSIELL_INNDATA_44c"
    data = {"error": {"message": f"Rate limit for input: {beskrivelse}", "metadata": {"raw": beskrivelse}}}
    transport(lambda request: httpx.Response(429, json=data))
    with caplog.at_level(logging.DEBUG):
        assert asyncio.run(
            service.hent_forslag(openrouter.OpenRouter(TESTNOKKEL), beskrivelse)
        ) is None
    assert _ki_advarsler(caplog) == ["KI-forslag feilet (OpenRouter): HTTP 429 (kvote eller ratebegrensning)"]
    assert beskrivelse not in caplog.text


def test_modellproven_kan_bruke_en_annen_modell(transport):
    """FR-24: modellprøven kan prøve en kandidat. Appen selv bruker alltid MODELL."""
    sendt = []

    def handler(request):
        sendt.append(json.loads(request.content)["model"])
        return httpx.Response(200, json=_svar(json.dumps(GYLDIG)))

    transport(handler)
    asyncio.run(service.hent_forslag(openrouter.OpenRouter(TESTNOKKEL, "x/kandidat:free"), "Tekst"))
    asyncio.run(service.hent_forslag(openrouter.OpenRouter(TESTNOKKEL), "Tekst"))
    assert sendt == ["x/kandidat:free", openrouter.MODELL]


def test_gyldig_svar_gir_ingen_advarsel(transport, caplog):
    transport(lambda request: httpx.Response(200, json=_svar(json.dumps(GYLDIG))))
    with caplog.at_level(logging.DEBUG):
        forslag = asyncio.run(
            service.hent_forslag(openrouter.OpenRouter(TESTNOKKEL), GYLDIG["beskrivelse"])
        )
    assert forslag == service.Forslag(**GYLDIG)
    assert _ki_advarsler(caplog) == []


def test_for_stort_svar_avbrytes_for_hele_responsen_er_lest(transport):
    class StorRespons(httpx.AsyncByteStream):
        async def __aiter__(self):
            yield b" " * (openrouter._MAKS_SVARBYTE + 4096)
            pytest.fail("Klienten ba om mer data etter at grensen var overskredet")

    transport(lambda request: httpx.Response(200, stream=StorRespons()))
    assert asyncio.run(
        service.hent_forslag(openrouter.OpenRouter(TESTNOKKEL), GYLDIG["beskrivelse"])
    ) is None


def test_samlet_frist_avbryter_openrouter(transport, monkeypatch, caplog):
    async def handler(request):
        await asyncio.sleep(1)
        return httpx.Response(200, json=_svar(json.dumps(GYLDIG)))

    monkeypatch.setattr(service, "FRIST_SEKUNDER", 0.01)
    transport(handler)
    with caplog.at_level(logging.DEBUG):
        assert asyncio.run(
            service.hent_forslag(openrouter.OpenRouter(TESTNOKKEL), GYLDIG["beskrivelse"])
        ) is None
    assert _ki_advarsler(caplog) == ["KI-forslag feilet (OpenRouter): fristen på 0.01 s gikk ut"]
