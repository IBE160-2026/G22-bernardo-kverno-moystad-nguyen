"""Reglene for interesse direkte mot servicen (story 3.1).

FR-8, FR-9, FR-12, FR-13, FR-18, NFR-5, AD-2, AD-3, AD-10, AD-16. `meld_interesse` og
`trekk_interesse` starter med en betinget `UPDATE` av `versjon`, og `_avvis` skiller
`FinnesIkke`, «Tidspunktet er passert.» og `Konflikt` når den endrer 0 rader.
`interessevalg` og `situasjon_hjelper` er rene funksjoner, testet med klokka på begge
sider av tidspunktet.
"""

from __future__ import annotations

import dataclasses
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.feil import FinnesIkke, Konflikt, RegelBrudd
from app.oppdrag.models import Interesse, Oppdrag
from app.oppdrag.service import (
    KONFLIKT,
    PASSERT,
    HjelperRad,
    OppdragVisning,
    _avvis,
    detaljer_url,
    har_interesse,
    hjelper_med,
    interessevalg,
    meld_interesse,
    melding_for_lang,
    situasjon_hjelper,
    trekk_interesse,
)

T0 = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)


@pytest.fixture(autouse=True)
def _klokke(sett_na) -> None:
    sett_na(T0)


def versjon(db: Session, oppdrag_id: int) -> int:
    db.expire_all()
    return db.scalar(select(Oppdrag.versjon).where(Oppdrag.id == oppdrag_id))


def interesser(db: Session, oppdrag_id: int) -> list[Interesse]:
    db.expire_all()
    return list(db.scalars(select(Interesse).where(Interesse.oppdrag_id == oppdrag_id)).all())


def meld(db: Session, oppdrag_id: int, bruker_id: int, melding: str | None = None) -> None:
    """Som ruta: kallet i én transaksjon (SAVEPOINT i testen), som rulles tilbake ved feil."""
    with db.begin_nested():
        meld_interesse(db, oppdrag_id, bruker_id=bruker_id, melding=melding)


def trekk(db: Session, oppdrag_id: int, bruker_id: int) -> None:
    with db.begin_nested():
        trekk_interesse(db, oppdrag_id, bruker_id=bruker_id)


# ---------- meld_interesse (FR-12) ----------


def test_meld_lagrer_trimmet_melding_og_oker_versjon(db, lag_oppdrag, lag_bruker) -> None:
    """FR-12, AD-2, AD-10: meldingen trimmes, `opprettet` er `klokke.na()`, og `versjon` øker med 1."""
    oppdrag = lag_oppdrag()
    amir = lag_bruker()
    meld(db, oppdrag.id, amir.id, "  Jeg kan komme etter jobb.  ")
    (rad,) = interesser(db, oppdrag.id)
    assert (rad.bruker_id, rad.melding, rad.opprettet) == (amir.id, "Jeg kan komme etter jobb.", T0)
    assert versjon(db, oppdrag.id) == 2
    assert har_interesse(db, oppdrag.id, amir.id)


@pytest.mark.parametrize("melding", [None, "", "   ", "\r\n\t "])
def test_tom_melding_lagres_som_null(db, lag_oppdrag, lag_bruker, melding) -> None:
    """FR-12: meldingen er valgfri, og tom eller bare mellomrom blir NULL."""
    oppdrag = lag_oppdrag()
    meld(db, oppdrag.id, lag_bruker().id, melding)
    (rad,) = interesser(db, oppdrag.id)
    assert rad.melding is None


def test_500_tegn_godtas_og_501_avvises(db, lag_oppdrag, lag_bruker) -> None:
    """FR-12, AD-10: grensen telles etter trim og NFC, så «e» + kombinerende akutt teller som ett."""
    oppdrag = lag_oppdrag()
    bruker = lag_bruker()
    with pytest.raises(RegelBrudd) as brudd:
        meld(db, oppdrag.id, bruker.id, "a" * 499 + "é" + "é")
    assert brudd.value.feil == [("melding", "Teksten kan ha høyst 500 tegn. Nå har den 501.")]
    assert melding_for_lang(501) == "Teksten kan ha høyst 500 tegn. Nå har den 501."
    assert interesser(db, oppdrag.id) == [] and versjon(db, oppdrag.id) == 1
    meld(db, oppdrag.id, bruker.id, "  " + "a" * 499 + "é  ")
    (rad,) = interesser(db, oppdrag.id)
    assert len(rad.melding) == 500 and rad.melding.endswith("é")


