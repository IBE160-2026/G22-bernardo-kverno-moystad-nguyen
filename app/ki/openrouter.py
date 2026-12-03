"""OpenRouter-leverandøren for KI-forslag (FR-23–FR-25, AD-12)."""

import json
import re
from pathlib import Path

import httpx

from app.core.domene import KATEGORIER

MODELL = "baidu/ernie-5.5-flash-preview:free"
_MAKS_SVARBYTE = 64 * 1024
_ENDEPUNKT = "https://openrouter.ai/api/v1/chat/completions"
_PROMPT = Path(__file__).with_name("prompt.txt").read_text(encoding="utf-8").format(
    kategorier=", ".join(f"{kode} ({navn})" for kode, navn in KATEGORIER)
)


def gyldig_nokkelformat(nokkel: str) -> bool:
    return re.fullmatch(r"sk-or-v1-[0-9a-f]{64}", nokkel) is not None


class OpenRouter:
    def __init__(self, api_nokkel: str):
        self._api_nokkel = api_nokkel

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
                    "model": MODELL,
                    "messages": [
                        {"role": "system", "content": _PROMPT},
                        {"role": "user", "content": beskrivelse},
                    ],
                    "response_format": {"type": "json_object"},
                    "temperature": 0,
                    "reasoning": {"enabled": False},
                    "max_tokens": 800,
                },
            ) as svar:
                svar.raise_for_status()
                svarinnhold = bytearray()
                async for delinnhold in svar.aiter_bytes(chunk_size=4096):
                    if len(svarinnhold) + len(delinnhold) > _MAKS_SVARBYTE:
                        raise ValueError("OpenRouter-svaret er for stort")
                    svarinnhold.extend(delinnhold)
        data = json.loads(svarinnhold)
        if data.get("error"):
            raise ValueError("OpenRouter avviste forespørselen")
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
