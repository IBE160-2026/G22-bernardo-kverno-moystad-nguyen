"""Regler for samtaler og meldinger (FR-28, FR-29, FR-4, FR-9, AD-19, story 7.1 og 7.2).

- `finn_eller_lag_samtale`: én samtale per oppdrag og hjelper (`uq_samtale_oppdrag_id_hjelper_id`).
  `service.meld_interesse` kaller den i samme transaksjon som interessen, så samtalen finnes fra første
  «Meld interesse» og gjenbrukes når interessen meldes på nytt. Ingen andre lager samtaler, så ingen kan
  starte en samtale med en som ikke har meldt interesse.
- `samtale_for(db, samtale_id, seer_id)`: samtalen bare til de to partene, oppdragsgiveren og hjelperen.
  Alle andre, også andre interesserte på samme oppdrag, får `FinnesIkke`, samme 404 som for en samtale
  som ikke finnes.
- `kan_skrive(db, samtale)`: om det kan skrives, og ellers grunnen, beregnet ved lesing (AD-3, AD-19).
  Avbrutt gir «avbrutt». Valgt hjelper ved Hjelper valgt og Utført kan skrive, og det kan en interessert
  ved Åpen, også etter tidspunktet. Ellers gir en rad i `tidligere_hjelper` «ikke lenger hjelper», status
  Hjelper valgt eller Utført «annen hjelper valgt», og resten «trukket». `grunntekst` gir teksten til
  hjelperen og til oppdragsgiveren, ordrett fra EXPERIENCE.md § Voice and Tone.
- `send_melding`: tilgang (404) og `kan_skrive` (`Konflikt`) går foran feltreglene (422), som i
  `meld_interesse`, og alt sjekkes i samme transaksjon som innsettingen. Meldingen er 1–1000 tegn etter
  `domene.normaliser_tekst`. En `skjema_id` som finnes fra før, gir `Duplikat` til samtalen. Meldingen
  øker ikke `oppdrag.versjon`, så bildet beholder URL-en (AD-19). I SQLite starter transaksjonen med
  `BEGIN IMMEDIATE`. I Postgres låses oppdragsraden med `FOR UPDATE` før sjekken.
- Lest-status (story 7.2, AD-19): `samtale.giver_lest_til` og `samtale.hjelper_lest_til` er id-en til
  siste melding parten har sett (NULL betyr at ingenting er lest). En melding er ulest for mottakeren
  når den er fra motparten og id-en er større enn `COALESCE(<mottakers>_lest_til, 0)`. Id brukes i
  stedet for tidspunkt, så to meldinger i samme sekund gir riktig tall. Egne meldinger er aldri
  uleste, fordi vilkåret bare teller meldinger fra motparten. Bare GET av samtalen endrer lest-status:
  `marker_lest` flytter seerens kolonne til nyeste melding, aldri nedover, og gir den gamle verdien, så
  meldingene over den får «Ny». `send_melding` og `legg_inn_forste_melding` endrer den ikke, så en
  melding fra motparten som kom mens siden var åpen, er fortsatt ulest og får «Ny» ved neste GET. `antall_uleste` gir menytallet med én
  spørring. Lest-status er det eneste appen lagrer om hva brukeren har sett.
- `meldinger_i`: meldingene eldste først, med «Du» eller fullt navn, og `er_ny` for motpartens
  meldinger over `ny_etter`.
- `samtaler_for(db, bruker_id)`: radene i «Meldinger», samtaler med uleste først, og innenfor hver
  gruppe nyeste melding først, og en samtale uten meldinger etter når den ble opprettet. Siste
  melding kuttes ved 120 tegn. Miniatyren er med bare når oppdraget har bilde og brukeren har innsyn
  i detaljene etter FR-9, med samme regel som `service.hent_for_visning`.
- `samtale_id_for` og `samtalelenker`: lenkene «Skriv til …» og «Se samtalen med …» i detaljene.
- `slett_samtaler_for(db, bruker_id)` (FR-4): alle samtaler der brukeren er part, med alle meldingene,
  også motpartens. `slett_samtaler_for_oppdrag` sletter samtalene til oppdrag som slettes.

Meldingstekst logges aldri. Modulen importerer ikke `service.py` på modulnivå, fordi `service.py`
importerer denne (`bildeversjon` importeres lokalt). Funksjonene her committer aldri (AD-17).
"""