def test_eget_oppdrag_gir_konflikt(db, lag_oppdrag) -> None:
    """FR-12: ikke på eget oppdrag. Konvensjonen for handlinger uten felt: `Konflikt`."""
    oppdrag = lag_oppdrag()
    with pytest.raises(Konflikt) as konflikt:
        meld(db, oppdrag.id, oppdrag.oppdragsgiver_id)
    assert (konflikt.value.melding, konflikt.value.til_url) == (KONFLIKT, detaljer_url(oppdrag.id))
    assert interesser(db, oppdrag.id) == [] and versjon(db, oppdrag.id) == 1


def test_finnes_fra_for_gir_konflikt_og_beholder_forste(db, lag_oppdrag, lag_bruker) -> None:
    """FR-12, NFR-5, AD-2: én interesse per bruker og oppdrag. Den andre bryter unik-constrainten
    i SAVEPOINT og gir `Konflikt`, og `versjon` rulles tilbake."""
    oppdrag = lag_oppdrag()
    ola = lag_bruker()
    meld(db, oppdrag.id, ola.id, "Første")
    with pytest.raises(Konflikt) as konflikt:
        meld(db, oppdrag.id, ola.id, "Andre")
    assert konflikt.value.melding == KONFLIKT
    assert [r.melding for r in interesser(db, oppdrag.id)] == ["Første"]
    assert versjon(db, oppdrag.id) == 2


def test_for_lang_melding_nar_interessen_finnes_gir_konflikt(db, lag_oppdrag, lag_bruker) -> None:
    """`Konflikt` går foran 422: med interesse fra før finnes ikke skjemaet lenger."""
    oppdrag = lag_oppdrag()
    ola = lag_bruker()
    meld(db, oppdrag.id, ola.id)
    with pytest.raises(Konflikt):
        meld(db, oppdrag.id, ola.id, "a" * 501)


@pytest.mark.parametrize("status", ["hjelper_valgt", "utfort", "avbrutt"])
def test_ikke_apen_gir_finnes_ikke(db, lag_oppdrag, lag_bruker, status: str) -> None:
    """FR-9: et oppdrag som ikke er Åpent, kan bare ses av partene. Andre får samme 404, også
    ved for lang melding (404 går foran 422)."""
    oppdrag = lag_oppdrag(status=status)
    bruker = lag_bruker()
    for melding in (None, "a" * 501):
        with pytest.raises(FinnesIkke):
            meld(db, oppdrag.id, bruker.id, melding)
        with pytest.raises(FinnesIkke):
            trekk(db, oppdrag.id, bruker.id)
    assert versjon(db, oppdrag.id) == 1


def test_valgt_hjelper_far_konflikt_ikke_404(db, lag_oppdrag, lag_bruker) -> None:
    """FR-9: valgt hjelper kan se oppdraget, så avvisningen er `Konflikt` med 303 til detaljene."""
    hjelper = lag_bruker()
    oppdrag = lag_oppdrag(status="hjelper_valgt", valgt_hjelper_id=hjelper.id)
    with pytest.raises(Konflikt):
        meld(db, oppdrag.id, hjelper.id)


@pytest.mark.parametrize("tidspunkt", [T0, T0 - timedelta(days=2)], ids=["lik-naa", "passert"])
def test_passert_gir_tidspunktet_er_passert(db, lag_oppdrag, lag_bruker, tidspunkt) -> None:
    """FR-8, FR-12: et utgått oppdrag tar ikke imot interesse. Feilmeldingen er «Tidspunktet er
    passert.», uten «Last siden på nytt», også ved for lang melding."""
    oppdrag = lag_oppdrag(tidspunkt=tidspunkt)
    bruker = lag_bruker()
    for melding in (None, "a" * 501):
        with pytest.raises(Konflikt) as konflikt:
            meld(db, oppdrag.id, bruker.id, melding)
        assert konflikt.value.melding == PASSERT
    assert interesser(db, oppdrag.id) == [] and versjon(db, oppdrag.id) == 1


