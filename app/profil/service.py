"""Personvernbegrenset visningsmodell for FR-21 (AD-16, AR-24)."""

from dataclasses import dataclass, replace
from math import floor
from statistics import mean

from sqlalchemy.orm import Session

from app.core.domene import Erfaring
from app.identity.service import Profilopplysninger, hent_profilopplysninger
from app.oppdrag.service import MottattTilbakemelding, erfaring, mottatte_tilbakemeldinger


@dataclass(frozen=True)
class Profil:
    opplysninger: Profilopplysninger
    erfaring: Erfaring
    tilbakemeldinger: tuple[MottattTilbakemelding, ...]
    egen: bool

    @property
    def fylte_stjerner(self) -> int:
        snitt = self.erfaring.snitt
        return floor(snitt + 0.5) if snitt is not None else 0


def hent_profil(db: Session, bruker_id: int, *, egen: bool = False) -> Profil | None:
    opplysninger = hent_profilopplysninger(db, bruker_id)
    if opplysninger is None:
        return None
    fullforte = erfaring(db, [bruker_id])[bruker_id]
    tilbakemeldinger = mottatte_tilbakemeldinger(db, bruker_id)
    # Snittet og listen må bygge på de samme radene ved samtidig innsending.
    snitt = mean(t.vurdering for t in tilbakemeldinger) if tilbakemeldinger else None
    return Profil(
        opplysninger=opplysninger,
        erfaring=replace(fullforte, snitt=snitt, antall_vurderinger=len(tilbakemeldinger)),
        tilbakemeldinger=tilbakemeldinger,
        egen=egen,
    )