from __future__ import annotations

import secrets
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import Select, and_, case, delete, func, or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core import domene, klokke
from app.core.db import laas_gir_konflikt
from app.core.feil import Duplikat, FinnesIkke, Konflikt, RegelBrudd
from app.core.kvittering import FEILMELDINGER
from app.identity.service import SLETTET_BRUKER, hent_offentlige_brukere
from app.oppdrag.models import (
    MELDINGSTEKST_MAKS,
    Interesse,
    Melding,
    Oppdrag,
    Oppdragsbilde,
    Samtale,
    TidligereHjelper,
)

# Feiltekstene ved feltet, ordrett fra EXPERIENCE.md § Voice and Tone (FR-28).
SKRIV_EN_MELDING = "Skriv en melding."
KONFLIKT = FEILMELDINGER["konflikt"]
# Starten av siste melding i «Meldinger» kuttes ved så mange tegn (EXPERIENCE.md § Samtaler).
SISTE_MAKS = 120
INGEN_MELDINGER = "Ingen meldinger ennå."
DU = "Du"

# Grunnene til at det ikke kan skrives (AD-19).
AVBRUTT = "avbrutt"
IKKE_LENGER_HJELPER = "ikke_lenger_hjelper"
ANNEN_HJELPER = "annen_hjelper"
TRUKKET = "trukket"

SKRIVBAR_MED_VALGT = frozenset({"hjelper_valgt", "utfort"})


def melding_for_lang(antall: int) -> str:
    """«Teksten kan ha høyst 1000 tegn. Nå har den N.» (FR-28)."""
    return f"Teksten kan ha høyst {MELDINGSTEKST_MAKS} tegn. Nå har den {antall}."


def samtale_url(samtale_id: int) -> str:
    """Stien til samtalen, lik `app.url_path_for("oppdrag.samtale", samtale_id=...)`."""
    return f"/meldinger/{samtale_id}"


def ny_skjema_id() -> str:
    """Engangsnøkkelen i skrivefeltet (AD-2). 22 tegn fra `[A-Za-z0-9_-]`."""
    return secrets.token_urlsafe(16)


@dataclass(frozen=True)
class SamtaleInfo:
    """Det rutene og malene får vite om en samtale. Ingen personfelt (AD-16).

    `er_hjelper` sier om seeren er hjelperen (ellers oppdragsgiveren), og `motpart_id` er den andre.
    """

    id: int
    oppdrag_id: int
    hjelper_id: int
    oppdragsgiver_id: int
    tittel: str
    status: str
    valgt_hjelper_id: int | None
    seer_id: int

    @property
    def er_hjelper(self) -> bool:
        return self.seer_id == self.hjelper_id

    @property
    def motpart_id(self) -> int:
        return self.oppdragsgiver_id if self.er_hjelper else self.hjelper_id

    @property
    def har_innsyn(self) -> bool:
        """Om seeren ser detaljene til oppdraget, med regelen i `service.hent_for_visning` (FR-9)."""
        return har_innsyn(self.status, self.seer_id, self.oppdragsgiver_id, self.valgt_hjelper_id)


def har_innsyn(status: str, seer_id: int, oppdragsgiver_id: int, valgt_hjelper_id: int | None) -> bool:
    """Åpent, eller seeren er oppdragsgiveren eller valgt hjelper (FR-9, som `hent_for_visning`)."""
    return status == "apen" or seer_id in (oppdragsgiver_id, valgt_hjelper_id)


def finn_eller_lag_samtale(db: Session, oppdrag_id: int, hjelper_id: int) -> int:
    """Id-en til samtalen mellom oppdragsgiveren og hjelperen, som lages når den mangler (AD-19).

    Innsettingen kjører i `begin_nested()`. En samtale som noen andre satte inn samtidig, bryter
    unik-constrainten, og da brukes den. Kalleren sjekker at hjelperen har meldt interesse.
    """
    funnet = samtale_id_for(db, oppdrag_id, hjelper_id)
    if funnet is not None:
        return funnet
    try:
        with db.begin_nested():
            samtale = Samtale(oppdrag_id=oppdrag_id, hjelper_id=hjelper_id, opprettet=klokke.na())
            db.add(samtale)
            db.flush()
            return samtale.id
    except IntegrityError:
        funnet = samtale_id_for(db, oppdrag_id, hjelper_id)
        if funnet is None:
            raise
        return funnet