def test_finnes_ikke(db, lag_bruker) -> None:
    bruker = lag_bruker()
    with pytest.raises(FinnesIkke):
        meld(db, 999_999, bruker.id)
    with pytest.raises(FinnesIkke):
        trekk(db, 999_999, bruker.id)


# ---------- trekk_interesse (FR-13) ----------


def test_trekk_sletter_raden_og_oker_versjon(db, lag_oppdrag, lag_interesse, lag_bruker) -> None:
    """FR-13, AD-2: raden slettes, og `versjon` øker."""
    oppdrag = lag_oppdrag()
    ola = lag_bruker()
    lag_interesse(oppdrag, bruker=ola)
    trekk(db, oppdrag.id, ola.id)
    assert interesser(db, oppdrag.id) == [] and versjon(db, oppdrag.id) == 2
    assert not har_interesse(db, oppdrag.id, ola.id)


def test_melde_pa_nytt_gir_ny_rad_med_ny_opprettet(db, lag_oppdrag, lag_bruker, sett_na) -> None:
    """FR-13: etter trekking kan brukeren melde interesse igjen, med ny `opprettet`."""
    oppdrag = lag_oppdrag()
    ola = lag_bruker()
    meld(db, oppdrag.id, ola.id)
    assert interesser(db, oppdrag.id)[0].opprettet == T0
    trekk(db, oppdrag.id, ola.id)
    sett_na(T0 + timedelta(minutes=5))
    meld(db, oppdrag.id, ola.id, "Igjen")
    (rad,) = interesser(db, oppdrag.id)
    assert rad.opprettet == T0 + timedelta(minutes=5) and rad.melding == "Igjen"


def test_trekk_uten_interesse_gir_konflikt_og_ruller_tilbake(db, lag_oppdrag, lag_bruker) -> None:
    """FR-13, NFR-5: to trykk, eller ingen interesse, gir `Konflikt`, og `versjon` rulles tilbake."""
    oppdrag = lag_oppdrag()
    with pytest.raises(Konflikt) as konflikt:
        trekk(db, oppdrag.id, lag_bruker().id)
    assert konflikt.value.melding == KONFLIKT
    assert versjon(db, oppdrag.id) == 1


def test_trekk_andres_interesse_er_umulig(db, lag_oppdrag, lag_interesse, lag_bruker) -> None:
    """Bare egen interesse slettes: Amirs trekk rører ikke Olas rad."""
    oppdrag = lag_oppdrag()
    ola = lag_bruker()
    lag_interesse(oppdrag, bruker=ola)
    with pytest.raises(Konflikt):
        trekk(db, oppdrag.id, lag_bruker().id)
    assert [r.bruker_id for r in interesser(db, oppdrag.id)] == [ola.id]


def test_trekk_etter_tidspunktet_beholder_interessen(db, lag_oppdrag, lag_interesse, lag_bruker) -> None:
    """FR-13: interessen kan bare trekkes før tidspunktet. Etter gir det «Tidspunktet er passert.»."""
    oppdrag = lag_oppdrag(tidspunkt=T0 - timedelta(days=2))
    ola = lag_bruker()
    lag_interesse(oppdrag, bruker=ola, opprettet=T0 - timedelta(days=4))
    with pytest.raises(Konflikt) as konflikt:
        trekk(db, oppdrag.id, ola.id)
    assert konflikt.value.melding == PASSERT
    assert len(interesser(db, oppdrag.id)) == 1 and versjon(db, oppdrag.id) == 1


# ---------- _avvis (AD-2) ----------


