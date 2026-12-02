"""Reglene for å velge hjelper og vise telefonnummer, direkte mot servicen (story 3.3).

FR-7, FR-15, FR-16, FR-18, NFR-5, AD-2, AD-3, AD-16. `velg_hjelper` går gjennom `endre_status`
(apen → hjelper_valgt) med `valgt_hjelper_id` i samme betingede `UPDATE`, og sjekker interessen
etterpå. `kan_velges` gir hjelperen til bekreftelsessiden med 404-reglene. `telefon_for_motpart`
er eneste vei til et telefonnummer i en mal, og `situasjon_hjelper` har radene for valgt hjelper.
Hver service-kall som kan avvises etter `UPDATE`-en, kjøres i en SAVEPOINT, som ruta sin
transaksjon (AD-17), så avvisningen rulles tilbake.
"""

from __future__ import annotations

import dataclasses
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.feil import FinnesIkke, Konflikt
from app.oppdrag.models import Interesse, Oppdrag
from app.oppdrag.service import (
    KONFLIKT,
    PASSERT,
    HjelperRad,
    OppdragVisning,
    Telefonkort,
    endre_status,
    hent_for_visning,
    hjelper_med,
    kan_apnes,
    kan_velges,
    lagt_ut_av,
    situasjon_hjelper,
    telefon_for_motpart,
    telefon_visning,
    velg_hjelper,
)

T0 = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)
SLETTET = datetime(2026, 11, 20, 12, 0, tzinfo=timezone.utc)


@pytest.fixture(autouse=True)
def _klokke(sett_na) -> None:
    sett_na(T0)


def les(db: Session, oppdrag_id: int) -> Oppdrag:
    db.expire_all()
    return db.scalars(select(Oppdrag).where(Oppdrag.id == oppdrag_id)).one()


def velg(db: Session, oppdrag_id: int, eier_id: int, hjelper_id: int) -> str:
    """Som ruta: kallet i én transaksjon (SAVEPOINT i testen), som rulles tilbake ved feil."""
    with db.begin_nested():
        return velg_hjelper(db, oppdrag_id, eier_id=eier_id, hjelper_id=hjelper_id)


@pytest.fixture
def parter(lag_bruker, lag_oppdrag, lag_interesse):
    """Kari eier et åpent oppdrag i morgen. Amir og Ola har meldt interesse."""
    kari = lag_bruker(navn="Kari Nordmann", telefon="41000001")
    amir = lag_bruker(navn="Amir Haddad", telefon="41000003")
    ola = lag_bruker(navn="Ola Hansen", telefon="41000002")
    oppdrag = lag_oppdrag(oppdragsgiver=kari, tidspunkt=T0 + timedelta(days=1))
    lag_interesse(oppdrag, bruker=amir, melding="Jeg kan komme.")
    lag_interesse(oppdrag, bruker=ola)
    return kari, amir, ola, oppdrag


# ---------- endre_status med valgt_hjelper_id (AD-2) ----------


def test_endre_status_setter_valgt_hjelper_i_samme_update(db: Session, lag_oppdrag, lag_bruker) -> None:
    """FR-15, AD-2: `valgt_hjelper_id` settes sammen med status og `versjon` + 1."""
    hjelper = lag_bruker()
    oppdrag = lag_oppdrag()
    endre_status(db, oppdrag.id, fra="apen", til="hjelper_valgt", valgt_hjelper_id=hjelper.id)
    lagret = les(db, oppdrag.id)
    assert (lagret.status, lagret.valgt_hjelper_id, lagret.versjon) == ("hjelper_valgt", hjelper.id, 2)


def test_endre_status_uten_valgt_hjelper_rorer_ikke_kolonnen(db: Session, lag_oppdrag, lag_bruker) -> None:
    """FR-7: avbrudd fra Hjelper valgt beholder hjelperen, fordi kolonnen bare settes når den er gitt."""
    hjelper = lag_bruker()
    oppdrag = lag_oppdrag(status="hjelper_valgt", valgt_hjelper_id=hjelper.id)
    endre_status(db, oppdrag.id, fra="hjelper_valgt", til="avbrutt")
    assert (les(db, oppdrag.id).status, les(db, oppdrag.id).valgt_hjelper_id) == ("avbrutt", hjelper.id)


