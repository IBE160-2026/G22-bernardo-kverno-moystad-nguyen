"""FR-25 og FR-26: regler, validering og tidsfrist."""

import asyncio
import json
import logging

import pytest

from app.ki import service
from app.ki.mock import FeilMock, Mock


@pytest.mark.parametrize(
    ("tekst", "kategori", "tittel"),
    [
        ("måke snø i innkjørselen", "snomaking", "Måke snø i innkjørselen"),
        ("hundre kroner for oppdraget", "dyrepass", "Hundre kroner for oppdraget"),
        ("strømbrudd i bygget", "snomaking", "Strømbrudd i bygget"),
        ("hjelp kl. 07:30. Det passer godt", "annet", "Hjelp kl. 07:30"),
        ("Ja! Trenger hjelp med plenen", "hage", "Hage"),
        ("ßa! Trenger hjelp med plenen", "hage", "Hage"),
        ("En sofa først\nDeretter snø", "snomaking", "En sofa først"),
    ],
)
def test_mock_er_deterministisk(tekst, kategori, tittel):
    forslag = asyncio.run(service.hent_forslag(Mock(), tekst))
    assert forslag == asyncio.run(service.hent_forslag(Mock(), tekst))
    assert forslag.kategori == kategori
    assert forslag.tittel == tittel
    assert forslag.beskrivelse == tekst[0].upper() + tekst[1:] + "."
    assert forslag.tips is None


def test_mock_holder_tegnbudsjettet():
    forslag = asyncio.run(service.hent_forslag(Mock(), "a" * 1000))
    assert len(forslag.tittel) == 80
    assert len(forslag.beskrivelse) == 1000
    assert not forslag.beskrivelse.endswith(".")


def test_mock_bevarer_beskrivelsen_naar_stor_forbokstav_tar_mer_plass():
    tekst = "ß" + "a" * 999
    forslag = asyncio.run(service.hent_forslag(Mock(), tekst))
    assert forslag.beskrivelse == tekst


class Leverandordobbel(Mock):
    def __init__(self, svar):
        self.svar = svar

    async def foresla(self, beskrivelse):
        return self.svar


GYLDIG = {"tittel": "  Ma\u030ake  ", "kategori": " hage ", "beskrivelse": "  Trenger hjelp.  "}


@pytest.mark.parametrize(
    "innhold",
    [
        "{",
        "[]",
        json.dumps({**GYLDIG, "kategori": "ukjent"}),
        json.dumps({**GYLDIG, "tittel": "ab"}),
        json.dumps({**GYLDIG, "tittel": "To\nlinjer"}),
        json.dumps({**GYLDIG, "tittel": "a" * 81}),
        json.dumps({**GYLDIG, "beskrivelse": "kort"}),
        json.dumps({**GYLDIG, "beskrivelse": "a" * 1001}),
        json.dumps({**GYLDIG, "tips": "a" * 201}),
        json.dumps({**GYLDIG, "tips": 12}),
    ],
)
def test_ugyldige_svar_avvises(innhold):
    assert asyncio.run(service.hent_forslag(Leverandordobbel(innhold), "Testbeskrivelse")) is None


def test_normaliserer_svar_og_tips():
    gyldig = {**GYLDIG, "tips": "  Na\u030ar passer det? "}
    forslag = asyncio.run(service.hent_forslag(Leverandordobbel(json.dumps(gyldig)), "Testbeskrivelse"))
    assert forslag == service.Forslag("hage", "Måke", "Trenger hjelp.", "Når passer det?")


def test_tidsfrist(monkeypatch):
    class TregMock(Mock):
        async def foresla(self, beskrivelse):
            await asyncio.sleep(0.05)
            return await super().foresla(beskrivelse)

    assert asyncio.run(service.hent_forslag(TregMock(), "Testbeskrivelse")) is not None
    monkeypatch.setattr(service, "FRIST_SEKUNDER", 0.01)
    assert asyncio.run(service.hent_forslag(TregMock(), "Testbeskrivelse")) is None


def _ki_advarsler(caplog):
    return [
        r.getMessage() for r in caplog.records
        if r.name == "app.ki.service" and r.levelno == logging.WARNING
    ]


def test_feil_i_utgaven_logges_med_bare_feiltype(caplog):
    """#49: feilen synes i loggen, men brukeren får samme fallback (None) som før."""
    with caplog.at_level(logging.DEBUG):
        assert asyncio.run(service.hent_forslag(FeilMock(), "Privat beskrivelse")) is None
    assert _ki_advarsler(caplog) == ["KI-forslag feilet (FeilMock): RuntimeError"]
    assert "Privat beskrivelse" not in caplog.text
    assert "Simulert KI-feil" not in caplog.text


def test_ugyldig_svar_logges_uten_svarteksten(caplog):
    svar = json.dumps({**GYLDIG, "kategori": "HEMMELIG_KATEGORI"})
    with caplog.at_level(logging.DEBUG):
        assert asyncio.run(service.hent_forslag(Leverandordobbel(svar), "Testbeskrivelse")) is None
    assert _ki_advarsler(caplog) == ["KI-forslag feilet (Leverandordobbel): ValueError"]
    assert "HEMMELIG_KATEGORI" not in caplog.text


def test_svar_etter_fristen_logges(monkeypatch, caplog):
    tider = iter([0.0, service.FRIST_SEKUNDER + 1])
    monkeypatch.setattr(service, "monotonic", lambda: next(tider))
    with caplog.at_level(logging.DEBUG):
        assert asyncio.run(service.hent_forslag(Mock(), "Testbeskrivelse")) is None
    assert _ki_advarsler(caplog) == ["KI-forslag feilet (Mock): svaret kom etter fristen"]


def test_mock_gir_ingen_advarsel(caplog):
    with caplog.at_level(logging.DEBUG):
        assert asyncio.run(service.hent_forslag(Mock(), "Testbeskrivelse")) is not None
    assert _ki_advarsler(caplog) == []