def test_avvis(db, lag_oppdrag, lag_bruker) -> None:
    """AD-2: lesingen etter 0 rader. Uten `ikke_passert` er et passert tidspunkt en vanlig konflikt."""
    bruker = lag_bruker()
    apen = lag_oppdrag()
    passert = lag_oppdrag(tidspunkt=T0 - timedelta(hours=1))
    avbrutt = lag_oppdrag(status="avbrutt")
    assert isinstance(_avvis(db, 999_999, na=T0), FinnesIkke)
    assert isinstance(_avvis(db, apen.id, na=T0, eier_id=bruker.id), FinnesIkke)
    assert isinstance(_avvis(db, avbrutt.id, na=T0, bruker_id=bruker.id), FinnesIkke)
    eier_ser = _avvis(db, avbrutt.id, na=T0, bruker_id=avbrutt.oppdragsgiver_id)
    assert isinstance(eier_ser, Konflikt) and eier_ser.melding == KONFLIKT
    assert _avvis(db, passert.id, na=T0, bruker_id=bruker.id, ikke_passert=True).melding == PASSERT
    assert _avvis(db, passert.id, na=T0, bruker_id=bruker.id).melding == KONFLIKT
    # Med klokka før tidspunktet er det ikke passert.
    assert _avvis(db, passert.id, na=T0 - timedelta(hours=2), ikke_passert=True).melding == KONFLIKT
    assert _avvis(db, apen.id, na=T0, bruker_id=bruker.id, ikke_passert=True).melding == KONFLIKT


# ---------- interessevalg (FR-8, FR-12, FR-13) ----------


def visning(**felt) -> OppdragVisning:
    verdier = {
        "id": 1, "tittel": "Måke snø", "beskrivelse": "Beskrivelse her.", "kategori": "snomaking",
        "postnummer": "0571", "poststed": "Oslo", "tidspunkt": T0 + timedelta(hours=1), "belop": 200,
        "status": "apen", "oppdragsgiver_id": 1, "er_eier": False,
    }
    return OppdragVisning(**{**verdier, **felt})


@pytest.mark.parametrize(
    ("felt", "har", "forventet"),
    [
        ({}, False, "meld"),
        ({}, True, "meldt"),
        ({"tidspunkt": T0}, True, "passert"),
        ({"tidspunkt": T0}, False, "passert"),
        ({"er_eier": True}, False, None),
        ({"er_eier": True, "tidspunkt": T0}, False, None),
        ({"status": "hjelper_valgt"}, True, None),
        ({"status": "avbrutt"}, True, None),
    ],
)
def test_interessevalg(felt: dict, har: bool, forventet: str | None) -> None:
    assert interessevalg(visning(**felt), har, na=T0) == forventet


def test_interessevalg_pa_begge_sider_av_tidspunktet() -> None:
    """AD-3: samme oppdrag gir «meldt» ett sekund før og «passert» på sekundet."""
    oppdrag = visning(tidspunkt=T0)
    assert interessevalg(oppdrag, True, na=T0 - timedelta(seconds=1)) == "meldt"
    assert interessevalg(oppdrag, True, na=T0) == "passert"


# ---------- situasjon_hjelper (FR-18, AD-3) ----------


@pytest.mark.parametrize(
    ("status", "tidspunkt", "valgt", "forventet"),
    [
        ("apen", T0 + timedelta(seconds=1), None, "Venter på svar"),
        ("apen", T0, None, "Tidspunktet er passert"),
        ("apen", T0 - timedelta(days=1), None, "Tidspunktet er passert"),
        ("hjelper_valgt", T0 + timedelta(days=1), 99, "Ikke valgt"),
        ("utfort", T0 - timedelta(days=1), 99, "Ikke valgt"),
        ("avbrutt", T0 + timedelta(days=1), 99, "Ikke valgt"),
        ("avbrutt", T0 + timedelta(days=1), None, "Avbrutt"),
        ("avbrutt", T0 - timedelta(days=1), None, "Avbrutt"),
    ],
)
def test_situasjon_hjelper_alle_fire_radene(status, tidspunkt, valgt, forventet) -> None:
    """FR-18: de fire radene for «Har interesse», med klokka på begge sider av tidspunktet."""
    assert situasjon_hjelper(status, tidspunkt, valgt, 7, na=T0) == forventet