def samtale_id_for(db: Session, oppdrag_id: int, hjelper_id: int) -> int | None:
    """Id-en til samtalen om oppdraget med hjelperen, eller `None`."""
    return db.scalar(
        select(Samtale.id).where(Samtale.oppdrag_id == oppdrag_id, Samtale.hjelper_id == hjelper_id)
    )


def _samtale_sporring() -> Select:
    return select(
        Samtale.id,
        Samtale.oppdrag_id,
        Samtale.hjelper_id,
        Oppdrag.oppdragsgiver_id,
        Oppdrag.tittel,
        Oppdrag.status,
        Oppdrag.valgt_hjelper_id,
    ).join(Oppdrag, Oppdrag.id == Samtale.oppdrag_id)


def samtale_for(db: Session, samtale_id: int, seer_id: int) -> SamtaleInfo:
    """Samtalen, bare til oppdragsgiveren og hjelperen. Alle andre får `FinnesIkke` (404, FR-28)."""
    rad = db.execute(_samtale_sporring().where(Samtale.id == samtale_id)).first()
    if rad is None or seer_id not in (rad.oppdragsgiver_id, rad.hjelper_id):
        raise FinnesIkke
    return SamtaleInfo(
        id=rad.id,
        oppdrag_id=rad.oppdrag_id,
        hjelper_id=rad.hjelper_id,
        oppdragsgiver_id=rad.oppdragsgiver_id,
        tittel=rad.tittel,
        status=rad.status,
        valgt_hjelper_id=rad.valgt_hjelper_id,
        seer_id=seer_id,
    )


def _har_interesse(db: Session, oppdrag_id: int, bruker_id: int) -> bool:
    return (
        db.scalar(select(Interesse.id).where(Interesse.oppdrag_id == oppdrag_id, Interesse.bruker_id == bruker_id))
        is not None
    )


def _har_gatt(db: Session, oppdrag_id: int, bruker_id: int) -> bool:
    return (
        db.scalar(
            select(TidligereHjelper.id)
            .where(TidligereHjelper.oppdrag_id == oppdrag_id, TidligereHjelper.bruker_id == bruker_id)
            .limit(1)
        )
        is not None
    )


def kan_skrive(db: Session, samtale: SamtaleInfo) -> tuple[bool, str | None]:
    """`(True, None)` når det kan skrives, ellers `(False, grunn)` (FR-28, AD-19).

    Gjelder både visningen og `send_melding`. Rekkefølgen er beslutningen i spec 7.1.
    """
    if samtale.status == "avbrutt":
        return False, AVBRUTT
    if samtale.valgt_hjelper_id == samtale.hjelper_id and samtale.status in SKRIVBAR_MED_VALGT:
        return True, None
    if samtale.status == "apen" and _har_interesse(db, samtale.oppdrag_id, samtale.hjelper_id):
        return True, None
    if _har_gatt(db, samtale.oppdrag_id, samtale.hjelper_id):
        return False, IKKE_LENGER_HJELPER
    if samtale.status in SKRIVBAR_MED_VALGT:
        return False, ANNEN_HJELPER
    return False, TRUKKET


def grunntekst(grunn: str, *, er_hjelper: bool, motpart: str) -> str:
    """Teksten i stedet for skrivefeltet (EXPERIENCE.md § Voice and Tone, FR-28).

    `motpart` er det fulle navnet til den andre parten: oppdragsgiveren for hjelperen og hjelperen
    for oppdragsgiveren.
    """
    if grunn == AVBRUTT:
        return "Oppdraget er avbrutt."
    if er_hjelper:
        tekster = {
            TRUKKET: "Du har trukket interessen. Meld interesse igjen for å skrive.",
            ANNEN_HJELPER: f"{motpart} valgte en annen hjelper.",
            IKKE_LENGER_HJELPER: "Du er ikke lenger hjelper på dette oppdraget.",
        }
    else:
        tekster = {
            TRUKKET: f"{motpart} har trukket interessen.",
            ANNEN_HJELPER: "Du valgte en annen hjelper.",
            IKKE_LENGER_HJELPER: f"{motpart} er ikke lenger hjelper på oppdraget.",
        }
    try:
        return tekster[grunn]
    except KeyError:
        raise ValueError(f"Ukjent grunn: {grunn!r}") from None