# ---------- velg_hjelper (FR-15, AD-2) ----------


def test_velg_hjelper_gir_navnet_og_beholder_interessene(db: Session, parter) -> None:
    """FR-15: status `hjelper_valgt`, `valgt_hjelper_id` = Amir, `versjon` + 1, og visningsnavnet til
    kvitteringen. Interessene til Amir og Ola står (3.4 sletter interessen når hjelperen går)."""
    kari, amir, ola, oppdrag = parter
    assert velg(db, oppdrag.id, kari.id, amir.id) == "Amir Haddad"
    lagret = les(db, oppdrag.id)
    assert (lagret.status, lagret.valgt_hjelper_id, lagret.versjon) == ("hjelper_valgt", amir.id, 2)
    assert sorted(db.scalars(select(Interesse.bruker_id).where(Interesse.oppdrag_id == oppdrag.id))) == sorted(
        [amir.id, ola.id]
    )


@pytest.mark.parametrize("hvem", ["annen", "finnes-ikke"])
def test_velg_hjelper_for_andre_enn_eieren_gir_finnesikke(db: Session, parter, lag_bruker, hvem: str) -> None:
    """FR-9, FR-15: en annen bruker og et oppdrag som ikke finnes gir `FinnesIkke`, og ingenting endres."""
    kari, amir, _, oppdrag = parter
    eier_id, oppdrag_id = (lag_bruker().id, oppdrag.id) if hvem == "annen" else (kari.id, 999_999)
    with pytest.raises(FinnesIkke):
        velg(db, oppdrag_id, eier_id, amir.id)
    lagret = les(db, oppdrag.id)
    assert (lagret.status, lagret.valgt_hjelper_id, lagret.versjon) == ("apen", None, 1)


@pytest.mark.parametrize("hjelper", ["uten-interesse", "ukjent-id", "slettet", "eier"])
def test_velg_hjelper_uten_interesse_gir_konflikt_og_rulles_tilbake(
    db: Session, parter, lag_bruker, lag_interesse, hjelper: str
) -> None:
    """FR-15, AD-2: en bruker uten interesse, en id som ikke finnes (fremmednøkkelen i `UPDATE`-en), en
    slettet bruker med interesse og eieren selv gir `Konflikt` med «Oppdraget er endret. Last siden på
    nytt.». `UPDATE`-en rulles tilbake: status Åpen, ingen hjelper og `versjon` uendret."""
    kari, _, _, oppdrag = parter
    if hjelper == "uten-interesse":
        hjelper_id = lag_bruker().id
    elif hjelper == "ukjent-id":
        hjelper_id = 999_999
    elif hjelper == "slettet":
        slettet = lag_bruker(navn=None, epost=None, telefon=None, postnummer=None, fodselsdato=None,
                             passord=None, slettet_tidspunkt=SLETTET)
        lag_interesse(oppdrag, bruker=slettet)
        hjelper_id = slettet.id
    else:
        hjelper_id = kari.id
    with pytest.raises(Konflikt) as feil:
        velg(db, oppdrag.id, kari.id, hjelper_id)
    assert (feil.value.melding, feil.value.til_url) == (KONFLIKT, f"/oppdrag/{oppdrag.id}")
    lagret = les(db, oppdrag.id)
    assert (lagret.status, lagret.valgt_hjelper_id, lagret.versjon) == ("apen", None, 1)