def test_situasjon_hjelper_skifter_ved_tidspunktet() -> None:
    assert situasjon_hjelper("apen", T0, None, 7, na=T0 - timedelta(seconds=1)) == "Venter på svar"
    assert situasjon_hjelper("apen", T0, None, 7, na=T0) == "Tidspunktet er passert"


@pytest.mark.parametrize(
    ("status", "valgt"), [("hjelper_valgt", 7), ("utfort", 7), ("avbrutt", 7), ("hjelper_valgt", None)]
)
def test_situasjon_hjelper_uten_rad_gir_valueerror(status, valgt) -> None:
    """Radene for valgt hjelper kommer i 3.3; til da gir de `ValueError`, som en status uten rad."""
    with pytest.raises(ValueError):
        situasjon_hjelper(status, T0 + timedelta(days=1), valgt, 7, na=T0)


def test_hjelper_med_gir_dataklasser_sortert_som_lagt_ut_av(db, lag_oppdrag, lag_interesse, lag_bruker) -> None:
    """FR-18, AD-16: én `HjelperRad` per interesse, sortert etter tidspunkt og så utlegging, uten
    personfelt. Bare egne interesser, og lenke bare for «Venter på svar» og «Tidspunktet er passert»."""
    ola = lag_bruker()
    sent = lag_oppdrag(tittel="Sent", tidspunkt=T0 + timedelta(days=5))
    tidlig = lag_oppdrag(tittel="Tidlig", tidspunkt=T0 + timedelta(days=1))
    passert = lag_oppdrag(tittel="Passert", tidspunkt=T0 - timedelta(days=1))
    avbrutt = lag_oppdrag(tittel="Avbrutt", status="avbrutt", tidspunkt=T0 + timedelta(days=9))
    andres = lag_oppdrag(tittel="Andres")
    for oppdrag in (sent, tidlig, passert, avbrutt):
        lag_interesse(oppdrag, bruker=ola)
    lag_interesse(andres)
    rader = hjelper_med(db, ola.id)
    assert all(isinstance(r, HjelperRad) for r in rader)
    assert {f.name for f in dataclasses.fields(HjelperRad)} == {
        "id", "tittel", "status", "tidspunkt", "situasjon", "lenke",
    }
    assert [(r.tittel, r.situasjon, r.lenke, r.situasjon_synlig) for r in rader] == [
        ("Passert", "Tidspunktet er passert", True, True),
        ("Tidlig", "Venter på svar", True, True),
        ("Sent", "Venter på svar", True, True),
        ("Avbrutt", "Avbrutt", False, False),
    ]
    assert hjelper_med(db, lag_bruker().id) == []


def test_hjelper_med_gir_ikke_valgt_nar_en_annen_er_valgt(db, lag_oppdrag, lag_interesse, lag_bruker) -> None:
    """FR-18, FR-9: Hjelper valgt med en annen som `valgt_hjelper_id` gir «Ikke valgt», uten lenke
    og med synlig situasjon (den er ikke lik statusen)."""
    ola = lag_bruker()
    valgt = lag_oppdrag(tittel="Valgt", status="hjelper_valgt", valgt_hjelper_id=lag_bruker().id)
    lag_interesse(valgt, bruker=ola)
    assert [(r.tittel, r.situasjon, r.lenke, r.situasjon_synlig) for r in hjelper_med(db, ola.id)] == [
        ("Valgt", "Ikke valgt", False, True),
    ]


def test_unik_constraint_i_databasen(db, lag_oppdrag, lag_interesse, lag_bruker) -> None:
    """AD-2: unik `(oppdrag_id, bruker_id)` håndheves av databasen, også forbi servicen."""
    from sqlalchemy.exc import IntegrityError

    oppdrag = lag_oppdrag()
    ola = lag_bruker()
    lag_interesse(oppdrag, bruker=ola)
    with pytest.raises(IntegrityError):
        with db.begin_nested():
            db.add(Interesse(oppdrag_id=oppdrag.id, bruker_id=ola.id, opprettet=T0))
            db.flush()
    assert db.scalar(select(func.count()).select_from(Interesse)) == 1