def send_melding(
    db: Session, samtale_id: int, *, avsender_id: int, tekst: str | None, skjema_id: str
) -> int:
    """Lagrer en melding og gir id-en (FR-28, NFR-5, AD-2, AD-19).

    1. Oppdragsraden låses i Postgres (`FOR UPDATE`, ingen endring). I SQLite holder `BEGIN IMMEDIATE`
       låsen.
    2. `samtale_for`: bare partene, ellers `FinnesIkke`. `kan_skrive` sjekkes i samme transaksjon som
       innsettingen. Kan det ikke skrives, gir det `Konflikt` med «Oppdraget er endret.
       Last siden på nytt.» til samtalen, og ingenting lagres.
    3. Tom tekst eller over 1000 tegn etter `normaliser_tekst` gir `RegelBrudd` ved feltet `tekst`.
    4. Innsettingen kjører i `begin_nested()`. En `skjema_id` som finnes fra før (dobbel innsending),
       gir `Duplikat` til samtalen.
    Lest-status endres ikke (FR-29, story 7.2): egne meldinger telles aldri som uleste, og en melding
    fra motparten som kom før denne, er fortsatt ulest til samtalen åpnes på nytt.
    «database is locked» i SQLite gir `Konflikt`. Meldingen øker ikke `oppdrag.versjon`.
    """
    url = samtale_url(samtale_id)
    normalisert = domene.normaliser_tekst(tekst)
    with laas_gir_konflikt(KONFLIKT, url):
        # Låsen først, så lesingene etter den ser en statusendring som ble committet mens vi ventet.
        db.execute(
            select(Oppdrag.id)
            .where(Oppdrag.id == select(Samtale.oppdrag_id).where(Samtale.id == samtale_id).scalar_subquery())
            .with_for_update()
        )
        samtale = samtale_for(db, samtale_id, avsender_id)
        kan, _grunn = kan_skrive(db, samtale)
        if not kan:
            raise Konflikt(KONFLIKT, url)
        if not normalisert:
            raise RegelBrudd([("tekst", SKRIV_EN_MELDING)])
        if len(normalisert) > MELDINGSTEKST_MAKS:
            raise RegelBrudd([("tekst", melding_for_lang(len(normalisert)))])
        melding = Melding(
            samtale_id=samtale.id,
            avsender_id=avsender_id,
            tekst=normalisert,
            opprettet=klokke.na(),
            skjema_id=skjema_id,
        )
        try:
            with db.begin_nested():
                db.add(melding)
                db.flush()
        except IntegrityError:
            if db.scalar(select(Melding.id).where(Melding.skjema_id == skjema_id)) is None:
                raise
            raise Duplikat(f"{url}?fokus=ny") from None
    return melding.id


def legg_inn_forste_melding(db: Session, samtale_id: int, avsender_id: int, tekst: str, na: datetime) -> None:
    """Meldingen fra «Meld interesse» som første melding fra hjelperen, uten `skjema_id` (AD-19).

    Lest-status endres ikke. Meldingen er egen for hjelperen og telles derfor aldri som ulest for hen
    (story 7.2).
    """
    db.add(Melding(samtale_id=samtale_id, avsender_id=avsender_id, tekst=tekst, opprettet=na, skjema_id=None))
    db.flush()


# ---------- lest-status (FR-29, AD-19, story 7.2) ----------


def _lest_kolonne(er_hjelper: bool):
    return Samtale.hjelper_lest_til if er_hjelper else Samtale.giver_lest_til


def _flytt_lest_til(db: Session, samtale_id: int, *, er_hjelper: bool, melding_id: int) -> None:
    """Setter partens `*_lest_til` til `melding_id` når den er høyere. Verdien synker aldri."""
    kolonne = _lest_kolonne(er_hjelper)
    db.execute(
        update(Samtale)
        .where(Samtale.id == samtale_id, or_(kolonne.is_(None), kolonne < melding_id))
        .values({kolonne.key: melding_id})
    )