@pytest.mark.parametrize("hjelper", ["uten-interesse", "slettet"])
def test_konflikt_ruller_tilbake_update_uten_kallerens_tilbakerulling(
    db: Session, parter, lag_bruker, lag_interesse, hjelper: str
) -> None:
    """AD-2, AD-17: `velg_hjelper` ruller selv tilbake `UPDATE`-en ved `Konflikt`. Testen fanger
    `Konflikt` direkte, uten egen SAVEPOINT, og status er fortsatt `apen` uten hjelper (seed og senere
    services som fanger unntaket, beholder ingen halv skriving)."""
    kari, _, _, oppdrag = parter
    if hjelper == "slettet":
        slettet = lag_bruker(navn=None, epost=None, telefon=None, postnummer=None, fodselsdato=None,
                             passord=None, slettet_tidspunkt=SLETTET)
        lag_interesse(oppdrag, bruker=slettet)
        hjelper_id = slettet.id
    else:
        hjelper_id = lag_bruker().id
    with pytest.raises(Konflikt):
        velg_hjelper(db, oppdrag.id, eier_id=kari.id, hjelper_id=hjelper_id)
    db.flush()
    lagret = db.execute(
        select(Oppdrag.status, Oppdrag.valgt_hjelper_id, Oppdrag.versjon).where(Oppdrag.id == oppdrag.id)
    ).one()
    assert tuple(lagret) == ("apen", None, 1)


def test_andre_valg_gir_konflikt_og_forste_hjelper_star(db: Session, parter) -> None:
    """NFR-5, §4.0 (dobbeltklikk, to faner): Kari velger Amir og så Ola. Den andre gir `Konflikt`, og Amir
    er fortsatt valgt."""
    kari, amir, ola, oppdrag = parter
    velg(db, oppdrag.id, kari.id, amir.id)
    with pytest.raises(Konflikt) as feil:
        velg(db, oppdrag.id, kari.id, ola.id)
    assert feil.value.melding == KONFLIKT
    lagret = les(db, oppdrag.id)
    assert (lagret.status, lagret.valgt_hjelper_id, lagret.versjon) == ("hjelper_valgt", amir.id, 2)


def test_passert_tidspunkt_gir_tidspunktet_er_passert(db: Session, parter, sett_na) -> None:
    """FR-8, FR-15: på sekundet for tidspunktet gir valget «Tidspunktet er passert.» (`_avvis`), og ett
    sekund før går det."""
    kari, amir, _, oppdrag = parter
    sett_na(oppdrag.tidspunkt)
    with pytest.raises(Konflikt) as feil:
        velg(db, oppdrag.id, kari.id, amir.id)
    assert feil.value.melding == PASSERT
    assert les(db, oppdrag.id).status == "apen"
    sett_na(oppdrag.tidspunkt - timedelta(seconds=1))
    assert velg(db, oppdrag.id, kari.id, amir.id) == "Amir Haddad"


@pytest.mark.parametrize("status", ["avbrutt", "utfort"])
def test_ikke_apen_gir_konflikt(db: Session, parter, status: str) -> None:
    """FR-15: bare fra Åpen. En annen status gir `Konflikt`, og ingenting endres."""
    kari, amir, _, oppdrag = parter
    oppdrag.status = status
    db.commit()
    with pytest.raises(Konflikt):
        velg(db, oppdrag.id, kari.id, amir.id)
    assert (les(db, oppdrag.id).status, les(db, oppdrag.id).valgt_hjelper_id) == (status, None)


# ---------- kan_velges (FR-15, bekreftelsessiden) ----------


def test_kan_velges_gir_offentlig_bruker(db: Session, parter) -> None:
    """AD-16: bekreftelsessiden får `OffentligBruker`, aldri telefonen."""
    kari, amir, _, oppdrag = parter
    hjelper = kan_velges(db, oppdrag.id, eier_id=kari.id, hjelper_id=amir.id)
    assert (hjelper.id, hjelper.visningsnavn) == (amir.id, "Amir Haddad")
    assert not hasattr(hjelper, "telefon")


