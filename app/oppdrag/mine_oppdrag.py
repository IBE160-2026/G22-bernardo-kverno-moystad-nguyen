"""«Mine oppdrag»: rader, merker, grupper og tallet i menyen (FR-8, FR-18, FR-29, NFR-11, AD-3).

Flyttet ut av `service.py` uendret 2026-12-12. Se oversikten i `service.py`.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core import domene, klokke
from app.identity.service import (
    hent_offentlige_brukere,
)
from app.oppdrag import meldinger
from app.oppdrag.models import Interesse, Oppdrag, TidligereHjelper
from app.oppdrag.felles import ENDRET_ETTER_INTERESSE, TIDSPUNKTET_ER_PASSERT, utgatt
from app.oppdrag.interesse import meldt_for_endring
from app.oppdrag.tilbakemelding import _har_gitt, skal_gi_tilbakemelding

@dataclass(frozen=True)
class OppdragRad:
    """En rad i «Oppdrag jeg har lagt ut» (FR-18). Ingen personfelt (AD-16).

    `merker` er handlingsmerkene fra `merker_lagt_ut`, i visningsrekkefølge.
    `antall_interesserte` er antallet som har meldt interesse når status er `apen`, også 0,
    og ellers `None`, så malen ikke viser linja (FR-18). `hjelper` er visningsnavnet til valgt
    hjelper ved Hjelper valgt og Utført, til «Hjelper: {navn}», og ellers `None` (story 3.3).
    """

    id: int
    tittel: str
    status: str
    tidspunkt: datetime
    merker: tuple[str, ...]
    antall_interesserte: int | None = None
    hjelper: str | None = None

    @property
    def gruppe(self) -> str:
        """«Trenger handling», «Pågår» eller «Ferdige» fra `gruppe_lagt_ut` (FR-18, story 3.5)."""
        return gruppe_lagt_ut(self.status, self.merker)


# ---------- «Mine oppdrag» (FR-8, FR-18, NFR-11, AD-3) ----------

# Handlingsmerkene hos oppdragsgiveren, ordrett fra FR-18 (EXPERIENCE.md § Merker, story 3.5).
VELG_HJELPER = "Velg hjelper"
HJELPEREN_TRAKK_SEG = "Hjelperen trakk seg"
# Handlingsmerket for begge parter ved Hjelper valgt når tidspunktet er passert, ordrett fra FR-18
# (story 4.1).
ER_JOBBEN_GJORT = "Er jobben gjort?"
# Handlingsmerket for begge parter ved Utført til tilbakemeldingen er gitt, ordrett fra FR-18 (story 4.2).
GI_TILBAKEMELDING = "Gi tilbakemelding"
# Årsakene i den nyeste raden i `tidligere_hjelper` som gir «Hjelperen trakk seg» (FR-17, FR-4).
ARSAKER_TRAKK_SEG = frozenset({"trakk_seg", "slettet"})

# Gruppene i begge fanene, ordrett og i visningsrekkefølge (FR-18, EXPERIENCE.md § Grupper).
TRENGER_HANDLING = "Trenger handling"
PAGAR = "Pågår"
FERDIGE = "Ferdige"
GRUPPER = (TRENGER_HANDLING, PAGAR, FERDIGE)
# Id-en til gruppens `h2` (`aria-labelledby`), uten æøå.
GRUPPENOKKEL = {TRENGER_HANDLING: "trenger-handling", PAGAR: "pagar", FERDIGE: "ferdige"}

# Fanene i «Mine oppdrag» (UX-DR23). Verdien av `?fane=`.
FANE_LAGT_UT = "lagt-ut"
FANE_HJELPER = "hjelper"


def hjelperen_trakk_seg(status: str, nyeste_arsak: str | None) -> bool:
    """Om oppdragsgiveren skal se «Hjelperen trakk seg» (FR-17, FR-18, FR-4, AD-3).

    Status `apen` og årsaken i den nyeste raden i `tidligere_hjelper` for oppdraget er
    `trakk_seg` eller `slettet`. Velges en ny hjelper, er status ikke lenger Åpen, og det
    samme gjelder ved avbrudd. Fjernes den nye hjelperen, er den nyeste raden `fjernet`, så
    merket kommer ikke tilbake. Tidspunktet spiller ingen rolle (story 3.5).
    """
    return status == "apen" and nyeste_arsak in ARSAKER_TRAKK_SEG


def merker_lagt_ut(
    status: str,
    tidspunkt: datetime,
    *,
    na: datetime,
    antall_interesserte: int = 0,
    hjelperen_trakk_seg: bool = False,
    skal_gi: bool = False,
) -> tuple[str, ...]:
    """Handlingsmerkene på et eget oppdrag, beregnet ved lesing (FR-8, FR-18, AD-3).

    I fast visningsrekkefølge (story 3.5):
    1. «Hjelperen trakk seg»: `hjelperen_trakk_seg` (fra regelen med samme navn).
    2. «Velg hjelper»: status `apen`, tidspunktet ikke passert, og minst én interessert.
    3. «Tidspunktet er passert»: status `apen` og `utgatt(tidspunkt)`. Står i stedet for
       «Velg hjelper» når tidspunktet er passert.
    4. «Er jobben gjort?»: status `hjelper_valgt` og `utgatt(tidspunkt)` (FR-19, story 4.1).
       Kan ikke stå sammen med de andre, som alle krever Åpen.
    5. «Gi tilbakemelding»: status `utfort` og `skal_gi` (fra `skal_gi_tilbakemelding`:
       ikke gitt, og motparten er ikke slettet, FR-20, story 4.2). Står alene.

    Lista, gruppene, tallet i menyen og detaljene bruker alle denne funksjonen, så de aldri spriker.
    """
    merker: list[str] = []
    if hjelperen_trakk_seg:
        merker.append(HJELPEREN_TRAKK_SEG)
    if status == "apen":
        if utgatt(tidspunkt, na=na):
            merker.append(TIDSPUNKTET_ER_PASSERT)
        elif antall_interesserte > 0:
            merker.append(VELG_HJELPER)
    if status == "hjelper_valgt" and utgatt(tidspunkt, na=na):
        merker.append(ER_JOBBEN_GJORT)
    if status == "utfort" and skal_gi:
        merker.append(GI_TILBAKEMELDING)
    return tuple(merker)


def gruppe_lagt_ut(status: str, merker: tuple[str, ...]) -> str:
    """Gruppen til en rad i «Oppdrag jeg har lagt ut» (FR-18).

    Med minst ett merke «Trenger handling». Uten merke gir Åpen og Hjelper valgt «Pågår», og
    Utført og Avbrutt «Ferdige».
    """
    if merker:
        return TRENGER_HANDLING
    return PAGAR if status in ("apen", "hjelper_valgt") else FERDIGE


def gruppe_hjelper(situasjon: str, merker: tuple[str, ...]) -> str:
    """Gruppen til en rad i «Oppdrag jeg hjelper med», etter brukerens situasjon (FR-18).

    Med minst ett merke «Trenger handling». Uten merke gir «Venter på svar» og «Du er valgt»
    «Pågår», og de seks andre situasjonene «Ferdige», også når oppdraget fortsatt er Åpent.
    """
    if merker:
        return TRENGER_HANDLING
    return PAGAR if situasjon in (VENTER_PA_SVAR, DU_ER_VALGT) else FERDIGE


@dataclass(frozen=True)
class Gruppe:
    """En gruppe i «Mine oppdrag»: navnet (`h2`), id-nøkkelen og radene (FR-18, AD-16)."""

    navn: str
    nokkel: str
    rader: tuple[Any, ...]


def sorter_i_grupper(rader: Iterable[OppdragRad | HjelperRad]) -> list[Gruppe]:
    """Radene i gruppene «Trenger handling», «Pågår» og «Ferdige», i den rekkefølgen (FR-18).

    Hver rad står i nøyaktig én gruppe (`rad.gruppe`), og en gruppe uten rader er ikke med.
    Radene må komme sortert som i FR-10: tidspunkt, så når oppdraget ble lagt ut, så id
    (`lagt_ut_av` og `hjelper_med` gir det). «Trenger handling» og «Pågår» beholder den
    rekkefølgen, tidligste først. «Ferdige» sorteres stabilt på tidspunkt med nyeste først,
    så like tidspunkt fortsatt står med eldste utlagte først, og så id.
    """
    delt: dict[str, list[Any]] = {navn: [] for navn in GRUPPER}
    for rad in rader:
        delt[rad.gruppe].append(rad)
    delt[TRENGER_HANDLING].sort(key=lambda rad: rad.tidspunkt)
    delt[PAGAR].sort(key=lambda rad: rad.tidspunkt)
    delt[FERDIGE].sort(key=lambda rad: rad.tidspunkt, reverse=True)
    return [Gruppe(navn, GRUPPENOKKEL[navn], tuple(delt[navn])) for navn in GRUPPER if delt[navn]]


def standardfane(lagt_ut: Iterable[OppdragRad], hjelper: Iterable[HjelperRad]) -> str:
    """Fanen «Mine oppdrag» åpner uten `?fane=` (UX-DR23, EXPERIENCE.md § tabs).

    «Lagt ut» når den har en rad med merker, ellers «hjelper med» når den har det, ellers
    «lagt ut».
    """
    if any(rad.merker for rad in lagt_ut):
        return FANE_LAGT_UT
    if any(rad.merker for rad in hjelper):
        return FANE_HJELPER
    return FANE_LAGT_UT


def _nyeste_arsak(bruker_id: int | None = None) -> Any:
    """Korrelert subquery: årsaken i den nyeste raden i `tidligere_hjelper` for `Oppdrag.id`.

    Nyeste er høyeste `tidspunkt`, så høyeste `id`, med `LIMIT 1`. Med `bruker_id` bare den
    brukerens rader («Oppdrag jeg hjelper med»), uten `slettet`, som bare en slettet konto har
    og som ikke har noen situasjon (story 4.5). Ellers alle radene for oppdraget
    («Hjelperen trakk seg» hos oppdragsgiveren, også `slettet`).
    """
    vilkar = [TidligereHjelper.oppdrag_id == Oppdrag.id]
    if bruker_id is not None:
        vilkar.append(TidligereHjelper.bruker_id == bruker_id)
        vilkar.append(TidligereHjelper.arsak != "slettet")
    return (
        select(TidligereHjelper.arsak)
        .where(*vilkar)
        .order_by(TidligereHjelper.tidspunkt.desc(), TidligereHjelper.id.desc())
        .limit(1)
        .correlate(Oppdrag)
        .scalar_subquery()
    )


def nyeste_arsak(db: Session, oppdrag_id: int) -> str | None:
    """Årsaken i den nyeste raden i `tidligere_hjelper` for oppdraget, eller `None` (detaljene)."""
    return db.scalar(select(_nyeste_arsak()).where(Oppdrag.id == oppdrag_id))


# Statusene der raden for oppdragsgiveren viser «Hjelper: {navn}» (story 3.3, FR-18).
HJELPER_SYNLIG = frozenset({"hjelper_valgt", "utfort"})


def lagt_ut_av(db: Session, bruker_id: int) -> list[OppdragRad]:
    """Oppdragene brukeren har lagt ut, med merker og antall interesserte (FR-14, FR-18, AD-3).

    Sortert etter tidspunkt, tidligste først, så etter når oppdraget ble lagt ut,
    eldste først, og til sist etter id, så rekkefølgen alltid er fast (som FR-10).
    `klokke.na()` leses én gang, så alle radene bruker samme grense. Antallet
    interesserte kommer fra én gruppert spørring for alle brukerens oppdrag, og står bare
    på åpne oppdrag. Navnet på valgt hjelper står ved Hjelper valgt og Utført, hentet med
    `hent_offentlige_brukere` for alle radene samtidig (story 3.3). Ved Avbrutt står det ikke.
    Årsaken i den nyeste raden i `tidligere_hjelper` kommer fra en korrelert subquery i samme
    spørring, og gir «Hjelperen trakk seg» gjennom `hjelperen_trakk_seg` (story 3.5). Om brukeren har
    gitt tilbakemelding, kommer fra en korrelert `EXISTS` i samme spørring, og om hjelperen er slettet
    fra navnene som allerede hentes, så merket «Gi tilbakemelding» (`skal_gi_tilbakemelding`) ikke gir
    flere spørringer (story 4.2). En hjelper som mangler, regnes som slettet.
    """
    na = klokke.na()
    rader = db.execute(
        select(
            Oppdrag.id,
            Oppdrag.tittel,
            Oppdrag.status,
            Oppdrag.tidspunkt,
            Oppdrag.valgt_hjelper_id,
            _nyeste_arsak().label("tidligere"),
            _har_gitt(bruker_id).label("har_gitt"),
        )
        .where(Oppdrag.oppdragsgiver_id == bruker_id)
        .order_by(Oppdrag.tidspunkt, Oppdrag.opprettet, Oppdrag.id)
    ).all()
    antall: dict[int, int] = {
        oppdrag_id: tall
        for oppdrag_id, tall in db.execute(
            select(Interesse.oppdrag_id, func.count())
            .join(Oppdrag, Oppdrag.id == Interesse.oppdrag_id)
            .where(Oppdrag.oppdragsgiver_id == bruker_id)
            .group_by(Interesse.oppdrag_id)
        )
    }
    hjelpere = hent_offentlige_brukere(
        db,
        [rad.valgt_hjelper_id for rad in rader if rad.status in HJELPER_SYNLIG and rad.valgt_hjelper_id],
    )
    return [
        OppdragRad(
            id=rad.id,
            tittel=rad.tittel,
            status=rad.status,
            tidspunkt=rad.tidspunkt,
            merker=merker_lagt_ut(
                rad.status,
                rad.tidspunkt,
                na=na,
                antall_interesserte=antall.get(rad.id, 0),
                hjelperen_trakk_seg=hjelperen_trakk_seg(rad.status, rad.tidligere),
                skal_gi=skal_gi_tilbakemelding(
                    rad.status,
                    har_gitt=bool(rad.har_gitt),
                    motpart_slettet=rad.valgt_hjelper_id not in hjelpere
                    or hjelpere[rad.valgt_hjelper_id].slettet,
                ),
            ),
            antall_interesserte=antall.get(rad.id, 0) if rad.status == "apen" else None,
            hjelper=hjelpere[rad.valgt_hjelper_id].visningsnavn
            if rad.status in HJELPER_SYNLIG and rad.valgt_hjelper_id in hjelpere
            else None,
        )
        for rad in rader
    ]


# Situasjonene i «Oppdrag jeg hjelper med», ordrett fra FR-18 (EXPERIENCE.md § Mine oppdrag).
VENTER_PA_SVAR = "Venter på svar"
SITUASJON_PASSERT = "Tidspunktet er passert"
IKKE_VALGT = "Ikke valgt"
AVBRUTT = "Avbrutt"
DU_ER_VALGT = "Du er valgt"
UTFORT = "Utført"
DU_ER_IKKE_LENGER_VALGT = "Du er ikke lenger valgt"
DU_TRAKK_DEG = "Du trakk deg"
# Situasjonene der raden kan åpnes (FR-9). De andre viser «bare tittel og status», unntatt
# «Avbrutt» for valgt hjelper, som også kan åpnes (FR-7). Se `kan_apnes`.
SITUASJONER_MED_LENKE = frozenset({VENTER_PA_SVAR, SITUASJON_PASSERT, DU_ER_VALGT, UTFORT})
# Situasjonene etter at valgt hjelper gikk (story 3.4): «Som for andre innloggede» (FR-9), altså en
# lenkerad bare når status er Åpen.
SITUASJONER_SOM_ANDRE = frozenset({DU_ER_IKKE_LENGER_VALGT, DU_TRAKK_DEG})
# Situasjonen etter den nyeste raden i `tidligere_hjelper` (FR-17, FR-18).
SITUASJON_ETTER_ARSAK = {"fjernet": DU_ER_IKKE_LENGER_VALGT, "trakk_seg": DU_TRAKK_DEG}


def kan_apnes(situasjon: str, *, er_valgt_hjelper: bool, status: str | None = None) -> bool:
    """Om raden i «Oppdrag jeg hjelper med» er en lenkerad (FR-9, FR-18, FR-7).

    Valgt hjelper kan alltid åpne oppdraget («Du er valgt», «Utført», «Avbrutt»). Ellers
    bare «Venter på svar» og «Tidspunktet er passert»; «Ikke valgt» og «Avbrutt» uten valgt
    hjelper viser bare tittel og status. «Du er ikke lenger valgt» og «Du trakk deg» er som for
    andre innloggede: en lenkerad når `status` er Åpen, og ellers ikke (story 3.4).
    """
    if er_valgt_hjelper:
        return True
    if situasjon in SITUASJONER_SOM_ANDRE:
        return status == "apen"
    return situasjon in SITUASJONER_MED_LENKE


@dataclass(frozen=True)
class HjelperRad:
    """En rad i «Oppdrag jeg hjelper med» (FR-18). Ingen personfelt (AD-16).

    `situasjon` er fra `situasjon_hjelper`, og `lenke` sier om raden kan åpnes. `merker`
    er handlingsmerkene fra `merker_hjelper` (story 3.2), og `gruppe` kommer fra
    `gruppe_hjelper` (story 3.5).
    """

    id: int
    tittel: str
    status: str
    tidspunkt: datetime
    situasjon: str
    lenke: bool
    merker: tuple[str, ...] = ()

    @property
    def gruppe(self) -> str:
        """«Trenger handling», «Pågår» eller «Ferdige» fra `gruppe_hjelper` (FR-18, story 3.5)."""
        return gruppe_hjelper(self.situasjon, self.merker)

    @property
    def situasjon_synlig(self) -> bool:
        """Når situasjonen er lik statusen («Avbrutt»), vises bare statusmerket (EXPERIENCE.md)."""
        return self.situasjon != domene.status_tekst(self.status)


def situasjon_hjelper(
    status: str,
    tidspunkt: datetime,
    valgt_hjelper_id: int | None,
    bruker_id: int,
    *,
    na: datetime,
    har_interesse: bool = True,
    tidligere: str | None = None,
) -> str:
    """Brukerens situasjon, beregnet ved lesing (FR-18, AD-3).

    Prioriteten er valgt hjelper, så interesse, så den nyeste raden i `tidligere_hjelper`
    (story 3.4), så en som trakk seg og meldte interesse på nytt, ser «Venter på svar».

    Radene for valgt hjelper i FR-18 (story 3.3), med eller uten interesse:
    - Hjelper valgt: «Du er valgt».
    - Utført: «Utført».
    - Avbrutt: «Avbrutt» (FR-7).

    De fire radene for «Har interesse» (`har_interesse`):
    - Åpen, ikke passert: «Venter på svar».
    - Åpen, passert (FR-8): «Tidspunktet er passert».
    - En annen valgt hjelper (Hjelper valgt, Utført eller Avbrutt): «Ikke valgt».
    - Avbrutt uten valgt hjelper: «Avbrutt».

    Uten interesse, etter `tidligere` (årsaken i den nyeste raden, FR-17):
    - `fjernet`: «Du er ikke lenger valgt».
    - `trakk_seg`: «Du trakk deg».

    En status uten rad i tabellen gir `ValueError`, også Åpen med brukeren som valgt
    hjelper, som overgangen i story 3.4 ikke etterlater, og uten interesse og uten en
    `tidligere` som har en situasjon (`slettet` gjelder en slettet konto, som ikke ser fanen).
    """
    if valgt_hjelper_id is not None and valgt_hjelper_id == bruker_id:
        valgt = {"hjelper_valgt": DU_ER_VALGT, "utfort": UTFORT, "avbrutt": AVBRUTT}
        if status not in valgt:
            raise ValueError(f"Ingen situasjon for valgt hjelper med status {status!r}.")
        return valgt[status]
    if not har_interesse:
        if tidligere not in SITUASJON_ETTER_ARSAK:
            raise ValueError(f"Ingen situasjon uten interesse med årsak {tidligere!r}.")
        return SITUASJON_ETTER_ARSAK[tidligere]
    if status == "apen":
        return SITUASJON_PASSERT if utgatt(tidspunkt, na=na) else VENTER_PA_SVAR
    if valgt_hjelper_id is not None and status in ("hjelper_valgt", "utfort", "avbrutt"):
        return IKKE_VALGT
    if status == "avbrutt":
        return AVBRUTT
    raise ValueError(f"Ingen situasjon for status {status!r} uten valgt hjelper.")


def merker_hjelper(
    situasjon: str,
    opprettet: datetime | None,
    vesentlig_endret: datetime | None,
    *,
    tidspunkt: datetime,
    na: datetime,
    skal_gi: bool = False,
) -> tuple[str, ...]:
    """Handlingsmerkene på en rad i «Oppdrag jeg hjelper med» (FR-6, FR-18, AD-3).

    - «Oppdraget er endret etter at du meldte interesse»: situasjonen er «Venter på svar» og
      `meldt_for_endring` (story 3.2).
    - «Er jobben gjort?»: situasjonen er «Du er valgt» (Hjelper valgt) og `utgatt(tidspunkt)`
      (FR-19, story 4.1).
    - «Gi tilbakemelding»: situasjonen er «Utført» (valgt hjelper) og `skal_gi` (fra
      `skal_gi_tilbakemelding`, FR-20, story 4.2).

    «Tidspunktet er passert», «Ikke valgt», «Utført» og «Avbrutt» er situasjoner, ikke merker (FR-18).
    Teller i menyen fra story 3.5. `opprettet` er `None` for valgt hjelper uten interesse, og da er
    situasjonen aldri «Venter på svar». Detaljene kaller den uten `skal_gi`, fordi skjemaet
    selv står der (spec 4.2, mockupen key-tilbakemelding.html).
    """
    if (
        situasjon == VENTER_PA_SVAR
        and opprettet is not None
        and meldt_for_endring(opprettet, vesentlig_endret)
    ):
        return (ENDRET_ETTER_INTERESSE,)
    if situasjon == DU_ER_VALGT and utgatt(tidspunkt, na=na):
        return (ER_JOBBEN_GJORT,)
    if situasjon == UTFORT and skal_gi:
        return (GI_TILBAKEMELDING,)
    return ()


def hjelper_med(db: Session, bruker_id: int) -> list[HjelperRad]:
    """Oppdragene brukeren har meldt interesse for, er valgt hjelper på eller har gått fra, med
    én situasjon hver (FR-18, AD-3).

    `outerjoin` på brukerens egen interesse, og `interesse IS NOT NULL OR valgt_hjelper_id =
    bruker OR` en rad i `tidligere_hjelper`, så valgt hjelper uten interesse (story 3.3, seed
    «Bytte lyspære i taket») og en hjelper som er fjernet eller trakk seg (story 3.4) også er med.
    Årsaken i brukerens nyeste rad i `tidligere_hjelper` (`tidspunkt`, så `id`, høyeste først)
    kommer fra en korrelert subquery med `LIMIT 1`, så flere rader gir én rad per oppdrag. Unik
    interesse per bruker og oppdrag gir høyst én rad per oppdrag. Sortert som `lagt_ut_av`:
    tidspunkt, så når oppdraget ble lagt ut, så id, så `sorter_i_grupper` kan dele dem i
    grupper (story 3.5). `klokke.na()` leses én gang. `lenke` kommer fra `kan_apnes`, og
    `merker` fra `merker_hjelper`, med `interesse.opprettet` (`NULL` uten interesse) og
    `oppdrag.vesentlig_endret` fra samme spørring (FR-6). «Gi tilbakemelding» (story 4.2): om brukeren
    har gitt tilbakemelding, kommer fra en korrelert `EXISTS` i samme spørring, og om oppdragsgiveren
    er slettet fra én `hent_offentlige_brukere` for de utførte oppdragene der brukeren er valgt hjelper,
    så antallet spørringer er fast. En oppdragsgiver som mangler, regnes som slettet.
    """
    na = klokke.na()
    nyeste = _nyeste_arsak(bruker_id)
    rader = db.execute(
        select(
            Oppdrag.id,
            Oppdrag.tittel,
            Oppdrag.status,
            Oppdrag.tidspunkt,
            Oppdrag.oppdragsgiver_id,
            Oppdrag.valgt_hjelper_id,
            Oppdrag.vesentlig_endret,
            Interesse.id.label("interesse_id"),
            Interesse.opprettet.label("meldt"),
            nyeste.label("tidligere"),
            _har_gitt(bruker_id).label("har_gitt"),
        )
        .select_from(Oppdrag)
        .outerjoin(
            Interesse, (Interesse.oppdrag_id == Oppdrag.id) & (Interesse.bruker_id == bruker_id)
        )
        .where(
            or_(
                Interesse.id.is_not(None),
                Oppdrag.valgt_hjelper_id == bruker_id,
                nyeste.is_not(None),
            )
        )
        .order_by(Oppdrag.tidspunkt, Oppdrag.opprettet, Oppdrag.id)
    ).all()
    oppdragsgivere = hent_offentlige_brukere(
        db,
        [rad.oppdragsgiver_id for rad in rader if rad.status == "utfort" and rad.valgt_hjelper_id == bruker_id],
    )
    ut = []
    for rad in rader:
        situasjon = situasjon_hjelper(
            rad.status,
            rad.tidspunkt,
            rad.valgt_hjelper_id,
            bruker_id,
            na=na,
            har_interesse=rad.interesse_id is not None,
            tidligere=rad.tidligere,
        )
        ut.append(
            HjelperRad(
                id=rad.id,
                tittel=rad.tittel,
                status=rad.status,
                tidspunkt=rad.tidspunkt,
                situasjon=situasjon,
                lenke=kan_apnes(
                    situasjon, er_valgt_hjelper=rad.valgt_hjelper_id == bruker_id, status=rad.status
                ),
                merker=merker_hjelper(
                    situasjon,
                    rad.meldt,
                    rad.vesentlig_endret,
                    tidspunkt=rad.tidspunkt,
                    na=na,
                    skal_gi=rad.valgt_hjelper_id == bruker_id and skal_gi_tilbakemelding(
                        rad.status,
                        har_gitt=bool(rad.har_gitt),
                        motpart_slettet=rad.oppdragsgiver_id not in oppdragsgivere
                        or oppdragsgivere[rad.oppdragsgiver_id].slettet,
                    ),
                ),
            )
        )
    return ut


def antall_trenger_handling(db: Session, bruker_id: int) -> int:
    """Menykroken `(db, bruker_id) -> int`: antall oppdrag under «Trenger handling» i begge
    fanene (FR-18, NFR-11, AR-13, AD-3).

    Regnes fra `lagt_ut_av` og `hjelper_med`, ikke med en egen `COUNT`, så lista og tallet
    aldri kan vise forskjellig. Et oppdrag med flere merker telles én gang. Oppdragsgiveren
    kan ikke ha interesse i eget oppdrag eller være valgt hjelper på det, så ingen oppdrag
    står i begge fanene. Ingenting lagres om hva brukeren har sett.
    """
    lagt_ut = sum(1 for rad in lagt_ut_av(db, bruker_id) if rad.merker)
    return lagt_ut + sum(1 for rad in hjelper_med(db, bruker_id) if rad.merker)


def menytall(db: Session, bruker_id: int) -> domene.Menytall:
    """Menykroken `(db, bruker_id) -> Menytall` (NFR-11, FR-29, AD-3, AD-19, story 7.2).

    `mine_oppdrag` er `antall_trenger_handling`, uendret, og `meldinger` er
    `meldinger.antall_uleste`, med én spørring.
    """
    return domene.Menytall(
        mine_oppdrag=antall_trenger_handling(db, bruker_id),
        meldinger=meldinger.antall_uleste(db, bruker_id),
    )