def marker_lest(db: Session, samtale_id: int, seer_id: int) -> int:
    """Markerer samtalen som lest for seeren og gir den gamle verdien (NULL gir 0) (FR-29, AD-19).

    `samtale_for` kjører før skrivingen, så andre enn partene får `FinnesIkke` og ingenting endres.
    Seerens `*_lest_til` settes til høyeste melding-id i samtalen når den er høyere enn i dag, så
    verdien aldri synker. Meldinger fra motparten med id over den gamle verdien får «Ny» i visningen.
    Kalles bare fra GET av samtalen, i en egen `with db.begin():` før siden rendres.
    """
    samtale = samtale_for(db, samtale_id, seer_id)
    kolonne = _lest_kolonne(samtale.er_hjelper)
    gammel = db.scalar(select(kolonne).where(Samtale.id == samtale.id)) or 0
    nyeste = db.scalar(select(func.max(Melding.id)).where(Melding.samtale_id == samtale.id))
    if nyeste is not None and nyeste > gammel:
        _flytt_lest_til(db, samtale.id, er_hjelper=samtale.er_hjelper, melding_id=nyeste)
    return gammel


def _uleste_vilkar(bruker_id: int):
    """Vilkåret for at en melding er ulest for brukeren, over `Melding` ⋈ `Samtale` ⋈ `Oppdrag`.

    Meldingen er fra motparten, og id-en er over brukerens `*_lest_til` i rollen hen har i samtalen.
    """
    som_hjelper = and_(
        Samtale.hjelper_id == bruker_id,
        Melding.id > func.coalesce(Samtale.hjelper_lest_til, 0),
    )
    som_giver = and_(
        Oppdrag.oppdragsgiver_id == bruker_id,
        Melding.id > func.coalesce(Samtale.giver_lest_til, 0),
    )
    return and_(Melding.avsender_id != bruker_id, or_(som_hjelper, som_giver))


def antall_uleste(db: Session, bruker_id: int) -> int:
    """Uleste meldinger fra motparter i alle samtalene til brukeren, med én `COUNT` (FR-29, AD-19).

    Tallet ved «Meldinger» i menyen og linja «Du har 2 uleste meldinger.».
    """
    return (
        db.scalar(
            select(func.count(Melding.id))
            .select_from(Melding)
            .join(Samtale, Samtale.id == Melding.samtale_id)
            .join(Oppdrag, Oppdrag.id == Samtale.oppdrag_id)
            .where(_uleste_vilkar(bruker_id))
        )
        or 0
    )


@dataclass(frozen=True)
class MeldingVisning:
    """En melding i samtalen (FR-28). `avsender` er «Du» eller det fulle navnet.

    `er_ny` gir «Ny» ved motpartens meldinger som var uleste da samtalen ble åpnet (FR-29, story 7.2).
    """

    id: int
    avsender: str
    er_egen: bool
    tekst: str
    opprettet: datetime
    er_ny: bool = False


def _navn(brukere: dict, bruker_id: int) -> str:
    bruker = brukere.get(bruker_id)
    return bruker.visningsnavn if bruker is not None else SLETTET_BRUKER


def meldinger_i(db: Session, samtale: SamtaleInfo, ny_etter: int | None = None) -> list[MeldingVisning]:
    """Meldingene i samtalen, eldste først (FR-28). Kalleren har fått samtalen fra `samtale_for`.

    `ny_etter` er seerens gamle `*_lest_til` fra `marker_lest`: motpartens meldinger med id over den
    får `er_ny` (FR-29). `None` gir ingen «Ny», og det er bare 422-visningen som gir `None`.
    """
    rader = db.execute(
        select(Melding.id, Melding.avsender_id, Melding.tekst, Melding.opprettet)
        .where(Melding.samtale_id == samtale.id)
        .order_by(Melding.opprettet, Melding.id)
    ).all()
    brukere = hent_offentlige_brukere(db, {samtale.oppdragsgiver_id, samtale.hjelper_id})
    return [
        MeldingVisning(
            id=rad.id,
            avsender=DU if rad.avsender_id == samtale.seer_id else _navn(brukere, rad.avsender_id),
            er_egen=rad.avsender_id == samtale.seer_id,
            tekst=rad.tekst,
            opprettet=rad.opprettet,
            er_ny=ny_etter is not None and rad.avsender_id != samtale.seer_id and rad.id > ny_etter,
        )
        for rad in rader
    ]