def test_kan_velges_404_reglene(db: Session, parter, lag_bruker, sett_na) -> None:
    """FR-9, FR-15: annen bruker, ukjent oppdrag, hjelper uten interesse og ukjent hjelper gir `FinnesIkke`.
    Et passert tidspunkt gir siden (POST-en gir «Tidspunktet er passert.»)."""
    kari, amir, _, oppdrag = parter
    for eier_id, oppdrag_id, hjelper_id in (
        (lag_bruker().id, oppdrag.id, amir.id),
        (kari.id, 999_999, amir.id),
        (kari.id, oppdrag.id, lag_bruker().id),
        (kari.id, oppdrag.id, 999_999),
        (kari.id, oppdrag.id, kari.id),
    ):
        with pytest.raises(FinnesIkke):
            kan_velges(db, oppdrag_id, eier_id=eier_id, hjelper_id=hjelper_id)
    sett_na(oppdrag.tidspunkt + timedelta(hours=1))
    assert kan_velges(db, oppdrag.id, eier_id=kari.id, hjelper_id=amir.id).id == amir.id


@pytest.mark.parametrize("status", ["hjelper_valgt", "utfort", "avbrutt"])
def test_kan_velges_ikke_apen_gir_404(db: Session, parter, status: str) -> None:
    kari, amir, _, oppdrag = parter
    oppdrag.status = status
    oppdrag.valgt_hjelper_id = amir.id if status != "avbrutt" else None
    db.commit()
    with pytest.raises(FinnesIkke):
        kan_velges(db, oppdrag.id, eier_id=kari.id, hjelper_id=amir.id)


# ---------- telefon_for_motpart og telefon_visning (FR-16, AD-16) ----------


@pytest.mark.parametrize(("nummer", "forventet"), [
    ("41000003", "410 00 003"),
    ("91234567", "912 34 567"),
    ("1234", "1234"),
    ("4100000a", "4100000a"),
])
def test_telefon_visning(nummer: str, forventet: str) -> None:
    """FR-16: åtte siffer som 3-2-3, som eksempelet «912 34 567». Annet vises som det er."""
    assert telefon_visning(nummer) == forventet


def _visning(db: Session, oppdrag_id: int, bruker_id: int) -> OppdragVisning:
    return hent_for_visning(db, oppdrag_id, bruker_id)


@pytest.mark.parametrize("status", ["hjelper_valgt", "utfort"])
def test_telefon_for_motpart_til_begge_partene(db: Session, parter, status: str) -> None:
    """FR-16: Kari får Amirs navn og nummer, og Amir får Karis. `href` er `tel:+47…`."""
    kari, amir, _, oppdrag = parter
    oppdrag.status, oppdrag.valgt_hjelper_id = status, amir.id
    db.commit()
    assert telefon_for_motpart(db, _visning(db, oppdrag.id, kari.id), kari.id) == Telefonkort(
        "Amir Haddad", "410 00 003", "tel:+4741000003"
    )
    assert telefon_for_motpart(db, _visning(db, oppdrag.id, amir.id), amir.id) == Telefonkort(
        "Kari Nordmann", "410 00 001", "tel:+4741000001"
    )


def test_telefon_for_motpart_gir_none_for_andre_apen_og_avbrutt(db: Session, parter) -> None:
    """FR-16, FR-7, FR-9: Ola (interessert, ikke valgt) får aldri et nummer. Åpen gir ingen, og Avbrutt fra
    Hjelper valgt skjuler numrene, selv om `valgt_hjelper_id` står."""
    kari, amir, ola, oppdrag = parter
    visning = _visning(db, oppdrag.id, kari.id)
    assert telefon_for_motpart(db, visning, kari.id) is None  # Åpen
    assert telefon_for_motpart(db, visning, ola.id) is None
    oppdrag.status, oppdrag.valgt_hjelper_id = "hjelper_valgt", amir.id
    db.commit()
    visning = _visning(db, oppdrag.id, kari.id)
    assert telefon_for_motpart(db, visning, ola.id) is None
    endre_status(db, oppdrag.id, fra="hjelper_valgt", til="avbrutt", oppdragsgiver_id=kari.id)
    for seer in (kari, amir):
        visning = _visning(db, oppdrag.id, seer.id)
        assert visning.valgt_hjelper_id == amir.id
        assert telefon_for_motpart(db, visning, seer.id) is None


