"""Personvernbegrenset visningsmodell for FR-21 (AD-16, AR-24), og sletting av konto (FR-4, AD-8).

`slett_konto` styrer slettingen i forespørselens ene transaksjon (AD-8, AD-17): først lager
`identity` gravsteinen og sletter sesjonene og innloggingsforsøkene, så behandler `oppdrag`
dataene etter tabellen i FR-4. Både `/profil/slett` og `app.admin slett-konto` bruker den.
"""

from dataclasses import dataclass, replace
from decimal import ROUND_HALF_UP
from statistics import mean

from sqlalchemy.orm import Session

from app.core.domene import Erfaring, avrundet_vurderingssnitt
from app.identity.service import Profilopplysninger, hent_profilopplysninger, slett_personopplysninger
from app.oppdrag.service import (
    MottattTilbakemelding,
    behandle_slettet_konto,
    erfaring,
    mottatte_tilbakemeldinger,
)


@dataclass(frozen=True)
class Profil:
    opplysninger: Profilopplysninger
    erfaring: Erfaring
    tilbakemeldinger: tuple[MottattTilbakemelding, ...]
    egen: bool

    @property
    def fylte_stjerner(self) -> int:
        snitt = avrundet_vurderingssnitt(self.erfaring)
        return int(snitt.to_integral_value(rounding=ROUND_HALF_UP)) if snitt is not None else 0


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


def slett_konto(db: Session, bruker_id: int) -> None:
    """Sletter kontoen til `bruker_id` (FR-4, AD-8).

    Gravsteinen settes først, så to samtidige slettinger serialiseres på `bruker`-raden, og den
    andre får `FinnesIkke`. `Konflikt` betyr at en part endret et av oppdragene samtidig. Begge
    kastes videre, og ruta ruller da tilbake alt. Committer aldri (AD-17).
    """
    slett_personopplysninger(db, bruker_id)
    behandle_slettet_konto(db, bruker_id)