def kort_tekst(tekst: str) -> str:
    """Starten av en melding på én linje: mellomrom og linjeskift slås sammen, og over 120 tegn
    kuttes den med «…» (EXPERIENCE.md § Samtaler)."""
    linje = " ".join(tekst.split())
    return linje if len(linje) <= SISTE_MAKS else linje[:SISTE_MAKS].rstrip() + "…"


@dataclass(frozen=True)
class SamtaleRad:
    """En `samtale-rad` i «Meldinger» (FR-29, AD-16).

    `siste` er «Du: …», starten av motpartens melding eller «Ingen meldinger ennå.». `tidspunkt` er
    når siste melding ble sendt, eller når samtalen ble opprettet. `bildeversjon` er `?v=` til
    miniatyren, og `None` uten bilde eller uten innsyn (FR-9, FR-27). `uleste` er antall uleste
    meldinger fra motparten (story 7.2).
    """

    id: int
    oppdrag_id: int
    tittel: str
    motpart: str
    siste: str
    tidspunkt: datetime
    bildeversjon: str | None
    uleste: int = 0


def samtaler_for(db: Session, bruker_id: int) -> list[SamtaleRad]:
    """Alle samtaler der brukeren er oppdragsgiver eller hjelper (FR-29).

    Samtaler med uleste først (story 7.2). Innenfor hver gruppe nyeste melding først, og en samtale
    uten meldinger etter når den ble opprettet. Tre spørringer uansett antall: samtalene med siste
    melding, antall uleste og bildet, og navnene.
    """
    from app.oppdrag.service import bildeversjon  # lokalt: service importerer denne modulen

    # Siste melding med samme rekkefølge som `meldinger_i` (`opprettet`, så `id`), som korrelert
    # delspørring, så forhåndsvisningen er meldingen nederst i samtalen.
    siste = Melding.__table__.alias("siste")
    siste_id = (
        select(Melding.id)
        .where(Melding.samtale_id == Samtale.id)
        .order_by(Melding.opprettet.desc(), Melding.id.desc())
        .limit(1)
        .correlate(Samtale)
        .scalar_subquery()
    )
    # Uleste fra motparten i samtalen, som korrelert delspørring med vilkåret i `antall_uleste`.
    lest_til = case(
        (Samtale.hjelper_id == bruker_id, func.coalesce(Samtale.hjelper_lest_til, 0)),
        else_=func.coalesce(Samtale.giver_lest_til, 0),
    )
    uleste = (
        select(func.count(Melding.id))
        .where(Melding.samtale_id == Samtale.id, Melding.avsender_id != bruker_id, Melding.id > lest_til)
        .correlate(Samtale)
        .scalar_subquery()
    )
    har_uleste = case((uleste > 0, 1), else_=0)
    sortering = func.coalesce(siste.c.opprettet, Samtale.opprettet)
    rader = db.execute(
        select(
            Samtale.id,
            Samtale.oppdrag_id,
            Samtale.hjelper_id,
            Samtale.opprettet,
            Oppdrag.oppdragsgiver_id,
            Oppdrag.tittel,
            Oppdrag.status,
            Oppdrag.valgt_hjelper_id,
            Oppdrag.versjon,
            Oppdragsbilde.oppdrag_id.label("bilde_id"),
            Oppdragsbilde.opprettet.label("bilde_opprettet"),
            siste.c.avsender_id.label("siste_avsender"),
            siste.c.tekst.label("siste_tekst"),
            siste.c.opprettet.label("siste_opprettet"),
            uleste.label("uleste"),
        )
        .join(Oppdrag, Oppdrag.id == Samtale.oppdrag_id)
        .outerjoin(Oppdragsbilde, Oppdragsbilde.oppdrag_id == Oppdrag.id)
        .outerjoin(siste, siste.c.id == siste_id)
        .where(or_(Samtale.hjelper_id == bruker_id, Oppdrag.oppdragsgiver_id == bruker_id))
        .order_by(har_uleste.desc(), sortering.desc(), Samtale.id.desc())
    ).all()
    if not rader:
        return []
    motparter = {rad.oppdragsgiver_id if rad.hjelper_id == bruker_id else rad.hjelper_id for rad in rader}
    brukere = hent_offentlige_brukere(db, motparter)
    resultat = []
    for rad in rader:
        motpart_id = rad.oppdragsgiver_id if rad.hjelper_id == bruker_id else rad.hjelper_id
        if rad.siste_tekst is None:
            siste_tekst = INGEN_MELDINGER
        elif rad.siste_avsender == bruker_id:
            siste_tekst = f"{DU}: {kort_tekst(rad.siste_tekst)}"
        else:
            siste_tekst = kort_tekst(rad.siste_tekst)
        innsyn = har_innsyn(rad.status, bruker_id, rad.oppdragsgiver_id, rad.valgt_hjelper_id)
        resultat.append(
            SamtaleRad(
                id=rad.id,
                oppdrag_id=rad.oppdrag_id,
                tittel=rad.tittel,
                motpart=_navn(brukere, motpart_id),
                siste=siste_tekst,
                tidspunkt=rad.siste_opprettet or rad.opprettet,
                bildeversjon=bildeversjon(rad.versjon, rad.bilde_opprettet)
                if rad.bilde_id is not None and innsyn
                else None,
                uleste=rad.uleste or 0,
            )
        )
    return resultat


