"""Deterministiske forslag fra nøkkelordtabellen i FR-26."""

import json
import re

from app.core import domene

_NOKKELORD = (
    ("snomaking", ("snø", "måke", "brøyte", "strø")),
    ("hage", ("hage", "plen", "gress", "klippe", "hekk", "løv", "luke")),
    ("baerehjelp-flytting", ("bære", "flytte", "flytting", "sofa", "møbel", "eske")),
    ("dyrepass", ("hund", "katt", "lufte", "dyr", "mate")),
    ("teknologihjelp", ("pc", "data", "ipad", "nettbrett", "mobil", "wifi", "tv", "skriver")),
)


def _stor_forbokstav(tekst: str) -> str:
    return tekst[:1].upper() + tekst[1:]


class Mock:
    def sender_eksternt(self) -> bool:
        return False

    async def foresla(self, beskrivelse: str) -> str:
        ordliste = re.findall(r"\w+", beskrivelse.casefold())
        kategori = next(
            (kode for kode, prefiks in _NOKKELORD
             if any(ordet.startswith(prefiks) for ordet in ordliste)),
            "annet",
        )
        setning = beskrivelse.split("\n", 1)[0]
        for treff in re.finditer(r"[.!?][^\S\n]+(\S)", setning):
            if treff[1].isupper():
                setning = setning[:treff.start()]
                break
        setning = setning.strip().rstrip(".!?").rstrip()
        if len(setning) < domene.TITTEL_MIN:
            tittel = domene.kategori_tekst(kategori)
        else:
            tittel = _stor_forbokstav(setning)[:domene.TITTEL_MAKS].rstrip()

        tekst = _stor_forbokstav(beskrivelse)
        if len(tekst) > domene.BESKRIVELSE_MAKS:
            tekst = beskrivelse
        if len(tekst) < domene.BESKRIVELSE_MAKS and not tekst.endswith((".", "!", "?")):
            tekst += "."
        return json.dumps({"kategori": kategori, "tittel": tittel, "beskrivelse": tekst})


class FeilMock(Mock):
    async def foresla(self, beskrivelse: str) -> str:
        raise RuntimeError("Simulert KI-feil")