def test_telefon_for_motpart_slettet_motpart_gir_none(db: Session, parter) -> None:
    """FR-16, AD-8 (EXPERIENCE § phone-box): aldri for slettet bruker. Amir slettes, og Kari får ingen
    telefonboks. Amir får fortsatt Karis nummer."""
    kari, amir, _, oppdrag = parter
    oppdrag.status, oppdrag.valgt_hjelper_id = "hjelper_valgt", amir.id
    amir.slettet_tidspunkt = SLETTET
    db.commit()
    assert telefon_for_motpart(db, _visning(db, oppdrag.id, kari.id), kari.id) is None
    assert telefon_for_motpart(db, _visning(db, oppdrag.id, amir.id), amir.id) is not None


def test_telefon_for_motpart_uten_nummer_gir_none(db: Session, parter) -> None:
    kari, amir, _, oppdrag = parter
    oppdrag.status, oppdrag.valgt_hjelper_id = "hjelper_valgt", amir.id
    amir.telefon = None
    db.commit()
    assert telefon_for_motpart(db, _visning(db, oppdrag.id, kari.id), kari.id) is None


def test_telefonkort_har_bare_navn_nummer_og_href() -> None:
    """AD-16: malen får bare `Telefonkort`, aldri et brukerobjekt."""
    assert [f.name for f in dataclasses.fields(Telefonkort)] == ["navn", "nummer", "href"]


# ---------- situasjon_hjelper og hjelper_med for valgt hjelper (FR-18, AD-3) ----------


@pytest.mark.parametrize(
    ("status", "tidspunkt", "forventet"),
    [
        ("hjelper_valgt", T0 + timedelta(days=1), "Du er valgt"),
        ("hjelper_valgt", T0 - timedelta(days=1), "Du er valgt"),
        ("utfort", T0 - timedelta(days=1), "Utført"),
        ("utfort", T0 + timedelta(days=1), "Utført"),
        ("avbrutt", T0 + timedelta(days=1), "Avbrutt"),
        ("avbrutt", T0 - timedelta(days=1), "Avbrutt"),
    ],
)
def test_situasjon_for_valgt_hjelper(status: str, tidspunkt: datetime, forventet: str) -> None:
    """FR-18: de tre radene for valgt hjelper, med klokka på begge sider av tidspunktet."""
    assert situasjon_hjelper(status, tidspunkt, 7, 7, na=T0) == forventet


def test_situasjon_for_valgt_hjelper_skifter_ikke_ved_tidspunktet() -> None:
    """AD-3: «Du er valgt» står både ett sekund før og på sekundet (merket «Er jobben gjort?» er Epic 4)."""
    assert situasjon_hjelper("hjelper_valgt", T0, 7, 7, na=T0 - timedelta(seconds=1)) == "Du er valgt"
    assert situasjon_hjelper("hjelper_valgt", T0, 7, 7, na=T0) == "Du er valgt"


@pytest.mark.parametrize(
    ("situasjon", "valgt", "forventet"),
    [
        ("Venter på svar", False, True),
        ("Tidspunktet er passert", False, True),
        ("Ikke valgt", False, False),
        ("Avbrutt", False, False),
        ("Du er valgt", True, True),
        ("Utført", True, True),
        ("Avbrutt", True, True),
    ],
)
def test_kan_apnes(situasjon: str, valgt: bool, forventet: bool) -> None:
    """FR-9, FR-18, FR-7: valgt hjelper kan alltid åpne oppdraget; «Ikke valgt» og «Avbrutt» uten valgt
    hjelper viser bare tittel og status."""
    assert kan_apnes(situasjon, er_valgt_hjelper=valgt) is forventet


