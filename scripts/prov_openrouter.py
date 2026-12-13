"""Frivillig modellprøve for FR-24 og FR-25 med fem faste, fiktive oppdragstekster.

`--modell <id>` prøver en annen modell enn `MODELL` før et bytte. Appen bruker alltid `MODELL`.
"""

import argparse
import asyncio
import sys

from app.core.config import les_settings
from app.ki.openrouter import MODELL, OpenRouter, gyldig_nokkelformat
from app.ki.service import hent_forslag

EKSEMPLER = (
    ("UJ-1", "Trenger noen som kan måke snø i innkjørselen min i morgen.", "snomaking"),
    ("Hage", "Treng hjelp til å klippe hekken langs gjerdet på laurdag.", "hage"),
    ("Bærehjelp", "Jeg trenger hjelp til å bære et lite bord opp én etasje.", "baerehjelp-flytting"),
    ("Dyrepass", "Kan nokon lufte hunden min på tysdag ettermiddag?", "dyrepass"),
    ("Teknologi", "eg får ikkje kopla mobilen til det trådlause nettet", "teknologihjelp"),
)


async def hoved(modell: str = MODELL) -> int:
    nokkel = les_settings().openrouter_api_key.strip()
    if not gyldig_nokkelformat(nokkel):
        print("Modellprøven krever en OpenRouter-testnøkkel i OPENROUTER_API_KEY.")
        return 1
    if not sys.stdin.isatty():
        print("Kjør modellprøven i en interaktiv terminal for å vurdere språk og innhold.")
        return 1

    print(f"Modell: {modell}")
    utgave = OpenRouter(nokkel, modell)
    rapport = []
    for navn, tekst, forventet in EKSEMPLER:
        forslag = await hent_forslag(utgave, tekst)
        if forslag is None:
            rapport.append((navn, "Ingen", "Ikke vurdert", "Ikke vurdert", "Ikke vurdert", "Ingen gyldig respons"))
            continue
        # De fiktive forslagene vises bare for manuell vurdering i denne terminalen.
        print(f"\n{navn}: {tekst}")
        print(f"Kategori: {forslag.kategori} (forventet {forventet})")
        print(forslag.tittel)
        print(forslag.beskrivelse)
        if forslag.tips:
            print(f"Tips: {forslag.tips}")
        bokmal = input("Bokmål i alle tekstfelt? (ja/nei) ").strip()
        nye_fakta = input("Nye opplysninger i tittelen eller beskrivelsen? (ja/nei) ").strip()
        endret = input("Vesentlige opplysninger eller mening tapt eller endret? (ja/nei) ").strip()
        rapport.append((navn, forslag.kategori, bokmal, nye_fakta, endret, "Bestått"))

    print("\n| Eksempel | Kategori | Bokmål | Nye opplysninger | Tapt eller endret | FR-25 |")
    print("| --- | --- | --- | --- | --- | --- |")
    for rad in rapport:
        print("| " + " | ".join(rad) + " |")
    return int(any(
        kategori != forventet
        or bokmal != "ja"
        or nye_fakta != "nei"
        or endret != "nei"
        or fr25 != "Bestått"
        for (_, kategori, bokmal, nye_fakta, endret, fr25), (_, _, forventet)
        in zip(rapport, EKSEMPLER, strict=True)
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modell", default=MODELL, help=f"modell-ID (standard: {MODELL})")
    raise SystemExit(asyncio.run(hoved(parser.parse_args().modell)))
