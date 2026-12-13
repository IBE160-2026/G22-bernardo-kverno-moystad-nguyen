"""OpenRouter-leverandøren for KI-forslag (FR-23–FR-25, AD-12)."""

import json
import re
from pathlib import Path

import httpx

from app.core.domene import KATEGORIER

MODELL = "meta/muse-ember-1.1:free"
_MAKS_SVARBYTE = 64 * 1024
_ENDEPUNKT = "https://openrouter.ai/api/v1/chat/completions"
_PROMPT = Path(__file__).with_name("prompt.txt").read_text(encoding="utf-8").format(
    kategorier=", ".join(f"{kode} ({navn})" for kode, navn in KATEGORIER)
)


def gyldig_nokkelformat(nokkel: str) -> bool:
    return re.fullmatch(r"sk-or-v1-[0-9a-f]{64}", nokkel) is not None


# Feilteksten fra OpenRouter logges aldri ordrett, fordi den kan gjengi svar fra
# leverandøren (AD-12). Den oversettes til en av disse faste årsakene (#49).
_KJENTE_ARSAKER = (
    ("data policy", "ingen leverandør oppfyller personvernkravet"),
    ("requested parameters", "ingen leverandør støtter parameterne"),
    ("reasoning is mandatory", "modellen krever resonnering"),
    ("no endpoints found", "modellen har ingen leverandør"),
    ("not a valid model", "modellen finnes ikke"),
    ("rate limit", "kvote eller ratebegrensning"),
    ("user not found", "nøkkelen ble avvist"),
    ("credits", "kontoen mangler kreditt"),
)


_ARSAK_ETTER_STATUS = {
    402: "kontoen mangler kreditt",
    429: "kvote eller ratebegrensning",
}


def kjent_arsak(data: object, status: int | None = None) -> str:
    """En fast årsak fra feilsvaret, aldri leverandørens egen tekst (AD-12, #49)."""
    melding = data.get("error") if isinstance(data, dict) else None
    tekst = melding.get("message") if isinstance(melding, dict) else None
    if isinstance(tekst, str):
        tekst = tekst.lower()
        for monster, arsak in _KJENTE_ARSAKER:
            if monster in tekst:
                return arsak
    return _ARSAK_ETTER_STATUS.get(status, "ukjent årsak")


class OpenRouterFeil(Exception):
    """Feilsvar fra OpenRouter med HTTP-status og en fast årsak (#49)."""

    def __init__(self, status: int, arsak: str):
        super().__init__(f"HTTP {status} ({arsak})")
        self.status = status
        self.arsak = arsak


async def _les_begrenset(svar: httpx.Response) -> bytes:
    innhold = bytearray()
    async for delinnhold in svar.aiter_bytes(chunk_size=4096):
        if len(innhold) + len(delinnhold) > _MAKS_SVARBYTE:
            raise ValueError("OpenRouter-svaret er for stort")
        innhold.extend(delinnhold)
    return bytes(innhold)


def _som_json(innhold: bytes) -> object:
    try:
        return json.loads(innhold)
    except ValueError:
        return None


class OpenRouter:
    def __init__(self, api_nokkel: str, modell: str = MODELL):
        # Appen bruker alltid MODELL. Modellprøven kan prøve en annen modell før byttet (FR-24).
        self._api_nokkel = api_nokkel
        self._modell = modell

    def sender_eksternt(self) -> bool:
        return True

    async def foresla(self, beskrivelse: str) -> str:
        # hent_forslag håndhever den samlede fristen, også ved lesing av svaret.
        async with httpx.AsyncClient(timeout=None, trust_env=False) as klient:
            async with klient.stream(
                "POST",
                _ENDEPUNKT,
                headers={"Authorization": f"Bearer {self._api_nokkel}"},
                json={
                    "model": self._modell,
                    "messages": [
                        {"role": "system", "content": _PROMPT},
                        {"role": "user", "content": beskrivelse},
                    ],
                    "response_format": {"type": "json_object"},
                    "temperature": 0,
                    # Modellen krever resonnering. Lav innsats holder svaret innenfor
                    # fristen, og resonneringen tas ikke med i svaret (FR-25).
                    "reasoning": {"effort": "low", "exclude": True},
                    "max_tokens": 2000,
                    # Bare leverandører som ikke lagrer eller trener på teksten (NFR-9, FR-23).
                    "provider": {"data_collection": "deny"},
                },
            ) as svar:
                svarinnhold = await _les_begrenset(svar)
                if svar.is_error:
                    raise OpenRouterFeil(
                        svar.status_code, kjent_arsak(_som_json(svarinnhold), svar.status_code)
                    )
        data = json.loads(svarinnhold)
        if data.get("error"):
            raise OpenRouterFeil(svar.status_code, kjent_arsak(data, svar.status_code))
        valg = data["choices"][0]
        melding = valg["message"]
        innhold = melding.get("content")
        if (
            valg.get("finish_reason") != "stop"
            or melding.get("refusal")
            or not isinstance(innhold, str)
        ):
            raise ValueError("OpenRouter ga ikke et fullstendig tekstsvar")
        return innhold