def test_hjelper_med_tar_med_valgt_hjelper_uten_interesse(
    db: Session, lag_oppdrag, lag_interesse, lag_bruker
) -> None:
    """FR-18: valgt hjelper med og uten interesse (seed «Bytte lyspære i taket»), én rad per oppdrag,
    lenke for «Du er valgt», «Utført» og «Avbrutt», og bare statusmerket synes for «Utført» og
    «Avbrutt». «Ikke valgt» står fortsatt uten lenke, og andres oppdrag er ikke med."""
    jonas, sofie = lag_bruker(), lag_bruker()
    valgt = lag_oppdrag(tittel="Valgt", status="hjelper_valgt", valgt_hjelper_id=jonas.id,
                        tidspunkt=T0 + timedelta(days=2))
    lag_interesse(valgt, bruker=jonas)
    lag_interesse(valgt, bruker=sofie)
    utfort = lag_oppdrag(tittel="Utført uten interesse", status="utfort", valgt_hjelper_id=jonas.id,
                         tidspunkt=T0 - timedelta(days=5))
    avbrutt = lag_oppdrag(tittel="Avbrutt", status="avbrutt", valgt_hjelper_id=jonas.id,
                          tidspunkt=T0 + timedelta(days=4))
    lag_interesse(avbrutt, bruker=jonas)
    lag_oppdrag(tittel="Andres", status="hjelper_valgt", valgt_hjelper_id=lag_bruker().id)
    rader = hjelper_med(db, jonas.id)
    assert all(isinstance(r, HjelperRad) for r in rader)
    assert [(r.tittel, r.situasjon, r.lenke, r.situasjon_synlig, r.merker) for r in rader] == [
        ("Utført uten interesse", "Utført", True, False, ("Gi tilbakemelding",)),
        ("Valgt", "Du er valgt", True, True, ()),
        ("Avbrutt", "Avbrutt", True, False, ()),
    ]
    assert [r.id for r in rader] == [utfort.id, valgt.id, avbrutt.id]
    assert [(r.tittel, r.situasjon, r.lenke) for r in hjelper_med(db, sofie.id)] == [
        ("Valgt", "Ikke valgt", False),
    ]


def test_lagt_ut_av_har_hjelperen_ved_hjelper_valgt_og_utfort(db: Session, lag_oppdrag, lag_bruker) -> None:
    """FR-18: `OppdragRad.hjelper` er visningsnavnet ved Hjelper valgt og Utført, og `None` ved Åpen og
    Avbrutt (også når `valgt_hjelper_id` står etter avbrudd). En slettet hjelper heter «Slettet bruker»."""
    kari = lag_bruker()
    jonas = lag_bruker(navn="Jonas Dahl")
    slettet = lag_bruker(navn=None, epost=None, telefon=None, postnummer=None, fodselsdato=None,
                         passord=None, slettet_tidspunkt=SLETTET)
    lag_oppdrag(oppdragsgiver=kari, tittel="Åpen", tidspunkt=T0 + timedelta(days=1))
    lag_oppdrag(oppdragsgiver=kari, tittel="Valgt", status="hjelper_valgt", valgt_hjelper_id=jonas.id,
                tidspunkt=T0 + timedelta(days=2))
    lag_oppdrag(oppdragsgiver=kari, tittel="Utført", status="utfort", valgt_hjelper_id=slettet.id,
                tidspunkt=T0 + timedelta(days=3))
    lag_oppdrag(oppdragsgiver=kari, tittel="Avbrutt", status="avbrutt", valgt_hjelper_id=jonas.id,
                tidspunkt=T0 + timedelta(days=4))
    assert [(r.tittel, r.hjelper, r.antall_interesserte) for r in lagt_ut_av(db, kari.id)] == [
        ("Åpen", None, 0),
        ("Valgt", "Jonas Dahl", None),
        ("Utført", "Slettet bruker", None),
        ("Avbrutt", None, None),
    ]