@dataclass(frozen=True)
class Samtalelenke:
    """Lenken til en samtale i detaljene: «Skriv til …» eller «Se samtalen med …» (FR-28)."""

    samtale_id: int
    kan_skrive: bool


def samtalelenker(db: Session, oppdrag_id: int, seer_id: int) -> dict[int, Samtalelenke]:
    """Lenkene i detaljene, med hjelperens id som nøkkel (FR-28).

    Oppdragsgiveren får alle samtalene om oppdraget, og alle andre bare sin egen. Uten samtale står
    ingen lenke.
    """
    rader = db.execute(
        _samtale_sporring().where(
            Samtale.oppdrag_id == oppdrag_id,
            or_(Oppdrag.oppdragsgiver_id == seer_id, Samtale.hjelper_id == seer_id),
        )
    ).all()
    lenker = {}
    for rad in rader:
        samtale = SamtaleInfo(
            id=rad.id,
            oppdrag_id=rad.oppdrag_id,
            hjelper_id=rad.hjelper_id,
            oppdragsgiver_id=rad.oppdragsgiver_id,
            tittel=rad.tittel,
            status=rad.status,
            valgt_hjelper_id=rad.valgt_hjelper_id,
            seer_id=seer_id,
        )
        lenker[rad.hjelper_id] = Samtalelenke(samtale_id=rad.id, kan_skrive=kan_skrive(db, samtale)[0])
    return lenker


def slett_samtaler_for_oppdrag(db: Session, oppdrag_ider: Iterable[int] | Select) -> None:
    """Sletter samtalene til oppdragene, meldingene først (AD-2). Før oppdragene slettes."""
    ider = oppdrag_ider if isinstance(oppdrag_ider, Select) else list(oppdrag_ider)
    samtaler = select(Samtale.id).where(Samtale.oppdrag_id.in_(ider))
    db.execute(delete(Melding).where(Melding.samtale_id.in_(samtaler)))
    db.execute(delete(Samtale).where(Samtale.oppdrag_id.in_(ider)))


def slett_samtaler_for(db: Session, bruker_id: int) -> None:
    """Sletter alle samtaler der brukeren er part, med alle meldingene, også motpartens (FR-4).

    `service.behandle_slettet_konto` kaller den før resten av tabellen i FR-4.
    """
    ider = db.scalars(
        select(Samtale.id)
        .join(Oppdrag, Oppdrag.id == Samtale.oppdrag_id)
        .where(or_(Samtale.hjelper_id == bruker_id, Oppdrag.oppdragsgiver_id == bruker_id))
    ).all()
    if not ider:
        return
    db.execute(delete(Melding).where(Melding.samtale_id.in_(ider)))
    db.execute(delete(Samtale).where(Samtale.id.in_(ider)))
